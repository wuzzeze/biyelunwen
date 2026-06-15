### adansmamba-round4-gradient-fix ###
修复 FrequencyStabilityNorm 梯度流阻断、ChannelAdaptiveAffine 初始化错误，并调整 FreqNorm/RevIN 顺序，使 AdaNSMamba 的可学习频域归一化真正生效。


# 第四轮修复：FrequencyStabilityNorm 梯度流修复与模块初始化修正

## 背景

当前 AdaNSMamba 的 FrequencyStabilityNorm 模块存在严重的梯度流阻断问题：`forward()` 中将输入张量通过 `x.cpu()` 移到 CPU 执行 FFT，导致可学习参数 `W_r, B_r, W_i, B_i` 的梯度完全无法回传到 MPS 设备上的优化器。经验证 MPS 设备已支持 FFT 的 forward 和 backward，可以直接在原设备上执行。

> [!CAUTION]
> 当前 FrequencyStabilityNorm 的 4 个可学习参数（W_r, B_r, W_i, B_i）在训练过程中**完全不会更新**，模块等同于一个固定的频率加权器，丧失了自适应学习能力。

## Proposed Changes

### Component 1: FrequencyStabilityNorm 梯度流修复

#### [MODIFY] [adansmamba_modules.py](file:///Users/wuziao/PycharmProjects/SAMBA/layers/adansmamba_modules.py)

**修改 1: `forward()` 方法 — 移除 CPU 转换，直接在原设备执行 FFT**

当前代码（第113-131行）：
```python
x_cpu = x.cpu().float()
F_complex = torch.fft.rfft(x_cpu, dim=1)
F_real = F_complex.real
F_imag = F_complex.imag

S = self.stability.to(x_cpu.device)
weight_r = S * self.W_r.to(x_cpu.device) + self.B_r.to(x_cpu.device)
weight_i = S * self.W_i.to(x_cpu.device) + self.B_i.to(x_cpu.device)
...
return x_normed.to(device)
```

修改为（直接在原设备上执行，保持梯度流完整）：
```python
# Step 1: DFT（直接在原设备执行，保持梯度流）
F_complex = torch.fft.rfft(x, dim=1)  # [B, freq_dim, N]
F_real = F_complex.real  # [B, freq_dim, N]
F_imag = F_complex.imag  # [B, freq_dim, N]

# Step 2: 频率稳定性加权（FredNormer 公式）
S = self.stability  # [freq_dim, N], buffer 已在正确设备上
weight_r = S * self.W_r + self.B_r  # [freq_dim, N]
weight_i = S * self.W_i + self.B_i  # [freq_dim, N]
...
return x_normed
```

关键变化：
- 移除 `x.cpu()` 和 `.to(device)` 转换
- 移除 `self.W_r.to(x_cpu.device)` 等冗余设备转换（参数本身已在正确设备上）
- FFT/IFFT 直接在 MPS 上执行，梯度可正常回传

**修改 2: `compute_stability()` 方法 — 统计完成后将 buffer 移到模型设备**

当前 `compute_stability()` 在 CPU 上计算 S 并 copy 到 buffer，但 buffer 的设备取决于模型所在设备。由于 `compute_stability` 在模型 `.to(device)` 之后调用（在 exp 的 train 中），buffer 已在 MPS 上，所以需要确保 copy 时设备一致。

修改：在 `self.stability.copy_(S)` 前添加 `S = S.to(self.stability.device)`。

---

### Component 2: ChannelAdaptiveAffine 初始化修复

#### [MODIFY] [adansmamba_modules.py](file:///Users/wuziao/PycharmProjects/SAMBA/layers/adansmamba_modules.py)

**修改: `bias_global` 初始化从 `ones` 改为 `zeros`**

当前代码（第145行）：
```python
self.bias_global = nn.Parameter(torch.ones(num_channels, num_features))
```

修改为：
```python
self.bias_global = nn.Parameter(torch.zeros(num_channels, num_features))
```

原因：bias 参数的初始值应为 0（恒等映射的偏置项），初始化为 1 会在训练初期引入不必要的偏移。

---

### Component 3: FrequencyStabilityNorm 与 RevIN 顺序调整

#### [MODIFY] [AdaNSMamba.py](file:///Users/wuziao/PycharmProjects/SAMBA/model/AdaNSMamba.py)

**修改: `forecast()` 中先做 RevIN 归一化，再做 FrequencyStabilityNorm**

当前顺序：
```
x_enc → FreqNorm → RevIN → PatchEmbed → Mamba → Head → RevIN_denorm → output
```

调整为：
```
x_enc → RevIN → FreqNorm → PatchEmbed → Mamba → Head → RevIN_denorm → output
```

原因：
1. RevIN 先去除时域的均值和方差非平稳性，使信号更干净
2. FreqNorm 在归一化后的信号上做频域加权，处理的是更纯粹的频率模式
3. 这符合 FredNormer 论文中"先标准化再频域处理"的最佳实践

具体代码变化在 `forecast()` 方法中，将 RevIN 归一化代码块移到 FreqNorm 之前。

---

## Verification Plan

### Automated Tests
```bash
# 运行 ETTm1 96→96 验证（10 epoch）
python -u run.py \
  --is_training 1 \
  --model_id ETTm1_96_96 \
  --model AdaNSMamba \
  --data ETTm1 \
  --features M \
  --seq_len 96 \
  --pred_len 96 \
  --e_layers 2 \
  --d_model 128 \
  --d_ff 256 \
  --train_epochs 10 \
  --batch_size 32 \
  --learning_rate 0.001 \
  --des 'round4_gradient_fix'
```

目标：MSE 低于 0.398（第三轮恢复 FlattenHead 后的结果），期望接近 0.35。

### Manual Verification
- 训练日志中确认 FrequencyStabilityNorm 的参数（W_r, B_r, W_i, B_i）在训练过程中有梯度更新
- 确认无 NaN/Inf 出现


updateAtTime: 2026/3/24 11:28:46

planId: 7cef958c-ba0d-4310-a4fe-80a2cf28fbb2