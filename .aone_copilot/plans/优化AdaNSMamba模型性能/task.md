### 优化AdaNSMamba模型性能 ###

# AdaNSMamba 第三轮优化任务清单

## 核心修复

- [x] 修改 `experiments/exp_long_term_forecasting.py`：训练前全量计算频率稳定性 S
- [x] 修改 `model/AdaNSMamba.py`：FlattenHead 改为单层 Linear 预测头
- [x] 修改 `model/AdaNSMamba.py`：移除 Mamba 层循环内多余的 residual norm
- [x] 修改 `model/AdaNSMamba.py`：添加权重初始化（参考 MixerModel）

## 验证

- [x] 清理 pyc 缓存
- [ ] 运行 ETTm1 验证（10 epoch），确认 MSE 低于 0.40（需用户手动执行）


updateAtTime: 2026/3/23 18:58:10

planId: 7cef958c-ba0d-4310-a4fe-80a2cf28fbb2