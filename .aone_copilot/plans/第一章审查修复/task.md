### 第一章审查修复 ###

# 第一章审查修复任务清单

## 跨章一致性修复

- [x] 1.1 修复"时域重构误差"→"时域预测误差"（chapter1.tex 约L84）
- [x] 1.2 在"本文研究内容"FSSM-AD 描述中补充 GST 模块（chapter1.tex 约L84）
- [x] 1.3 在"论文结构安排"第四章描述中补充 GST 模块（chapter1.tex 约L109）

## 引用格式修复（\cite → \citen）

### 1.2.1 基于预测的多变量时间序列分析方法
- [x] 2.1 修复 RNN/CNN 段：LSTNet、DeepAR（2处）
- [x] 2.2 修复 Transformer 段：Transformer、Li等人、Informer、Autoformer、FEDformer、PatchTST、iTransformer、Zeng等人（8处）
- [x] 2.3 修复 SSM 段：S4、SpaceTime、Mamba、TimeMachine、Time-SSM、SDE、MoU（7处）
- [x] 2.4 修复频域/分解段：FEDformer、FreTS、FITS、FreDN、Autoformer、TimeMixer、Non-stationary Transformer（7处）
- [x] 2.5 修复跨变量段：Crossformer、iTransformer、DUET（3处）

### 1.2.2 预测驱动的时间序列异常检测方法
- [x] 2.6 修复重构方法段：OmniAnomaly、USAD、TranAD、InterFusion（4处）
- [x] 2.7 修复预测方法段：Hundman等人、MTAD-GAT、MAD-GAN、GDN（4处）
- [x] 2.8 修复关联差异段：Anomaly Transformer、DCdetector（2处）
- [x] 2.9 修复频域方法段：TFAD、CATCH、FKM-AD（3处）

## 验证

- [x] 3.1 xelatex 编译验证
- [x] 3.2 file_grep 验证"时域重构误差"已清除
- [x] 3.3 file_grep 验证方法名+\cite 残留情况


updateAtTime: 2026/4/23 18:16:37

planId: ec7208ff-81c3-4fcb-903e-5edcabc02361