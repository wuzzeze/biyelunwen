"""
AdaNSMamba 核心模块
包含：
- FrequencyStabilityNorm: 频域自适应归一化（基于 FredNormer 论文复现）
- ChannelAdaptiveAffine: 通道自适应仿射变换（基于 ChannelNormalization 论文）
"""

import torch
import torch.nn as nn
import torch.nn.functional as F


class FrequencyStabilityNorm(nn.Module):
    """
    频域自适应归一化模块（FredNormer 复现）

    基于 FredNormer (arXiv 2410.01860) 的 Algorithm 1 和 Algorithm 2：
    1. 频率稳定性度量：S(k) = μ(A(k)) / σ(A(k))
       - 在训练集上统计每个频率分量的振幅均值和标准差
       - 稳定性高的频率分量（S 值大）对预测更有价值
    2. 可学习加权层：对 DFT 系数的实部和虚部分别加权
       - F'_r = F_r ⊙ (S × W_r + B_r)
       - F'_i = F_i ⊙ (S × W_i + B_i)
    3. IDFT 恢复时域信号

    输入输出 shape: [B, L, N] → [B, L, N]
    """

    def __init__(self, seq_len, n_channels):
        super().__init__()
        self.seq_len = seq_len
        self.n_channels = n_channels
        self.freq_dim = seq_len // 2 + 1  # rfft 输出的频率维度

        # 频率稳定性度量 S，在训练前从数据集统计得到
        # shape: [freq_dim, n_channels]
        self.register_buffer('stability', torch.ones(self.freq_dim, n_channels))
        self.stability_computed = False

        # 可学习加权参数（逐元素，FredNormer 公式）
        # F'_r = F_r ⊙ (S × W_r + B_r)
        # W_r, B_r: [freq_dim, n_channels]
        self.W_r = nn.Parameter(torch.ones(self.freq_dim, n_channels))
        self.B_r = nn.Parameter(torch.zeros(self.freq_dim, n_channels))
        self.W_i = nn.Parameter(torch.ones(self.freq_dim, n_channels))
        self.B_i = nn.Parameter(torch.zeros(self.freq_dim, n_channels))

    def compute_stability(self, dataloader):
        """
        从训练数据集计算频率稳定性度量 S(k)（Algorithm 1）

        Args:
            dataloader: 训练数据加载器，每个 batch 返回 (batch_x, ...)
                        batch_x shape: [B, L, N]
        """
        sum_amp = torch.zeros(self.freq_dim, self.n_channels)
        sum_amp_sq = torch.zeros(self.freq_dim, self.n_channels)
        total_samples = 0

        with torch.no_grad():
            for batch in dataloader:
                if isinstance(batch, (list, tuple)):
                    x = batch[0]  # batch_x
                else:
                    x = batch
                # x: [B, L, N]
                x = x.float().cpu()
                B = x.shape[0]

                # FFT 并取振幅
                x_freq = torch.fft.rfft(x, dim=1)  # [B, freq_dim, N]
                amplitude = torch.abs(x_freq)  # [B, freq_dim, N]

                # 累加统计量
                sum_amp += amplitude.sum(dim=0)  # [freq_dim, N]
                sum_amp_sq += (amplitude ** 2).sum(dim=0)  # [freq_dim, N]
                total_samples += B

            # 计算均值和标准差
            mu = sum_amp / total_samples  # [freq_dim, N]
            var = sum_amp_sq / total_samples - mu ** 2
            sigma = torch.sqrt(var + 1e-5)  # [freq_dim, N]

            # 频率稳定性 S(k) = μ(A(k)) / σ(A(k))
            S = mu / (sigma + 1e-5)  # [freq_dim, N]

        self.stability.copy_(S.to(self.stability.device))
        self.stability_computed = True

    def compute_stability_from_batch(self, x):
        """
        从单个 batch 近似计算频率稳定性（用于快速初始化）

        Args:
            x: [B, L, N]
        """
        with torch.no_grad():
            x_cpu = x.float().cpu()
            x_freq = torch.fft.rfft(x_cpu, dim=1)  # [B, freq_dim, N]
            amplitude = torch.abs(x_freq)  # [B, freq_dim, N]

            mu = amplitude.mean(dim=0)  # [freq_dim, N]
            sigma = amplitude.std(dim=0) + 1e-5  # [freq_dim, N]
            S = mu / sigma  # [freq_dim, N]

        self.stability.copy_(S.to(self.stability.device))
        self.stability_computed = True

    def forward(self, x):
        """
        前向传播

        Args:
            x: [B, L, N] 输入时间序列

        Returns:
            x_out: [B, L, N] 频域自适应归一化后的时间序列
        """
        # 如果还没计算稳定性度量，用当前 batch 近似
        if not self.stability_computed:
            self.compute_stability_from_batch(x)

        # Step 1: DFT（直接在原设备执行，保持梯度流）
        F_complex = torch.fft.rfft(x, dim=1)  # [B, freq_dim, N]
        F_real = F_complex.real  # [B, freq_dim, N]
        F_imag = F_complex.imag  # [B, freq_dim, N]

        # Step 2: 频率稳定性加权（FredNormer 公式）
        # F'_r = F_r ⊙ (S × W_r + B_r)
        S = self.stability  # [freq_dim, N], buffer 已在正确设备上
        weight_r = S * self.W_r + self.B_r  # [freq_dim, N]
        weight_i = S * self.W_i + self.B_i  # [freq_dim, N]

        F_real_weighted = F_real * weight_r.unsqueeze(0)  # [B, freq_dim, N]
        F_imag_weighted = F_imag * weight_i.unsqueeze(0)  # [B, freq_dim, N]

        # Step 3: IDFT 恢复时域
        F_weighted = torch.complex(F_real_weighted, F_imag_weighted)
        x_normed = torch.fft.irfft(F_weighted, n=self.seq_len, dim=1)  # [B, L, N]

        return x_normed


