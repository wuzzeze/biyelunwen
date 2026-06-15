### adansmamba-round4-gradient-fix ###

# 第四轮修复任务清单

## 修改 layers/adansmamba_modules.py

- [x] 修复 FrequencyStabilityNorm.forward()：移除 x.cpu() 转换，直接在原设备执行 FFT/IFFT，保持梯度流完整
- [x] 修复 FrequencyStabilityNorm.compute_stability()：确保 S 在 copy 到 buffer 前设备一致
- [x] 修复 ChannelAdaptiveAffine.__init__()：bias_global 初始化从 ones 改为 zeros

## 修改 model/AdaNSMamba.py

- [x] 调整 forecast() 中 RevIN 和 FrequencyStabilityNorm 的顺序：先 RevIN 再 FreqNorm

## 验证

- [x] 清理 pyc 缓存
- [x] 运行 ETTm1 96→96 验证（10 epoch），确认 MSE 低于 0.398（实际 MSE=0.3805，达标）


updateAtTime: 2026/3/24 11:28:46

planId: 7cef958c-ba0d-4310-a4fe-80a2cf28fbb2