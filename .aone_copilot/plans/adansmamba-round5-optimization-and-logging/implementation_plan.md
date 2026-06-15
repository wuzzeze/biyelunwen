### adansmamba-round5-optimization-and-logging ###
第五轮优化：为 FrequencyStabilityNorm 的可学习参数设置独立的较小学习率（避免 FFT 域参数更新过快导致不稳定），并丰富训练日志记录（每 epoch 记录详细的 loss、lr、时间、模型参数统计等信息）。


# 第五轮优化：FreqNorm 独立学习率 + 训练日志丰富化

## 背景

第四轮修复后 ETTm1 96→192 MSE=0.3805，梯度流已恢复。当前存在两个问题：
1. FrequencyStabilityNorm 的可学习参数（W_r, B_r, W_i, B_i）与 Mamba 层共享同一学习率，但 FFT 域参数的梯度尺度与时域参数差异较大，可能导致训练不稳定
2. 训练日志过于简单，仅记录最终的 mse/mae，缺少每 epoch 的详细训练过程信息

## Proposed Changes

### Component 1: FreqNorm 独立学习率

#### [MODIFY] [exp_long_term_forecasting.py](file:///Users/wuziao/PycharmProjects/SAMBA/experiments/exp_long_term_forecasting.py)

**修改: `_select_optimizer()` 方法 — 为 FreqNorm 参数设置独立学习率**

当前代码：
```python
def _select_optimizer(self):
    model_optim = optim.Adam(self.model.parameters(), lr=self.args.learning_rate)
    return model_optim
```

修改为：对 AdaNSMamba 模型，将参数分为两组：
- **FreqNorm 参数**（W_r, B_r, W_i, B_i）：使用 `lr * 0.1` 的较小学习率
- **其他参数**：使用正常学习率

```python
def _select_optimizer(self):
    if self.args.model == 'AdaNSMamba' and hasattr(self.model, 'freq_norm'):
        freq_norm_params = list(self.model.freq_norm.parameters())
        freq_norm_ids = set(id(p) for p in freq_norm_params)
        other_params = [p for p in self.model.parameters() if id(p) not in freq_norm_ids]
        model_optim = optim.Adam([
            {'params': other_params},
            {'params': freq_norm_params, 'lr': self.args.learning_rate * 0.1},
        ], lr=self.args.learning_rate)
    else:
        model_optim = optim.Adam(self.model.parameters(), lr=self.args.learning_rate)
    return model_optim
```

原因：FFT 域的参数直接作用于频率分量的缩放，梯度尺度通常比时域参数大。使用较小的学习率可以让 FreqNorm 更稳定地学习频率加权模式，避免训练初期的震荡。

---

### Component 2: 训练日志丰富化

#### [MODIFY] [exp_long_term_forecasting.py](file:///Users/wuziao/PycharmProjects/SAMBA/experiments/exp_long_term_forecasting.py)

**修改: `train()` 方法 — 在训练循环中添加详细的日志记录**

需要记录的信息：
1. **训练开始时**：模型参数量、数据集大小、关键超参数
2. **每个 epoch 结束时**：train_loss、vali_loss、test_loss、当前学习率、epoch 耗时、是否为最佳模型
3. **早停时**：最佳 epoch、最佳 vali_loss
4. **训练结束时**：总训练时间、最终测试指标

具体修改点：

**修改 1**: 在 `for epoch` 循环前添加训练开始日志
```python
# 记录训练开始信息
total_params = sum(p.numel() for p in self.model.parameters())
trainable_params = sum(p.numel() for p in self.model.parameters() if p.requires_grad)
logging.info(f'Model: {self.args.model} | Total params: {total_params:,} | Trainable: {trainable_params:,}')
logging.info(f'Train samples: {len(train_data)} | Val samples: {len(vali_data)} | Test samples: {len(test_data)}')
logging.info(f'Seq_len: {self.args.seq_len} | Pred_len: {self.args.pred_len} | d_model: {self.args.d_model} | e_layers: {self.args.e_layers}')
logging.info(f'LR: {self.args.learning_rate} | Batch: {self.args.batch_size} | Epochs: {self.args.train_epochs} | Patience: {self.args.patience}')
total_train_time = time.time()
```

**修改 2**: 在每个 epoch 结束后（`print("Epoch: {0}, Steps: {1} ..."` 之后）添加 logging
```python
current_lr = model_optim.param_groups[0]['lr']
epoch_duration = time.time() - epoch_time
is_best = vali_loss < early_stopping.best_score if early_stopping.best_score is not None else True
best_marker = ' *BEST*' if is_best else ''
logging.info(f'Epoch {epoch+1}/{self.args.train_epochs} ({epoch_duration:.1f}s) | '
             f'Train: {train_loss:.6f} | Vali: {vali_loss:.6f} | Test: {test_loss:.6f} | '
             f'LR: {current_lr:.2e}{best_marker}')
```

**修改 3**: 在早停后添加日志
```python
if early_stopping.early_stop:
    logging.info(f'Early stopping at epoch {epoch+1}. Best vali_loss: {early_stopping.val_loss_min:.6f}')
    print("Early stopping")
    break
```

**修改 4**: 在训练结束后（加载最佳模型前）添加总结日志
```python
total_time = time.time() - total_train_time
logging.info(f'Training completed in {total_time:.1f}s ({total_time/60:.1f}min). Loading best model.')
```

---

## Verification Plan

### Automated Tests
```bash
# 运行 ETTm1 96→96 验证（10 epoch），确认日志输出正确且 MSE 不退化
python -u run.py \
  --is_training 1 --model_id ETTm1_96_96 --model AdaNSMamba \
  --data ETTm1 --features M --seq_len 96 --pred_len 96 \
  --e_layers 2 --d_model 128 --d_ff 256 \
  --train_epochs 10 --batch_size 128 --learning_rate 0.0001 \
  --des 'round5_freqnorm_lr'
```

### Manual Verification
- 检查训练日志中是否包含每 epoch 的详细信息（train/vali/test loss、lr、耗时）
- 确认 FreqNorm 参数使用了独立的较小学习率
- 确认 MSE 不退化（应 <= 0.3805）


updateAtTime: 2026/3/24 15:41:31

planId: 7cef958c-ba0d-4310-a4fe-80a2cf28fbb2