class ChannelAdaptiveAffine(nn.Module):
    """
    通道自适应仿射变换模块

    融合 CN 和 ACN 的设计：
    - CN (ChannelNormalization): 每个通道独立的可学习仿射参数 α_c, β_c
    - ACN (Adaptive Channel Normalization): 通过通道间余弦相似度动态调整参数

    输入输出 shape: [B, N, D] → [B, N, D]
    其中 N 是通道数（变量数），D 是特征维度
    """

    def __init__(self, num_channels, num_features, temperature=1.0, use_adaptive=True, eps=1e-5):
        super().__init__()
        self.num_channels = num_channels
        self.num_features = num_features
        self.eps = eps
        self.use_adaptive = use_adaptive
        self.temperature = temperature

        if use_adaptive:
            # ACN 模式：通道特定参数 + 自适应加权
            self.weight = nn.Parameter(torch.ones(num_channels, num_features))
            self.bias = nn.Parameter(torch.zeros(num_channels, num_features))
            # 全局权重参数
            self.weight_global = nn.Parameter(torch.ones(num_channels, num_features))
            self.bias_global = nn.Parameter(torch.zeros(num_channels, num_features))
        else:
            # CN 模式：仅通道特定参数
            self.weight = nn.Parameter(torch.ones(num_channels, num_features))
            self.bias = nn.Parameter(torch.zeros(num_channels, num_features))

    def forward(self, x):
        """
        Args:
            x: [B, N, D] 输入特征

        Returns:
            x_out: [B, N, D] 归一化后的特征
        """
        # 直接使用输入（Mamba 层输出已经过 LayerNorm）
        x_normalized = x

        if self.use_adaptive:
            # ACN: 通道间余弦相似度自适应加权
            # Step 1: 归一化输入
            input_norm = x / (x.norm(dim=-1, keepdim=True) + self.eps)  # [B, N, D]

            # Step 2: 计算通道间余弦相似度矩阵
            cosine_sim = torch.matmul(input_norm, input_norm.transpose(1, 2))  # [B, N, N]

            # Step 3: Softmax 获取注意力权重
            attention = torch.softmax(cosine_sim / self.temperature, dim=-1)  # [B, N, N]

            # Step 4: 扩展参数到 batch 维度
            weight_exp = self.weight.unsqueeze(0).expand(x.size(0), -1, -1)  # [B, N, D]
            bias_exp = self.bias.unsqueeze(0).expand(x.size(0), -1, -1)  # [B, N, D]

            # Step 5: 加权平均参数
            avg_weight = torch.matmul(attention, weight_exp)  # [B, N, D]
            avg_bias = torch.matmul(attention, bias_exp)  # [B, N, D]

            # Step 6: 应用全局权重
            avg_weight = avg_weight * self.weight_global.unsqueeze(0)
            avg_bias = avg_bias * self.bias_global.unsqueeze(0)

            # Step 7: 仿射变换
            x_out = avg_weight * x_normalized + avg_bias
        else:
            # CN: 直接使用通道特定参数
            x_out = x_normalized * self.weight + self.bias

        return x_out
