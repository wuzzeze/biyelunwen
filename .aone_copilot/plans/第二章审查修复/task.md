### 第二章审查修复 ###

# 第二章审查修复任务清单

## 引用格式修复（\cite → \citen）

### §2.1 状态空间模型段
- [x] 1.1 修复 S4、Gu等人(×2)、S4D/S5/Liquid-S4、Gu和Dao、Dao和Gu（约8处）
- [x] 1.2 修复 L110 大段方法名并列引用（S-Mamba/SiMBA/Timer/Chronos/MOMENT/UniTS/TTMs/ModernTCN/CrossGNN/TimeSiam/TFB/TimeSeriesLib 等，约12处）

### §2.2 序列分解段
- [x] 1.3 修复 Autoformer、ETSformer、TimeMixer、Non-stationary Transformer（4处）

### §2.3 频域分析段
- [x] 1.4 修复 FEDformer、FreTS、FITS、FreDo、CATCH、FreDN、DUET（7处）

### §2.4 其他关键技术段
- [x] 1.5 修复 KAN、Fourier-KAN（2处）

## Gumbel-Softmax 描述微调

- [x] 2.1 修改 §2.4.2 末尾（L238），将"利用 Gumbel-Softmax 采样"改为"借鉴 Gumbel-Softmax 的思想"并补充实际实现说明

## 符号统一

- [x] 3.1 修改 §2.5.1 MSE 公式（eq:ch2_mse）中 $S$ → $F$
- [x] 3.2 修改 §2.5.1 MAE 公式（eq:ch2_mae）中 $S$ → $F$
- [x] 3.3 修改 MSE/MAE 公式前后解释文字中的 $S$ → $F$

## 补充示意图

- [x] 4.1 在 §2.1.1 末尾添加 SSM 信号流图占位符
- [x] 4.2 在 §2.1.3 末尾添加 Mamba 选择性机制占位符
- [x] 4.3 生成序列分解可视化 PDF 并添加到 §2.2 末尾

## 验证

- [x] 5.1 xelatex 编译验证
- [x] 5.2 file_grep 验证方法名+\cite 残留情况
- [x] 5.3 file_grep 验证 $S$ → $F$ 替换完成


updateAtTime: 2026/4/23 19:28:14

planId: ec7208ff-81c3-4fcb-903e-5edcabc02361