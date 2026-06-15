### adansmamba-round5-optimization-and-logging ###

# 第五轮优化任务清单

## 修改 experiments/exp_long_term_forecasting.py

- [x] 修改 _select_optimizer()：为 AdaNSMamba 的 FreqNorm 参数设置独立学习率（lr * 0.1）
- [x] 修改 train()：训练开始前记录模型参数量、数据集大小、关键超参数
- [x] 修改 train()：每个 epoch 结束后通过 logging 记录 train/vali/test loss、学习率、耗时、是否最佳
- [x] 修改 train()：早停时记录最佳 epoch 和最佳 vali_loss
- [x] 修改 train()：训练结束后记录总训练时间

## 验证

- [x] 清理 pyc 缓存
- [ ] 运行 ETTm1 96→96 验证（10 epoch），确认日志丰富且 MSE 不退化（需用户手动执行）


updateAtTime: 2026/3/24 15:41:31

planId: 7cef958c-ba0d-4310-a4fe-80a2cf28fbb2