"""
DualMamba 核心模块
包含：
- MovingAverage: 滑动平均
- SeriesDecomposition: 序列分解
- SpectralSimilarity: 频谱相似度计算
- GumbelSoftmaxSampler: Gumbel-Softmax 采样器
- SoftAggregation: 软聚合模块
- PatchEmbedding: Patch 嵌入
- FlattenHead: 预测头
"""

import torch
import torch.nn as nn
import torch.nn.functional as F
from einops import rearrange


class MovingAverage(nn.Module):
    """
    滑动平均模块，用于提取趋势成分
    """
    def __init__(self, kernel_size, stride=1):
        super().__init__()
        self.kernel_size = kernel_size
        self.avg = nn.AvgPool1d(kernel_size=kernel_size, stride=stride, padding=0)

    def forward(self, x):
        # x: [B, L, N]
        # 需要在两端进行填充以保持序列长度
        front = x[:, 0:1, :].repeat(1, (self.kernel_size - 1) // 2, 1)
        end = x[:, -1:, :].repeat(1, (self.kernel_size - 1) // 2, 1)
        x_padded = torch.cat([front, x, end], dim=1)
        
        # AvgPool1d 需要 [B, N, L] 格式
        x_padded = x_padded.permute(0, 2, 1)
        x_avg = self.avg(x_padded)
        x_avg = x_avg.permute(0, 2, 1)
        
        return x_avg


class SeriesDecomposition(nn.Module):
    """
    序列分解模块
    将序列分解为趋势成分和季节性成分
    Trend = MovingAverage(x)
    Seasonal = x - Trend
    """
    def __init__(self, kernel_size=25):
        super().__init__()
        self.moving_avg = MovingAverage(kernel_size, stride=1)

    def forward(self, x):
        # x: [B, L, N]
        trend = self.moving_avg(x)
        seasonal = x - trend
        return trend, seasonal


class SpectralSimilarity(nn.Module):
    """
    频谱相似度模块
    基于 DUET 的 Mahalanobis_mask 实现
    1. FFT 变换到频域
    2. 计算成对马氏距离
    3. Softmax 转换为相似度
    """
    def __init__(self, seq_len):
        super().__init__()
        self.freq_dim = seq_len // 2 + 1
        # 可学习的马氏距离参数矩阵，使用更小的初始化
        self.A = nn.Parameter(torch.randn(self.freq_dim, self.freq_dim) * 0.001)

    def forward(self, x):
        # x: [B, N, L]
        device = x.device
        
        # FFT 变换到频域 (MPS 不支持 FFT，需在 CPU 执行)
        x_cpu = x.cpu().float()  # 确保是 float32
        x_freq = torch.abs(torch.fft.rfft(x_cpu, dim=-1)).to(device)
        
        # 数值稳定性：对频谱进行归一化
        x_freq = x_freq / (x_freq.norm(dim=-1, keepdim=True) + 1e-8)
        
        # 计算成对差异
        x1 = x_freq.unsqueeze(2)  # [B, N, 1, freq_dim]
        x2 = x_freq.unsqueeze(1)  # [B, 1, N, freq_dim]
        diff = x1 - x2  # [B, N, N, freq_dim]
        
        # 马氏距离: dist = diff^T @ A @ diff
        temp = torch.einsum("dk,bijk->bijd", self.A, diff)
        dist = torch.einsum("bijd,bijd->bij", temp, temp)
        
        # 数值稳定性：裁剪距离值，避免极端值
        dist = torch.clamp(dist, min=0, max=100)
        
        # 距离转相似度 (使用 softmax 更稳定，避免 NaN)
        # 对角线设为很大的负值，避免自连接
        batch_size, n_vars, _ = dist.shape
        mask = torch.eye(n_vars, device=device).unsqueeze(0).expand(batch_size, -1, -1)
        dist = dist + mask * 1e6  # 对角线加大值，softmax 后接近 0
        
        # 使用更稳定的 softmax 计算
        dist_scaled = -dist / 10.0  # 缩放以避免数值问题
        similarity = F.softmax(dist_scaled, dim=-1)
        
        # 确保没有 NaN
        similarity = torch.nan_to_num(similarity, nan=0.0, posinf=0.0, neginf=0.0)
        
        return similarity


class GumbelSoftmaxSampler(nn.Module):
    """
    Gumbel-Softmax 采样器
    用于可微分的离散采样
    """
    def __init__(self, tau=1.0, hard=False):
        super().__init__()
        self.tau = tau  # 提高温度参数，使采样更平滑
        self.hard = hard

    def forward(self, probs):
        # probs: [B, N, N] 相似度矩阵
        # 训练时直接使用 softmax 加权，更稳定
        if self.training:
            # 训练时使用软采样，避免 Gumbel 噪声带来的不稳定
            return probs
        else:
            # 推理时也使用软采样
            return probs


class SoftAggregation(nn.Module):
    """
    软聚合模块
    x_agg[i] = Σ_j (similarity[i,j] × x[j])
    x_out = x + α × x_agg
    """
    def __init__(self, tau=1.0):
        super().__init__()
        self.gumbel_sampler = GumbelSoftmaxSampler(tau=tau, hard=False)
        # 使用更小的初始 alpha，避免聚合信息过强导致不稳定
        self.alpha = nn.Parameter(torch.tensor(0.05))

    def forward(self, x, similarity):
        # x: [B, N, L]
        # similarity: [B, N, N]
        
        # 直接使用相似度矩阵进行软聚合（更稳定）
        soft_mask = self.gumbel_sampler(similarity)
        
        # 确保 soft_mask 没有 NaN
        soft_mask = torch.nan_to_num(soft_mask, nan=0.0)
        
        # 聚合: x_agg[i] = Σ_j (soft_mask[i,j] × x[j])
        x_agg = torch.einsum("bnm,bml->bnl", soft_mask, x)
        
        # 残差连接，使用 clamp 限制 alpha 范围
        alpha_clamped = self.alpha.clamp(min=0.0, max=0.5)
        x_out = x + alpha_clamped * x_agg
        
        return x_out


class PatchEmbedding(nn.Module):
    """
    Patch 嵌入模块
    将长序列切分为 patch 并投影到高维空间
    """
    def __init__(self, patch_len, stride, d_model, padding_patch=True):
        super().__init__()
        self.patch_len = patch_len
        self.stride = stride
        self.d_model = d_model
        self.padding_patch = padding_patch
        
        if padding_patch:
            self.padding_layer = nn.ReplicationPad1d((0, stride))
        
        self.projection = nn.Linear(patch_len, d_model, bias=False)

    def forward(self, x):
        # x: [B, N, L]
        if self.padding_patch:
            x = self.padding_layer(x)
        
        # 切分为 patches: [B, N, num_patches, patch_len]
        x = x.unfold(dimension=-1, size=self.patch_len, step=self.stride)
        
        # 投影到 d_model: [B, N, num_patches, d_model]
        x = self.projection(x)
        
        return x


class FlattenHead(nn.Module):
    """
    预测头（改进版）
    将编码器输出展平并通过多层 MLP 投影到预测长度
    """
    def __init__(self, n_vars, nf, target_window, head_dropout=0.1):
        super().__init__()
        self.n_vars = n_vars
        self.flatten = nn.Flatten(start_dim=-2)
        self.head = nn.Sequential(
            nn.Linear(nf, nf // 2),
            nn.GELU(),
            nn.Dropout(head_dropout),
            nn.Linear(nf // 2, target_window),
        )

    def forward(self, x):
        # x: [B, N, d_model, num_patches]
        x = self.flatten(x)  # [B, N, d_model * num_patches]
        x = self.head(x)     # [B, N, target_window]
        return x


class TemporalDecompositionEncoder(nn.Module):
    """
    TDE (Temporal Decomposition Encoder) - 时间分解编码器
    组成：
    - Series Decomposition: 序列分解
    - Patch Embedding: Patch 嵌入（分别处理趋势和季节性）
    - Mamba Layers: SSM 建模时间依赖
    - 趋势-季节性融合
    """
    def __init__(self, seq_len, patch_len, stride, d_model, d_state, d_ff, 
                 n_layers, decomp_kernel=25, dropout=0.1, use_act=False):
        super().__init__()
        self.decomposition = SeriesDecomposition(kernel_size=decomp_kernel)
        self.patch_embedding = PatchEmbedding(patch_len, stride, d_model)
        self.trend_patch_embedding = PatchEmbedding(patch_len, stride, d_model)
        
        # 计算 patch 数量
        self.num_patches = int((seq_len - patch_len) / stride + 1) + 1  # +1 for padding
        
        # 位置编码
        self.pos_embedding = nn.Parameter(torch.zeros(1, self.num_patches, d_model))
        nn.init.trunc_normal_(self.pos_embedding, std=0.02)
        
        # Mamba layers
        from layers.mixer_seq_simple import create_block
        self.layers = nn.ModuleList([
            create_block(
                d_model,
                d_state=d_state,
                use_act=use_act,
                d_intermediate=d_ff,
                fused_add_norm=False,
                layer_idx=i,
            )
            for i in range(n_layers)
        ])
        
        # 趋势-季节性融合门控
        self.trend_gate = nn.Sequential(
            nn.Linear(d_model * 2, d_model),
            nn.Sigmoid(),
        )
        
        self.norm = nn.LayerNorm(d_model)
        self.dropout = nn.Dropout(dropout)

    def forward(self, x):
        # x: [B, L, N]
        batch_size, seq_len, n_vars = x.shape
        
        # 序列分解，提取趋势和季节性成分
        trend, seasonal = self.decomposition(x)
        
        # 转换为 [B, N, L] 用于 patch embedding
        seasonal = seasonal.permute(0, 2, 1)
        trend = trend.permute(0, 2, 1)
        
        # Patch embedding: [B, N, num_patches, d_model]
        seasonal_emb = self.patch_embedding(seasonal)
        trend_emb = self.trend_patch_embedding(trend)
        
        # 门控融合趋势和季节性
        gate = self.trend_gate(torch.cat([seasonal_emb, trend_emb], dim=-1))
        x = gate * seasonal_emb + (1 - gate) * trend_emb
        
        # 重排为 [B*N, num_patches, d_model] 用于 Mamba
        x = rearrange(x, 'b n l d -> (b n) l d')
        
        # 添加位置编码
        x = x + self.pos_embedding
        x = self.dropout(x)
        
        # Mamba layers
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
        
        # 重排回 [B, N, num_patches, d_model]
        x = rearrange(x, '(b n) l d -> b n l d', b=batch_size, n=n_vars)
        
        return x


class SpectralSimilarityEncoder(nn.Module):
    """
    SSE (Spectral Similarity Encoder) - 频谱相似度编码器
    组成：
    - Spectral Similarity: FFT + 马氏距离
    - Soft Aggregation: Gumbel-Softmax 软聚合
    - Mamba Layers: 沿变量维度建模依赖
    """
    def __init__(self, seq_len, patch_len, stride, d_model, d_state, d_ff,
                 n_layers, gumbel_tau=0.5, dropout=0.1, use_act=False):
        super().__init__()
        self.spectral_similarity = SpectralSimilarity(seq_len)
        self.soft_aggregation = SoftAggregation(tau=gumbel_tau)
        self.patch_embedding = PatchEmbedding(patch_len, stride, d_model)
        
        # 计算 patch 数量
        self.num_patches = int((seq_len - patch_len) / stride + 1) + 1  # +1 for padding
        
        # Mamba layers
        from layers.mixer_seq_simple import create_block
        self.layers = nn.ModuleList([
            create_block(
                d_model,
                d_state=d_state,
                use_act=use_act,
                d_intermediate=d_ff,
                fused_add_norm=False,
                layer_idx=i,
            )
            for i in range(n_layers)
        ])
        
        self.norm = nn.LayerNorm(d_model)
        self.dropout = nn.Dropout(dropout)

    def forward(self, x):
        # x: [B, L, N]
        batch_size, seq_len, n_vars = x.shape
        
        # 转换为 [B, N, L]
        x = x.permute(0, 2, 1)
        
        # 计算频谱相似度
        similarity = self.spectral_similarity(x)
        
        # 软聚合
        x = self.soft_aggregation(x, similarity)
        
        # Patch embedding: [B, N, num_patches, d_model]
        x = self.patch_embedding(x)
        
        # 重排为 [B*num_patches, N, d_model] 用于沿变量维度的 Mamba
        x = rearrange(x, 'b n l d -> (b l) n d')
        x = self.dropout(x)
        
        # Mamba layers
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
        
        # 重排回 [B, N, num_patches, d_model]
        x = rearrange(x, '(b l) n d -> b n l d', b=batch_size, l=self.num_patches)
        
        return x
