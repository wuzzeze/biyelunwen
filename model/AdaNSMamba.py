"""
AdaNSMamba (Adaptive Non-Stationary Mamba)
基于频域通道自适应归一化的非平稳时间序列 Mamba 预测模型

架构：
1. FrequencyStabilityNorm: 频域自适应归一化（借鉴 FredNormer）
2. ChannelAdaptiveAffine: 通道自适应仿射变换（借鉴 ChannelNormalization）
3. Patch Embedding + Mamba Layers: 序列建模骨干
4. FlattenHead: 预测头
5. 频域反归一化

缝合论文：
- FredNormer (arXiv 2410.01860): 频率稳定性度量 + 可学习加权层
- ChannelNormalization (ICML 2025): 通道特定仿射参数 + 自适应加权
"""

import torch
import torch.nn as nn
from einops import rearrange

from layers.adansmamba_modules import FrequencyStabilityNorm, ChannelAdaptiveAffine
from layers.dual_mamba_modules import PatchEmbedding, FlattenHead
from layers.mixer_seq_simple import create_block


class Model(nn.Module):
    """
    AdaNSMamba: 自适应非平稳 Mamba 时间序列预测模型

    数据流：
    输入 x [B, L, N]
        │
        ▼
    FrequencyStabilityNorm（频域自适应归一化）
        │
        ▼
    RevIN 归一化（时域均值/方差归一化）
        │
        ▼
    Patch Embedding + Positional Encoding
        │
        ▼
    Mamba Layers（带 ChannelAdaptiveAffine 替换 LayerNorm）
        │
        ▼
    FlattenHead → 预测 [B, N, pred_len]
        │
        ▼
    RevIN 反归一化
        │
        ▼
    输出 ŷ [B, pred_len, N]
    """

    def __init__(self, configs):
        super().__init__()

        # 基本配置
        self.seq_len = configs.seq_len
        self.pred_len = configs.pred_len
        self.enc_in = configs.enc_in
        self.d_model = configs.d_model

        # Patch 配置
        self.patch_len = getattr(configs, 'patch_len', 16)
        self.stride = getattr(configs, 'stride', 8)

        # 计算 patch 数量（与 DualMamba 保持一致）
        self.num_patches = int((self.seq_len - self.patch_len) / self.stride + 1) + 1

        # 层数配置
        self.e_layers = configs.e_layers  # Mamba 层数

        # 其他配置
        d_state = getattr(configs, 'd_state1', 16)
        d_ff = getattr(configs, 'd_ff', configs.d_model)
        dropout = getattr(configs, 'dropout', 0.1)
        use_act = getattr(configs, 'use_act', False)
        temperature = getattr(configs, 'temperature', 1.0)
        use_adaptive = getattr(configs, 'use_adaptive_cn', True)

        # ========== 模块 1: 频域自适应归一化 (FredNormer) ==========
        self.freq_norm = FrequencyStabilityNorm(
            seq_len=self.seq_len,
            n_channels=self.enc_in,
        )

        # ========== 模块 2: Patch Embedding ==========
        self.patch_embedding = PatchEmbedding(
            patch_len=self.patch_len,
            stride=self.stride,
            d_model=self.d_model,
            padding_patch=True,
        )

        # 位置编码
        self.pos_embedding = nn.Parameter(torch.zeros(1, self.num_patches, self.d_model))
        nn.init.trunc_normal_(self.pos_embedding, std=0.02)

        # ========== 模块 3: Mamba Layers ==========
        self.layers = nn.ModuleList([
            create_block(
                self.d_model,
                d_state=d_state,
                use_act=use_act,
                d_intermediate=d_ff,
                fused_add_norm=False,
                layer_idx=i,
            )
            for i in range(self.e_layers)
        ])

        # ========== 模块 4: 通道自适应仿射变换 (ChannelNormalization) ==========
        # 单个通道自适应仿射变换，在 Mamba 层之后、预测头之前应用
        self.channel_norm = ChannelAdaptiveAffine(
            num_channels=self.enc_in,
            num_features=self.d_model,
            temperature=temperature,
            use_adaptive=use_adaptive,
        )

        # 最终归一化
        self.norm = nn.LayerNorm(self.d_model)

        # ========== 模块 5: 预测头 ==========
        head_nf = self.d_model * self.num_patches
        self.head = FlattenHead(
            n_vars=self.enc_in,
            nf=head_nf,
            target_window=self.pred_len,
            head_dropout=dropout,
        )

        self.dropout = nn.Dropout(dropout)

    def forecast(self, x_enc, x_mark_enc, x_dec, x_mark_dec):
        """
        前向预测

        Args:
            x_enc: 编码器输入 [B, L, N]
            x_mark_enc: 编码器时间标记 [B, L, mark_dim]
            x_dec: 解码器输入 [B, label_len + pred_len, N]
            x_mark_dec: 解码器时间标记 [B, label_len + pred_len, mark_dim]

        Returns:
            dec_out: 预测结果 [B, pred_len, N]
        """
        batch_size, seq_len, n_vars = x_enc.shape

        # ========== RevIN 归一化（时域） ==========
        means = x_enc.mean(1, keepdim=True).detach()
        x_enc_norm = x_enc - means
        stdev = torch.sqrt(torch.var(x_enc_norm, dim=1, keepdim=True, unbiased=False) + 1e-5).detach()
        stdev = torch.clamp(stdev, min=1e-5)
        x_enc_norm = x_enc_norm / stdev

        # ========== 频域自适应归一化 (FredNormer) ==========
        x_enc_norm = self.freq_norm(x_enc_norm)  # [B, L, N]

        # 处理 NaN
        x_enc_norm = torch.nan_to_num(x_enc_norm, nan=0.0, posinf=0.0, neginf=0.0)

        # ========== Patch Embedding ==========
        # 转换为 [B, N, L] 用于 patch embedding
        x = x_enc_norm.permute(0, 2, 1)  # [B, N, L]

        # Patch embedding: [B, N, num_patches, d_model]
        x = self.patch_embedding(x)

        # 重排为 [B*N, num_patches, d_model] 用于 Mamba
        x = rearrange(x, 'b n l d -> (b n) l d')

        # 添加位置编码
        x = x + self.pos_embedding
        x = self.dropout(x)

        # ========== Mamba Layers ==========
        residual = None
        for layer in self.layers:
            x, residual = layer(x, residual)
            if residual is not None:
                residual = self.norm(residual)

        # 最终归一化
        if residual is not None:
            x = self.norm(x + residual)
        else:
            x = self.norm(x)

        # ========== 预测 ==========
        # 重排为 [B, N, num_patches, d_model]
        x = rearrange(x, '(b n) l d -> b n l d', b=batch_size, n=n_vars)

        # 通道自适应仿射变换：对每个 patch 位置独立应用
        # [B, N, num_patches, d_model] -> [B*num_patches, N, d_model]
        x_cn = rearrange(x, 'b n l d -> (b l) n d')
        x_cn = self.channel_norm(x_cn)  # [B*num_patches, N, d_model]
        x = rearrange(x_cn, '(b l) n d -> b n l d', b=batch_size, l=self.num_patches)

        # 重排为 [B, N, d_model, num_patches] 用于 FlattenHead
        x = rearrange(x, 'b n l d -> b n d l')

        # 预测头
        dec_out = self.head(x)  # [B, N, pred_len]
        dec_out = dec_out.permute(0, 2, 1)  # [B, pred_len, N]

        # ========== RevIN 反归一化 ==========
        dec_out = dec_out * stdev[:, 0, :].unsqueeze(1).repeat(1, self.pred_len, 1)
        dec_out = dec_out + means[:, 0, :].unsqueeze(1).repeat(1, self.pred_len, 1)

        return dec_out

    def forward(self, x_enc, x_mark_enc, x_dec, x_mark_dec, mask=None):
        """
        模型前向传播

        Args:
            x_enc: 编码器输入 [B, L, N]
            x_mark_enc: 编码器时间标记
            x_dec: 解码器输入
            x_mark_dec: 解码器时间标记
            mask: 可选掩码

        Returns:
            预测结果 [B, pred_len, N]
        """
        dec_out = self.forecast(x_enc, x_mark_enc, x_dec, x_mark_dec)
        return dec_out[:, -self.pred_len:, :]
