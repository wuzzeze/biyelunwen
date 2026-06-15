"""
FSSM-AD: 基于频域感知状态空间模型的预测驱动异常检测

架构：
    输入 [B, T, N]
    → Instance Normalization（分布对齐）
    → FFT + 频域 Patching → L 个频带 Patch [B, L, N, 2p]
    → Fourier-KAN 投影 → [B, L, N, d_model]
    → 重排 → [B*L, N, d_model]
    → Channel Fusion Module（能量感知通道融合）
    → 重排 → [B*N, L, d_model]
    → Mamba Block（频带级序列建模）
    → 门控锐化温度机制
    → 重排 → [B, N, L, d_model]
    → 预测头（iFFT + Linear）→ [B, N, F]
    → Instance Denormalization
    → 输出 [B, F, N]

创新点：
    1. 频域分片 + Mamba：首次将频域分片与选择性 SSM 结合
    2. 能量感知通道融合：利用 SSM 能量特征指导通道融合权重
    3. 双域预测异常评分：融合时域预测误差和频域能量偏差
"""

import torch
import torch.nn as nn
from einops import rearrange

from layers.fssm_ad_modules import (
    FrequencyPatching,
    FourierKANProjection,
    EnergyAwareChannelFusion,
    GatedSharpeningTemperature,
    DualDomainAnomalyScorer,
    FlattenHead_AD,
    MambaEncoderLayer,
)


