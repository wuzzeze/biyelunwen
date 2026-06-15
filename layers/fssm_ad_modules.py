"""
FSSM-AD 核心模块
基于频域感知状态空间模型的预测驱动异常检测

模块列表：
- FrequencyPatching: FFT + 频域分片
- FourierKANProjection: Fourier-KAN 投影层
- EnergyAwareChannelFusion: 能量感知的频带级通道融合模块
- GatedSharpeningTemperature: 门控锐化温度机制
- DualDomainAnomalyScorer: 双域异常评分器
- FlattenHead_AD: 异常检测预测头
"""

import math
import torch
import torch.nn as nn
import torch.nn.functional as F
from einops import rearrange


class FrequencyPatching(nn.Module):
    """
    频域分片模块
    将时间序列经 FFT 变换后，将频域切分为 L 个频带 Patch

    数据流:
        输入 x [B, N, T]
        → FFT → 实部/虚部 [B, N, T]
        → unfold → [B, N, L, patch_size]
        → 拼接实部虚部 → [B, N, L, patch_size*2]
        → 重排 → [B, L, N, patch_size*2]
    """
    def __init__(self, seq_len, patch_size=16, patch_stride=8):
        super().__init__()
        self.seq_len = seq_len
        self.patch_size = patch_size
        self.patch_stride = patch_stride
        self.num_patches = (seq_len - patch_size) // patch_stride + 1

    def forward(self, x):
        # x: [B, N, T]
        # FFT 变换（MPS 不支持 FFT，需在 CPU 执行）
        device = x.device
        x_cpu = x.cpu().float()
        x_freq = torch.fft.fft(x_cpu, dim=-1)
        x_real = x_freq.real.to(device)
        x_imag = x_freq.imag.to(device)

        # 频域分片
        x_real_patches = x_real.unfold(dimension=-1, size=self.patch_size, step=self.patch_stride)
        x_imag_patches = x_imag.unfold(dimension=-1, size=self.patch_size, step=self.patch_stride)
        # [B, N, L, patch_size]

        # 拼接实部和虚部
        x_patches = torch.cat([x_real_patches, x_imag_patches], dim=-1)
        # [B, N, L, patch_size*2]

        # 重排为 patch-wise 格式
        x_patches = x_patches.permute(0, 2, 1, 3)
        # [B, L, N, patch_size*2]

        return x_patches, x_real, x_imag


class FourierKANProjection(nn.Module):
    """
    Fourier-KAN 投影层
    使用 Fourier 基函数增强周期性和非线性表达能力

    数学公式:
        phi(x) = [sin(2*pi*f_1*x), ..., sin(2*pi*f_F*x),
                  cos(2*pi*f_1*x), ..., cos(2*pi*f_F*x)]
        h_fourier = U @ V @ phi(x) + b
        h = h_linear + h_fourier
    """
    def __init__(self, input_dim, d_model, n_freqs=16, rank=8):
        super().__init__()
        self.input_dim = input_dim
        self.d_model = d_model
        self.n_freqs = n_freqs

        # 线性投影分支
        self.linear_proj = nn.Linear(input_dim, d_model)

        # Fourier 基函数的频率参数
        freqs = torch.linspace(1.0, n_freqs, n_freqs)
        self.register_buffer('freqs', freqs)

        # 低秩投影: U @ V @ phi(x)
        fourier_dim = 2 * n_freqs * input_dim  # sin + cos
        self.V = nn.Linear(fourier_dim, rank, bias=False)
        self.U = nn.Linear(rank, d_model, bias=False)
        self.bias = nn.Parameter(torch.zeros(d_model))

        # 缩放因子
        self.scale = nn.Parameter(torch.tensor(1.0))

    def forward(self, x):
        # x: [B, L, N, input_dim]
        B, L, N, D = x.shape

        # 线性分支
        h_linear = self.linear_proj(x)  # [B, L, N, d_model]

        # Fourier 分支
        # 缩放输入
        x_scaled = x / self.scale

        # 计算 Fourier 基函数
        # x_scaled: [B, L, N, D], freqs: [F]
        x_expanded = x_scaled.unsqueeze(-1) * self.freqs  # [B, L, N, D, F]
        x_expanded = x_expanded * 2 * math.pi

        sin_features = torch.sin(x_expanded)  # [B, L, N, D, F]
        cos_features = torch.cos(x_expanded)  # [B, L, N, D, F]

        # 拼接并展平
        fourier_features = torch.cat([sin_features, cos_features], dim=-1)  # [B, L, N, D, 2F]
        fourier_features = fourier_features.reshape(B, L, N, -1)  # [B, L, N, D*2F]

        # 低秩投影
        h_fourier = self.U(self.V(fourier_features)) + self.bias  # [B, L, N, d_model]

        # 融合
        h = h_linear + h_fourier

        return h


