"""
DualMamba 模型
双分支并行架构的时间序列预测模型

架构：
- TDE (Temporal Decomposition Encoder): 时间分解编码器
- SSE (Spectral Similarity Encoder): 频谱相似度编码器
- 特征融合层
- 预测头
"""

import torch
import torch.nn as nn
from einops import rearrange

from layers.dual_mamba_modules import (
    TemporalDecompositionEncoder,
    SpectralSimilarityEncoder,
    FlattenHead,
)


class Model(nn.Module):
    """
    DualMamba: 双分支 Mamba 时间序列预测模型
    
    双分支架构：
    1. TDE (Temporal Decomposition Encoder): 捕捉时间序列中的顺序依赖和语义依赖
    2. SSE (Spectral Similarity Encoder): 发现变量间的相似性并进行跨变量信息聚合
    
    数据流：
    输入 x [B, L, N]
        ├── TDE 分支 ──→ enc_out_time [B, N, num_patches, d_model]
        └── SSE 分支 ──→ enc_out_var  [B, N, num_patches, d_model]
                    └── 拼接 + 融合 → [B, N, num_patches, d_model]
                        └── FlattenHead → 输出 [B, N, pred_len]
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
        
        # 计算 patch 数量
        self.num_patches = int((self.seq_len - self.patch_len) / self.stride + 1) + 1
        
        # 层数配置
        self.e_layers = configs.e_layers  # TDE 层数
        self.d_layers = configs.d_layers  # SSE 层数
        
        # 其他配置
        d_state1 = getattr(configs, 'd_state1', 16)
        d_state2 = getattr(configs, 'd_state2', 16)
        d_ff = getattr(configs, 'd_ff', configs.d_model)
        dropout = getattr(configs, 'dropout', 0.1)
        decomp_kernel = getattr(configs, 'decomp_kernel', 25)
        gumbel_tau = getattr(configs, 'gumbel_tau', 0.5)
        use_act = getattr(configs, 'use_act', False)
        
        # TDE (Temporal Decomposition Encoder)
        if self.e_layers > 0:
            self.tde = TemporalDecompositionEncoder(
                seq_len=self.seq_len,
                patch_len=self.patch_len,
                stride=self.stride,
                d_model=self.d_model,
                d_state=d_state1,
                d_ff=d_ff,
                n_layers=self.e_layers,
                decomp_kernel=decomp_kernel,
                dropout=dropout,
                use_act=use_act,
            )
        
        # SSE (Spectral Similarity Encoder)
        if self.d_layers > 0:
            self.sse = SpectralSimilarityEncoder(
                seq_len=self.seq_len,
                patch_len=self.patch_len,
                stride=self.stride,
                d_model=self.d_model,
                d_state=d_state2,
                d_ff=d_ff,
                n_layers=self.d_layers,
                gumbel_tau=gumbel_tau,
                dropout=dropout,
                use_act=use_act,
            )
        
        # 特征融合层（门控融合机制）
        if self.e_layers > 0 and self.d_layers > 0:
            self.gate_proj = nn.Sequential(
                nn.Linear(self.d_model * 2, self.d_model),
                nn.Sigmoid(),
            )
            self.fusion_proj = nn.Sequential(
                nn.Linear(self.d_model, self.d_model),
                nn.GELU(),
                nn.Dropout(dropout),
            )
        
        # 预测头
        head_nf = self.d_model * self.num_patches
        self.head = FlattenHead(
            n_vars=self.enc_in,
            nf=head_nf,
            target_window=self.pred_len,
            head_dropout=dropout,
        )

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
        
        # ========== 归一化 (RevIN) ==========
        means = x_enc.mean(1, keepdim=True).detach()
        x_enc = x_enc - means
        # 使用更大的 epsilon 确保数值稳定性
        stdev = torch.sqrt(torch.var(x_enc, dim=1, keepdim=True, unbiased=False) + 1e-5).detach()
        # 确保 stdev 不会太小
        stdev = torch.clamp(stdev, min=1e-5)
        x_enc = x_enc / stdev
        
        # 检查并处理 NaN
        x_enc = torch.nan_to_num(x_enc, nan=0.0, posinf=0.0, neginf=0.0)
        
        # ========== 双分支编码 ==========
        enc_out_time = None
        enc_out_var = None
        
        # TDE 分支：时间维度编码
        if self.e_layers > 0:
            enc_out_time = self.tde(x_enc)  # [B, N, num_patches, d_model]
        
        # SSE 分支：变量维度编码
        if self.d_layers > 0:
            enc_out_var = self.sse(x_enc)  # [B, N, num_patches, d_model]
        
        # ========== 特征融合（门控机制）==========
        if self.e_layers == 0:
            enc_out = enc_out_var
        elif self.d_layers == 0:
            enc_out = enc_out_time
        else:
            # 门控融合：动态学习两个分支的权重
            gate = self.gate_proj(torch.cat([enc_out_time, enc_out_var], dim=-1))
            enc_out = gate * enc_out_time + (1 - gate) * enc_out_var
            enc_out = self.fusion_proj(enc_out)
        
        # ========== 预测 ==========
        # 重排为 [B, N, d_model, num_patches]
        enc_out = rearrange(enc_out, 'b n l d -> b n d l')
        
        # 预测头
        dec_out = self.head(enc_out)  # [B, N, pred_len]
        dec_out = dec_out.permute(0, 2, 1)  # [B, pred_len, N]
        
        # ========== 反归一化 ==========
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