class Model(nn.Module):
    """
    FSSM-AD: Frequency-aware State Space Model for Anomaly Detection

    数据流：
    输入 x [B, T, N]
        → RevIN 归一化
        → [B, N, T] → FFT + Patching → [B, L, N, 2*patch_size]
        → Fourier-KAN → [B, L, N, d_model]
        → reshape → [B*L, N, d_model]
        → CFM（能量感知通道融合）→ [B*L, N, d_model]
        → reshape → [B*N, L, d_model]
        → Mamba Blocks → [B*N, L, d_model]
        → 门控锐化温度 → [B*N, L, d_model]
        → reshape → [B, N, L, d_model]
        → FlattenHead_AD → [B, N, F]
        → RevIN 反归一化
        → 输出 [B, F, N]
    """

    def __init__(self, configs):
        super().__init__()

        # 基本配置
        self.seq_len = configs.seq_len
        self.pred_len = getattr(configs, 'pred_len', configs.seq_len)
        self.enc_in = configs.enc_in
        self.d_model = getattr(configs, 'd_model', 128)

        # Patch 配置
        self.patch_size = getattr(configs, 'patch_size', 16)
        self.patch_stride = getattr(configs, 'patch_stride', 8)

        # 计算 patch 数量
        self.num_patches = (self.seq_len - self.patch_size) // self.patch_stride + 1

        # 层数配置
        self.e_layers = getattr(configs, 'e_layers', 3)

        # 其他配置
        d_state = getattr(configs, 'd_state1', 16)
        d_ff = getattr(configs, 'd_ff', self.d_model)
        dropout = getattr(configs, 'dropout', 0.2)
        n_heads = getattr(configs, 'n_heads', 2)
        head_dim = getattr(configs, 'head_dim', 64)
        n_freqs = getattr(configs, 'n_freqs', 16)
        score_lambda = getattr(configs, 'score_lambda', 0.2)
        use_act = getattr(configs, 'use_act', False)

        # ========== 模型组件 ==========

        # 1. 频域分片
        self.freq_patching = FrequencyPatching(
            seq_len=self.seq_len,
            patch_size=self.patch_size,
            patch_stride=self.patch_stride,
        )

        # 2. Fourier-KAN 投影
        self.fourier_kan = FourierKANProjection(
            input_dim=self.patch_size * 2,  # 实部 + 虚部
            d_model=self.d_model,
            n_freqs=n_freqs,
        )

        # 3. 能量感知通道融合（多层）
        self.cfm_layers = nn.ModuleList([
            EnergyAwareChannelFusion(
                d_model=self.d_model,
                n_heads=n_heads,
                head_dim=head_dim,
                dropout=dropout,
            )
            for _ in range(min(self.e_layers, 2))  # CFM 层数不超过 2
        ])
        self.cfm_norms = nn.ModuleList([
            nn.LayerNorm(self.d_model)
            for _ in range(min(self.e_layers, 2))
        ])

        # 4. Mamba Blocks（频带级序列建模，纯 PyTorch 实现）
        self.mamba_layers = nn.ModuleList([
            MambaEncoderLayer(
                d_model=self.d_model,
                d_state=d_state,
                dropout=dropout,
            )
            for _ in range(self.e_layers)
        ])
        self.mamba_norm = nn.LayerNorm(self.d_model)

        # 5. 门控锐化温度机制
        self.gated_sharpening = GatedSharpeningTemperature(
            d_model=self.d_model,
        )

        # 6. 预测头
        self.head = FlattenHead_AD(
            n_vars=self.enc_in,
            num_patches=self.num_patches,
            d_model=self.d_model,
            pred_len=self.pred_len,
            head_dropout=dropout,
        )

        # 7. 异常评分器
        self.anomaly_scorer = DualDomainAnomalyScorer(
            score_lambda=score_lambda,
        )

        # 位置编码
        self.pos_embedding = nn.Parameter(
            torch.zeros(1, self.num_patches, self.d_model)
        )
        nn.init.trunc_normal_(self.pos_embedding, std=0.02)

        self.dropout = nn.Dropout(dropout)

    def forward(self, x_enc, x_mark_enc=None, x_dec=None, x_mark_dec=None, mask=None):
        """
        前向传播

        Args:
            x_enc: 输入序列 [B, T, N]
            x_mark_enc: 时间标记（未使用）
            x_dec: 解码器输入（未使用）
            x_mark_dec: 解码器时间标记（未使用）
            mask: 可选掩码（未使用）

        Returns:
            x_pred: 预测输出 [B, F, N]
            energy_scores: 能量分数 [B, L]（用于异常评分）
        """
        batch_size, seq_len, n_vars = x_enc.shape

        # ========== 1. Instance Normalization (RevIN) ==========
        means = x_enc.mean(1, keepdim=True).detach()
        x_enc = x_enc - means
        stdev = torch.sqrt(
            torch.var(x_enc, dim=1, keepdim=True, unbiased=False) + 1e-5
        ).detach()
        stdev = torch.clamp(stdev, min=1e-5)
        x_enc = x_enc / stdev
        x_enc = torch.nan_to_num(x_enc, nan=0.0, posinf=0.0, neginf=0.0)

        # ========== 2. FFT + 频域分片 ==========
        # [B, T, N] → [B, N, T]
        x = x_enc.permute(0, 2, 1)

        # 频域分片: [B, N, T] → [B, L, N, patch_size*2]
        x_patches, x_real, x_imag = self.freq_patching(x)

        # ========== 3. Fourier-KAN 投影 ==========
        # [B, L, N, patch_size*2] → [B, L, N, d_model]
        x = self.fourier_kan(x_patches)

        # ========== 4. 能量感知通道融合 ==========
        # 重排为 [B*L, N, d_model]
        x = rearrange(x, 'b l n d -> (b l) n d')

        all_energy_scores = []
        for cfm_layer, cfm_norm in zip(self.cfm_layers, self.cfm_norms):
            residual = x
            x_cfm, energy = cfm_layer(x)
            x = cfm_norm(residual + x_cfm)
            all_energy_scores.append(energy)

        # 收集能量分数
        energy_scores = torch.stack(all_energy_scores, dim=0).mean(dim=0)
        # [B*L, 1] → [B, L]
        energy_scores = rearrange(
            energy_scores.squeeze(-1), '(b l) -> b l',
            b=batch_size, l=self.num_patches
        )

        # ========== 5. Mamba 频带级序列建模 ==========
        # 重排为 [B*N, L, d_model]
        x = rearrange(x, '(b l) n d -> (b n) l d', b=batch_size, l=self.num_patches)

        # 添加位置编码
        x = x + self.pos_embedding
        x = self.dropout(x)

        # Mamba layers（自包含残差连接和 LayerNorm）
        for layer in self.mamba_layers:
            x = layer(x)

        # 最终归一化
        x = self.mamba_norm(x)

        # ========== 6. 门控锐化温度机制 ==========
        x = self.gated_sharpening(x)

        # ========== 7. 预测头 ==========
        # 重排为 [B, N, L, d_model]
        x = rearrange(x, '(b n) l d -> b n l d', b=batch_size, n=n_vars)

        # 预测: [B, N, L, d_model] → [B, N, F]
        x_pred = self.head(x)

        # [B, N, F] → [B, F, N]
        x_pred = x_pred.permute(0, 2, 1)

        # ========== 8. Instance Denormalization ==========
        x_pred = x_pred * stdev[:, 0, :].unsqueeze(1).repeat(1, self.pred_len, 1)
        x_pred = x_pred + means[:, 0, :].unsqueeze(1).repeat(1, self.pred_len, 1)

        return x_pred, energy_scores

    def compute_anomaly_score(self, y_true, y_pred, energy_scores=None):
        """
        计算异常分数

        Args:
            y_true: 真实未来值 [B, F, N]
            y_pred: 预测值 [B, F, N]
            energy_scores: 能量分数 [B, L]

        Returns:
            score: 异常分数 [B, F]
        """
        return self.anomaly_scorer(y_true, y_pred, energy_scores)


# ========== 独立测试 ==========
if __name__ == '__main__':
    from types import SimpleNamespace

    # 模拟配置
    configs = SimpleNamespace(
        seq_len=192,
        pred_len=96,
        enc_in=38,
        d_model=128,
        patch_size=16,
        patch_stride=8,
        e_layers=3,
        d_state1=16,
        d_ff=128,
        dropout=0.2,
        n_heads=2,
        head_dim=64,
        n_freqs=16,
        score_lambda=0.2,
        use_act=False,
    )

    model = Model(configs)
    print(f"Model parameters: {sum(p.numel() for p in model.parameters()):,}")

    # 测试前向传播
    x = torch.randn(2, 192, 38)  # [B, T, N]
    x_pred, energy = model(x)
    print(f"Input shape: {x.shape}")
    print(f"Output shape: {x_pred.shape}")  # 期望 [2, 96, 38]
    print(f"Energy shape: {energy.shape}")

    # 测试异常分数
    y_true = torch.randn(2, 96, 38)  # [B, F, N]
    score = model.compute_anomaly_score(y_true, x_pred, energy)
    print(f"Anomaly score shape: {score.shape}")
    print("All tests passed!")
