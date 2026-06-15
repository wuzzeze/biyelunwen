### 优化AdaNSMamba模型性能 ###
第三轮优化：修复 4 个关键问题，将 AdaNSMamba 的 MSE 从 0.447 降至接近 DualMamba 的 0.326 水平。核心改动包括：全量计算频率稳定性 S、FlattenHead 改为单层 Linear、移除循环内多余的 residual norm、添加权重初始化。


# 第三轮优化 AdaNSMamba 模型性能

当前 AdaNSMamba 在 ETTm1 96→96 上 MSE=0.447，目标是接近 DualMamba 的 MSE=0.326。

## 性能对比

| 模型 | ETTm1 (96→96) MSE | MAE |
|------|-------------------|-----|
| AdaNSMamba (当前) | 0.447 | 0.450 |
| DualMamba | 0.326 | 0.368 |
| FITS 基线 | 0.348 | 0.376 |

## 根因分析

### 问题 1：FrequencyStabilityNorm 的稳定性度量 S 只用单个 batch 近似（最关键）

FredNormer 论文 Algorithm 1 要求在**整个训练集**上统计频率稳定性 S(k) = μ(A(k)) / σ(A(k))。当前代码在第一次 forward 时用 `compute_stability_from_batch` 仅从 128 个样本近似计算，统计量方差极大，导致频域加权效果大打折扣。

代码中已有 `compute_stability(dataloader)` 方法可遍历全量数据，但**从未被调用**。需要在训练开始前（第一个 epoch 之前）调用它。

### 问题 2：FlattenHead 使用两层 MLP 导致过拟合

当前使用 `dual_mamba_modules.py` 中的 FlattenHead，是两层 MLP：

```python
# 当前：两层 MLP（参数量大）
self.head = nn.Sequential(
    nn.Linear(nf, nf // 2),   # 1536 -> 768
    nn.GELU(),
    nn.Dropout(head_dropout),
    nn.Linear(nf // 2, target_window),  # 768 -> 96
)
```

对比所有其他模型：
- **SAMBA**：单层 `nn.Linear(nf, target_window)` + Dropout
- **PatchTST**：单层 `nn.Linear(nf, target_window)` + Dropout
- **iTransformer**：单层 `nn.Linear(d_model, pred_len)`

两层 MLP 在 ETTm1 这种小数据集上容易过拟合（中间层 768 维，参数量 1536×768 + 768×96 ≈ 125 万）。

> [!IMPORTANT]
> 不修改 `dual_mamba_modules.py` 中的 FlattenHead（DualMamba 也在用），而是在 AdaNSMamba 中定义自己的单层预测头。

### 问题 3：Mamba 层循环内 residual norm 导致过度归一化

对比 Block.forward() 内部逻辑：

```python
# Block 内部已经做了 Add -> LN -> Mixer
residual = (hidden_states + residual)  # Add
hidden_states = self.norm(residual)    # LN（Block 内部已 norm）
hidden_states = self.mixer(hidden_states)  # Mixer
```

Block 内部的 pre-norm 模式已经在每层对 residual 做了 LN。我们在循环外又加了 `residual = self.norm(residual)`，相当于**对 residual 做了两次 norm**。

对比 MixerModel（`mixer_seq_simple.py`）的标准写法：

```python
# MixerModel 标准写法：循环内不做额外 norm
for layer in self.layers:
    hidden_states, residual = layer(hidden_states, residual)
# 只在最后做一次
residual = (hidden_states + residual) if residual is not None else hidden_states
hidden_states = self.norm_f(residual)
```

> [!WARNING]
> SAMBA 在循环内加 norm 是因为它有双分支（time + var）需要额外稳定数值。单分支的 AdaNSMamba 应该遵循 MixerModel 的标准写法。

### 问题 4：缺少权重初始化

MixerModel 在 `__init__` 末尾调用了 `self.apply(partial(_init_weights, n_layer=n_layer, ...))` 做 scaled initialization（对 `out_proj.weight` 和 `fc2.weight` 缩放 `1/√(2*n_layer)`），防止深层网络梯度爆炸。AdaNSMamba 完全没有这个初始化。

## Proposed Changes

### 修复 1：训练前全量计算频率稳定性 S

#### [MODIFY] [exp_long_term_forecasting.py](file:///Users/wuziao/PycharmProjects/SAMBA/experiments/exp_long_term_forecasting.py)

在 `train()` 方法中，训练循环开始前，检测模型是否有 `freq_norm` 属性，如果有则调用全量统计：

```diff
  for epoch in range(self.args.train_epochs):
```

在这行之前插入：

```python
        # AdaNSMamba: 训练前全量计算频率稳定性度量
        if hasattr(self.model, 'freq_norm') and not self.model.freq_norm.stability_computed:
            print('Computing frequency stability from training data...')
            self.model.freq_norm.compute_stability(train_loader)
            print('Frequency stability computed.')
```

