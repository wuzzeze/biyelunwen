### AdaNSMamba模型实现 ###
# AdaNSMamba 模型实现任务清单

## 核心模块开发

- [ ] 阅读 `layers/mixer_seq_simple.py`，确认 Mamba 层的接口和 LayerNorm 的位置
- [ ] 阅读 `layers/Embed.py`，确认 PatchEmbedding 的接口
- [ ] 阅读 `model/DualMamba.py` 完整代码，确认模型结构和复用方式
- [ ] 阅读 `CN/layers/Mamba_EncDec_ACN.py` 完整代码，提取 ACN 核心实现
- [ ] 阅读 `CN/layers/Mamba_EncDec_CN.py` 完整代码，提取 CN 核心实现
- [ ] 创建 `layers/adansmamba_modules.py`，实现 FrequencyStabilityNorm 模块
- [ ] 在 `layers/adansmamba_modules.py` 中实现 ChannelAdaptiveAffine 模块

## 模型文件开发

- [ ] 创建 `model/AdaNSMamba.py`，实现完整的 Model 类
  - [ ] 实现 `__init__` 方法（参数解析、模块初始化）
  - [ ] 实现 `forecast` 方法（前向推理流程）
  - [ ] 实现 `forward` 方法（统一接口）

## 模型注册

- [ ] 修改 `experiments/exp_basic.py`，在 model_dict 中注册 AdaNSMamba

## 实验脚本

- [ ] 创建 `scripts/AdaNSMamba/` 目录
- [ ] 创建 `scripts/AdaNSMamba/ETTh1.sh`
- [ ] 创建 `scripts/AdaNSMamba/ETTh2.sh`
- [ ] 创建 `scripts/AdaNSMamba/ETTm1.sh`
- [ ] 创建 `scripts/AdaNSMamba/ETTm2.sh`
- [ ] 创建 `scripts/AdaNSMamba/weather.sh`
- [ ] 创建 `scripts/AdaNSMamba/ECL.sh`
- [ ] 创建其他数据集脚本（如 traffic.sh，视 DualMamba 脚本而定）

## 设计文档

- [ ] 创建 `AdaNSMamba_Design_Document.md`

## 验证测试

- [ ] 运行模型实例化测试，确认输入输出 shape 正确
- [ ] 运行 FrequencyStabilityNorm 单元测试
- [ ] 运行完整训练流程测试（ETTh1, 1 epoch, 小 batch）
- [ ] 检查 linter 错误并修复

updateAtTime: 2026/3/20 12:04:30

planId: a5d8e79b-1c0a-4b07-b2ff-4a3d996aafe7