class EnergyAwareChannelFusion(nn.Module):
    """
    能量感知的频带级通道融合模块
    结合 CATCH 的 CFM 和 FKM-AD 的能量特征

    数据流:
        输入 x [B*L, N, d_model]
        → Q/K/V 投影
        → 计算注意力分数
        → 能量特征调制注意力权重
        → 掩码注意力输出
    """
    def __init__(self, d_model, n_heads=2, head_dim=64, dropout=0.2):
        super().__init__()
        self.d_model = d_model
        self.n_heads = n_heads
        self.head_dim = head_dim
        self.d_k = math.sqrt(head_dim)
        inner_dim = n_heads * head_dim

        self.to_q = nn.Linear(d_model, inner_dim)
        self.to_k = nn.Linear(d_model, inner_dim)
        self.to_v = nn.Linear(d_model, inner_dim)
        self.to_out = nn.Sequential(
            nn.Linear(inner_dim, d_model),
            nn.Dropout(dropout),
        )

        # 能量感知的掩码生成器
        self.energy_proj = nn.Sequential(
            nn.Linear(d_model, d_model // 2),
            nn.GELU(),
            nn.Linear(d_model // 2, 1),
        )

        # 通道掩码生成器（参考 CATCH）
        self.mask_generator = nn.Sequential(
            nn.Linear(d_model, d_model // 2, bias=False),
            nn.GELU(),
            nn.Linear(d_model // 2, 1, bias=False),
            nn.Sigmoid(),
        )

    def forward(self, x):
        # x: [B_L, N, d_model]  (B_L = batch_size * num_patches)
        B_L, N, D = x.shape

        # 计算能量特征
        energy = self.energy_proj(x).squeeze(-1)  # [B_L, N]
        energy_score = torch.log(1 + energy.pow(2).mean(dim=-1, keepdim=True))  # [B_L, 1]

        # 生成通道掩码
        # 对每对通道计算掩码权重
        mask_logits = self.mask_generator(x)  # [B_L, N, 1]
        # 通过外积生成 N×N 掩码矩阵
        mask_weights = torch.sigmoid(
            mask_logits @ mask_logits.transpose(-1, -2) / math.sqrt(D)
        )  # [B_L, N, N]

        # 保留自连接
        eye = torch.eye(N, device=x.device).unsqueeze(0)
        channel_mask = mask_weights * (1 - eye) + eye

        # 能量调制：能量异常的通道降低融合权重
        energy_weight = torch.sigmoid(-energy)  # 能量越大，权重越小 [B_L, N]
        energy_mask = energy_weight.unsqueeze(1) * energy_weight.unsqueeze(2)  # [B_L, N, N]
        channel_mask = channel_mask * energy_mask

        # Q/K/V 投影
        q = rearrange(self.to_q(x), 'b n (h d) -> b h n d', h=self.n_heads)
        k = rearrange(self.to_k(x), 'b n (h d) -> b h n d', h=self.n_heads)
        v = rearrange(self.to_v(x), 'b n (h d) -> b h n d', h=self.n_heads)

        # 注意力计算
        scores = torch.einsum('b h i d, b h j d -> b h i j', q, k) / self.d_k

        # 应用通道掩码
        large_neg = -1e9
        attn_mask = channel_mask.unsqueeze(1)  # [B_L, 1, N, N]
        scores = scores * attn_mask + (1 - attn_mask) * large_neg

        attn = F.softmax(scores, dim=-1)
        out = torch.einsum('b h i j, b h j d -> b h i d', attn, v)
        out = rearrange(out, 'b h n d -> b n (h d)')
        out = self.to_out(out)

        return out, energy_score


class GatedSharpeningTemperature(nn.Module):
    """
    门控锐化温度机制
    通过可学习的温度参数锐化门控信号，增强异常信号的区分度

    数学公式:
        z' = (z - mu) / gamma_z
        g_t = tanh(Conv1D(delta_t))
        x = x * (1 + alpha * g_t)
    """
    def __init__(self, d_model, conv_kernel=5):
        super().__init__()
        self.d_model = d_model

        # 温度参数
        self.gamma_z = nn.Parameter(torch.ones(1) * 0.5)

        # 时间门控卷积
        self.gate_conv = nn.Conv1d(
            d_model, d_model, kernel_size=conv_kernel,
            padding=conv_kernel // 2, groups=d_model
        )

        # 幅度调制系数
        self.alpha = nn.Parameter(torch.tensor(0.1))

    def forward(self, x, z=None):
        # x: [B, L, d_model] - 主特征
        # z: [B, L, d_model] - 门控分支（如果为 None，使用 x 自身）
        if z is None:
            z = x

        B, L, D = x.shape

        # 温度锐化
        z_mean = z.mean(dim=1, keepdim=True)
        gamma = self.gamma_z.clamp(min=0.01)
        z_sharp = (z - z_mean) / gamma  # [B, L, D]

        # 时间门控
        z_conv = self.gate_conv(z_sharp.transpose(1, 2)).transpose(1, 2)  # [B, L, D]
        g_t = torch.tanh(z_conv)

        # 幅度调制
        alpha = self.alpha.clamp(min=0.0, max=1.0)
        x_out = x * (1 + alpha * g_t)

        return x_out


class DualDomainAnomalyScorer(nn.Module):
    """
    双域预测异常评分器
    融合时域预测误差和频域能量偏差

    数学公式:
        S_temp = mean((X - X_hat)^2, dim=-1)  # 时域预测误差
        S_energy = log(1 + mean(x_state^2) / N)  # 频域能量分数
        S = S_temp + lambda * S_energy
    """
    def __init__(self, score_lambda=0.2):
        super().__init__()
        self.score_lambda = score_lambda

    def forward(self, x_true, x_pred, energy_scores=None):
        # x_true: [B, F, N] 真实未来值
        # x_pred: [B, F, N] 预测值
        # energy_scores: [B, L] 能量分数（来自 CFM）

        # 时域预测误差
        temp_score = torch.mean((x_true - x_pred) ** 2, dim=-1)  # [B, F]

        if energy_scores is not None:
            # 将能量分数插值到时间步维度
            B, T = temp_score.shape
            L = energy_scores.shape[1]
            energy_interp = F.interpolate(
                energy_scores.unsqueeze(1), size=T, mode='linear', align_corners=False
            ).squeeze(1)  # [B, T]

            # 融合
            score = temp_score + self.score_lambda * energy_interp
        else:
            score = temp_score

        return score


class SimpleMambaBlock(nn.Module):
    """
    纯 PyTorch 实现的轻量 Mamba Block
    不依赖 mamba_ssm 包，可在 CPU/MPS 上运行

    实现选择性状态空间模型的核心逻辑：
        x, z = split(Linear(input))
        x = Conv1D(x)
        dt, B, C = split(Linear(x))
        y = SSM_scan(x, dt, A, B, C)
        output = Linear(y * silu(z))
    """
    def __init__(self, d_model, d_state=16, d_conv=4, expand=2):
        super().__init__()
        self.d_model = d_model
        self.d_state = d_state
        self.d_conv = d_conv
        self.d_inner = int(expand * d_model)
        self.dt_rank = math.ceil(d_model / 16)

        # 输入投影
        self.in_proj = nn.Linear(d_model, self.d_inner * 2, bias=False)

        # 因果卷积
        self.conv1d = nn.Conv1d(
            self.d_inner, self.d_inner,
            kernel_size=d_conv, padding=d_conv - 1,
            groups=self.d_inner,
        )

        # SSM 参数投影
        self.x_proj = nn.Linear(self.d_inner, self.dt_rank + d_state * 2, bias=False)
        self.dt_proj = nn.Linear(self.dt_rank, self.d_inner, bias=True)

        # A 参数 (S4D 初始化)
        A = torch.arange(1, d_state + 1, dtype=torch.float32).unsqueeze(0).expand(self.d_inner, -1)
        self.A_log = nn.Parameter(torch.log(A))
        self.A_log._no_weight_decay = True

        # D 参数
        self.D = nn.Parameter(torch.ones(self.d_inner))
        self.D._no_weight_decay = True

        # 输出投影
        self.out_proj = nn.Linear(self.d_inner, d_model, bias=False)

        # 初始化 dt_proj bias
        dt = torch.exp(
            torch.rand(self.d_inner) * (math.log(0.1) - math.log(0.001)) + math.log(0.001)
        )
        inv_dt = dt + torch.log(-torch.expm1(-dt))
        with torch.no_grad():
            self.dt_proj.bias.copy_(inv_dt)
        self.dt_proj.bias._no_reinit = True

    def forward(self, x):
        # x: [B, L, D]
        B, L, D = x.shape

        # 投影
        xz = self.in_proj(x)  # [B, L, 2*d_inner]
        x_inner, z = xz.chunk(2, dim=-1)  # 各 [B, L, d_inner]

        # 因果卷积
        x_inner = x_inner.transpose(1, 2)  # [B, d_inner, L]
        x_inner = self.conv1d(x_inner)[:, :, :L]  # [B, d_inner, L]
        x_inner = x_inner.transpose(1, 2)  # [B, L, d_inner]

        # SSM 参数
        x_dbl = self.x_proj(x_inner)  # [B, L, dt_rank + 2*d_state]
        dt, B_param, C_param = torch.split(
            x_dbl, [self.dt_rank, self.d_state, self.d_state], dim=-1
        )

        # dt 投影
        dt = self.dt_proj(dt)  # [B, L, d_inner]
        dt = F.softplus(dt)  # 确保 dt > 0

        # A 参数
        A = -torch.exp(self.A_log.float())  # [d_inner, d_state]

        # 选择性扫描（纯 PyTorch 实现）
        y = self._selective_scan(x_inner, dt, A, B_param, C_param)

        # 门控
        y = y * F.silu(z)

        # 输出投影
        out = self.out_proj(y)

        return out

    def _selective_scan(self, u, delta, A, B, C):
        """
        选择性扫描的纯 PyTorch 实现

        Args:
            u: [B, L, d_inner] 输入
            delta: [B, L, d_inner] 步长
            A: [d_inner, d_state] 状态转移矩阵
            B: [B, L, d_state] 输入矩阵
            C: [B, L, d_state] 输出矩阵

        Returns:
            y: [B, L, d_inner] 输出
        """
        B_batch, L, d_inner = u.shape
        d_state = A.shape[1]

        # 离散化
        # dA = exp(delta * A)
        deltaA = torch.einsum('bld,dn->bldn', delta, A)  # [B, L, d_inner, d_state]
        dA = torch.exp(deltaA)

        # dB = delta * B
        deltaB = torch.einsum('bld,bln->bldn', delta, B)  # [B, L, d_inner, d_state]
        dBu = deltaB * u.unsqueeze(-1)  # [B, L, d_inner, d_state]

        # 扫描
        x = torch.zeros(B_batch, d_inner, d_state, device=u.device, dtype=u.dtype)
        ys = []
        for i in range(L):
            x = dA[:, i] * x + dBu[:, i]  # [B, d_inner, d_state]
            y_i = torch.einsum('bdn,bn->bd', x, C[:, i])  # [B, d_inner]
            ys.append(y_i)

        y = torch.stack(ys, dim=1)  # [B, L, d_inner]

        # 加上 D * u (skip connection)
        y = y + u * self.D

        return y


class MambaEncoderLayer(nn.Module):
    """
    Mamba 编码器层（带 LayerNorm 和残差连接）
    """
    def __init__(self, d_model, d_state=16, d_conv=4, expand=2, dropout=0.1):
        super().__init__()
        self.norm = nn.LayerNorm(d_model)
        self.mamba = SimpleMambaBlock(d_model, d_state, d_conv, expand)
        self.dropout = nn.Dropout(dropout)

    def forward(self, x):
        # x: [B, L, D]
        residual = x
        x = self.norm(x)
        x = self.mamba(x)
        x = self.dropout(x)
        x = residual + x
        return x


class FlattenHead_AD(nn.Module):
    """
    异常检测预测头
    将编码器输出投影到目标预测长度，再通过 iFFT 变换回时域
    """
    def __init__(self, n_vars, num_patches, d_model, pred_len, head_dropout=0.1):
        super().__init__()
        self.n_vars = n_vars
        self.pred_len = pred_len
        nf = num_patches * d_model

        # 实部预测头
        self.head_real = nn.Sequential(
            nn.Flatten(start_dim=-2),
            nn.Linear(nf, nf // 2),
            nn.GELU(),
            nn.Dropout(head_dropout),
            nn.Linear(nf // 2, pred_len),
        )

        # 虚部预测头
        self.head_imag = nn.Sequential(
            nn.Flatten(start_dim=-2),
            nn.Linear(nf, nf // 2),
            nn.GELU(),
            nn.Dropout(head_dropout),
            nn.Linear(nf // 2, pred_len),
        )

        # iFFT 后的实虚部组合
        self.ircom = nn.Linear(pred_len * 2, pred_len)

    def forward(self, x):
        # x: [B, N, L, d_model]

        # 预测频域实部和虚部
        x_real = self.head_real(x)  # [B, N, pred_len]
        x_imag = self.head_imag(x)  # [B, N, pred_len]

        # 构建复数频谱
        device = x.device
        complex_z = torch.complex(x_real.cpu().float(), x_imag.cpu().float())

        # iFFT 变换回时域
        z = torch.fft.ifft(complex_z)
        z_real = z.real.to(device)
        z_imag = z.imag.to(device)

        # 线性组合实部和虚部
        z_out = self.ircom(torch.cat([z_real, z_imag], dim=-1))  # [B, N, pred_len]

        return z_out