---

### 修复 2：AdaNSMamba 使用单层 Linear 预测头

#### [MODIFY] [AdaNSMamba.py](file:///Users/wuziao/PycharmProjects/SAMBA/model/AdaNSMamba.py)

将 FlattenHead 替换为与 SAMBA/PatchTST 一致的单层 Linear 预测头：

```diff
- from layers.dual_mamba_modules import PatchEmbedding, FlattenHead
+ from layers.dual_mamba_modules import PatchEmbedding
```

在 `__init__` 中替换预测头定义：

```diff
  # ========== 模块 5: 预测头 ==========
  head_nf = self.d_model * self.num_patches
- self.head = FlattenHead(
-     n_vars=self.enc_in,
-     nf=head_nf,
-     target_window=self.pred_len,
-     head_dropout=dropout,
- )
+ self.head_flatten = nn.Flatten(start_dim=-2)
+ self.head_linear = nn.Linear(head_nf, self.pred_len)
+ self.head_dropout = nn.Dropout(dropout)
```

在 `forecast()` 中替换预测头调用：

```diff
  # 预测头
- dec_out = self.head(x)  # [B, N, pred_len]
+ dec_out = self.head_flatten(x)  # [B, N, d_model * num_patches]
+ dec_out = self.head_linear(dec_out)  # [B, N, pred_len]
+ dec_out = self.head_dropout(dec_out)
```

---

### 修复 3：移除循环内多余的 residual norm

#### [MODIFY] [AdaNSMamba.py](file:///Users/wuziao/PycharmProjects/SAMBA/model/AdaNSMamba.py)

回到 MixerModel 的标准写法：

```diff
  # ========== Mamba Layers ==========
  residual = None
  for layer in self.layers:
      x, residual = layer(x, residual)
-     if residual is not None:
-         residual = self.norm(residual)

  # 最终归一化（MixerModel 标准写法）
  if residual is not None:
-     x = self.norm(x + residual)
+     residual = x + residual
+     x = self.norm(residual)
  else:
      x = self.norm(x)
```

---

### 修复 4：添加权重初始化

#### [MODIFY] [AdaNSMamba.py](file:///Users/wuziao/PycharmProjects/SAMBA/model/AdaNSMamba.py)

在文件顶部添加导入：

```diff
+ import math
+ from functools import partial
```

在 `__init__` 末尾（`self.dropout = nn.Dropout(dropout)` 之后）添加权重初始化：

```python
        # 权重初始化（参考 MixerModel）
        self.apply(partial(self._init_weights, n_layer=self.e_layers))
```

在 Model 类中添加静态方法：

```python
    @staticmethod
    def _init_weights(module, n_layer, initializer_range=0.02):
        if isinstance(module, nn.Linear):
            if module.bias is not None:
                if not getattr(module.bias, "_no_reinit", False):
                    nn.init.zeros_(module.bias)
        for name, p in module.named_parameters():
            if name in ["out_proj.weight", "fc2.weight"]:
                nn.init.kaiming_uniform_(p, a=math.sqrt(5))
                with torch.no_grad():
                    p /= math.sqrt(n_layer)
```

## Verification Plan

### Automated Tests

1. 清理 pyc 缓存：
```bash
find /Users/wuziao/PycharmProjects/SAMBA -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null
```

2. 运行 ETTm1 验证（10 epoch）：
```bash
cd /Users/wuziao/PycharmProjects/SAMBA
source .venv/bin/activate
export PYTORCH_ENABLE_MPS_FALLBACK=1
python -u run.py \
  --is_training 1 --root_path ./dataset/ --data_path ETTm1.csv \
  --model_id ETTm1_96_96 --model AdaNSMamba --data ETTm1 \
  --features M --seq_len 96 --label_len 48 --pred_len 96 \
  --e_layers 2 --d_layers 2 --enc_in 7 --dec_in 7 --c_out 7 \
  --d_model 128 --d_ff 128 --d_state1 16 --d_state2 16 \
  --patch_len 16 --stride 8 --batch_size 128 --learning_rate 0.0001 \
  --train_epochs 10 --itr 1 --lradj cosine --num_workers 0 --des 'Exp'
```

3. 验证标准：
   - MSE 应低于 0.40（当前 0.447）
   - 目标接近 DualMamba 的 0.326
   - 训练日志应显示 "Computing frequency stability from training data..."

### Manual Verification

- 如果 MSE 仍偏高，可尝试调整超参数（如 learning_rate、d_model）
- 对比有无 FrequencyStabilityNorm 的效果（bypass 测试）


updateAtTime: 2026/3/23 18:58:10

planId: 7cef958c-ba0d-4310-a4fe-80a2cf28fbb2