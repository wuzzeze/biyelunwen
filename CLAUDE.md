# CLAUDE.md

本文件为 Claude Code (claude.ai/code) 在本仓库中工作时提供指导。

## 项目概述

SAMBA 是一个多变量时间序列分析研究项目（东南大学硕士论文）。包含两个核心模型：

- **DualMamba (TSSM)** — 第三章：基于双分支 Mamba 架构的长期时间序列预测
- **FSSM-AD** — 第四章：基于频域感知状态空间模型的异常检测

开发环境：macOS Apple Silicon (M2)，Python 3.10，PyTorch，mamba-ssm-macos 兼容层。

**当前核心任务：制作答辩 PPT。** 论文全文已完成（103 页，33 图 21 表），需基于 `SEUThesisLatexTemplate-master/` 下的论文内容准备答辩材料。

## 论文 LaTeX 项目（SEUThesisLatexTemplate-master/）

论文项目与实验代码项目独立，位于仓库子目录 `SEUThesisLatexTemplate-master/`。

### 目录结构

```
SEUThesisLatexTemplate-master/
├── main.tex                    # 主文件，组织全文结构和元数据（标题、作者、答辩信息等）
├── reference.bib               # 参考文献库（115 条）
│
├── chapters/                   # 各章 .tex 文件
│   ├── abstract.tex            # 中英文摘要（29 行）
│   ├── chapter1.tex            # 第一章 绪论（114 行）
│   ├── chapter2.tex            # 第二章 相关工作与理论基础（316 行）
│   ├── chapter3.tex            # 第三章 TSSM 预测方法（576 行，10 图 7 表）
│   ├── chapter4.tex            # 第四章 FSSM-AD 异常检测方法（505 行，6 图 7 表）
│   ├── chapter5.tex            # 第五章 系统设计与实现（410 行，14 图 7 表）
│   ├── chapter6.tex            # 第六章 总结与展望（23 行）
│   ├── acknowledgement.tex     # 致谢（盲审版已注释）
│   ├── resume.tex              # 作者简介
│   └── appendix.tex            # 附录（已注释）
│
├── figures/
│   ├── content/                # 论文正文图片（PDF/PNG/SVG/JPG）
│   │   ├── figure_style.py     # 图片字体风格统一脚本（apply_thesis_font）
│   │   ├── gen_*.py            # 各类图片生成脚本
│   │   ├── 2_*.pdf/png         # 第二章：时间序列分解可视化等
│   │   ├── ETTh2_96_*.pdf      # 第三章：各模型预测可视化对比
│   │   ├── freq_*.pdf          # 第三章/四章：频域相关可视化
│   │   ├── fssm_ad_*.pdf       # 第四章：FSSM-AD 架构图、雷达图、超参数
│   │   ├── anomaly_detection_vis.pdf  # 第四章：异常检测可视化
│   │   ├── dual_score_vis.pdf  # 第四章：双域评分曲线
│   │   └── 5_*.jpg             # 第五章：系统截图
│   └── defined/                # 模板预定义图片（校徽等）
│
├── template/                   # 东南大学硕士论文 LaTeX 模板
│   ├── seumasterthesis.cls     # 文档类定义
│   ├── seumasterthesis.cfg     # 模板配置
│   └── seumasterthesis.bst     # 参考文献样式
│
├── font/                       # 字体文件（宋体、黑体、仿宋、微软雅黑、UbuntuMono）
├── papers/                     # 参考论文 PDF
├── thesis/                     # 参考毕业论文 PDF
│
├── main.pdf                    # 编译输出（103 页）
├── yijian.md                   # 盲审评阅意见整理
└── 盲审评阅意见*.pdf            # 盲审评阅意见原件
```

### 论文章节内容速查

| 章节 | 文件 | 核心内容 | 图/表 |
|------|------|----------|-------|
| 摘要 | `abstract.tex` | 中文 821 字 / 英文 418 词 | — |
| 第一章 绪论 | `chapter1.tex` | 研究背景与意义、国内外研究现状、研究内容与贡献、论文组织结构 | 1/0 |
| 第二章 相关工作 | `chapter2.tex` | SSM 理论（S4→Mamba）、时间序列分解、频域分析、KAN、Gumbel-Softmax、RevIN、评价指标 | 2/0 |
| 第三章 TSSM | `chapter3.tex` | 研究动机 → 模型设计（TDE+SSE 双分支）→ 实验（7 数据集主实验 + 消融 + 超参数 + 效率 + 回看窗口） | 10/7 |
| 第四章 FSSM-AD | `chapter4.tex` | 研究动机 → 模型设计（频域分片 + Fourier-KAN + CFM + 门控锐化 + 双域评分）→ 实验（5 数据集 + 消融 + 超参数 + 效率 + 可视化） | 6/7 |
| 第五章 系统 | `chapter5.tex` | 需求分析 → 总体设计（功能模块 + 架构）→ 详细设计（数据库 + 各模块）→ 测试与展示 | 14/7 |
| 第六章 总结 | `chapter6.tex` | 工作总结（3 条贡献）、未来展望 | 0/0 |

### 第三章 TSSM 节结构

- 3.1 研究动机
- 3.2 时频状态空间模型
  - 3.2.1 模型整体框架
  - 3.2.2 时间分解编码器（TDE）
  - 3.2.3 频谱相似度编码器（SSE）
- 3.3 实验与分析
  - 3.3.1 数据集和评价指标
  - 3.3.2 实现细节
  - 3.3.3 基线方法
  - 3.3.4 主实验结果与分析
  - 3.3.5 消融实验
  - 3.3.6 超参数敏感性分析
  - 3.3.7 效率分析
  - 3.3.8 不同回看窗口长度分析
- 3.4 本章小结

### 第四章 FSSM-AD 节结构

- 4.1 研究动机
- 4.2 FSSM-AD 模型
  - 4.2.1 模型整体框架
  - 4.2.2 频域分片与 Fourier-KAN 投影
  - 4.2.3 能量感知通道融合模块（CFM）
  - 4.2.4 门控锐化温度机制（GST）
  - 4.2.5 双域异常评分
- 4.3 实验与分析
  - 4.3.1 数据集和评价指标
  - 4.3.2 主实验结果
  - 4.3.3 消融实验
  - 4.3.4 超参数敏感性分析
  - 4.3.5 计算效率对比
  - 4.3.6 异常检测可视化分析
- 4.4 本章小结

### 论文标题

**中文**：面向多变量时间序列的预测与预测驱动异常检测方法研究

**英文**：Research on Forecasting and Prediction-Driven Anomaly Detection Methods for Multivariate Time Series

### 编译命令

```bash
cd SEUThesisLatexTemplate-master
latexmk -xelatex -interaction=nonstopmode -file-line-error main.tex
```

完整手动编译：`xelatex` → `bibtex` → `makeindex` → `xelatex` × 2

### LaTeX 写作规范

- **模板**：seumasterthesis（东南大学硕士论文模板，`template/` 目录）
- **label 前缀**：`chp:` / `sec:` / `fig:` / `tab:` / `eq:` / `alg:`
- **交叉引用**：`第~\ref{chp:xxx}~章`、`如图~\ref{fig:xxx}~所示`
- **文献引用**：`\cite{key}`（上标）、`\citen{key}`（行内）
- **数学符号**：向量 `\bm{}`，矩阵 `\mathbf{}`
- **图片路径**：`figures/content/`
- **表格**：三线表（`\toprule`、`\midrule`、`\bottomrule`）

## 实验代码架构

### 统一入口

`run.py` 是唯一入口，根据 `--task_name` 分发到不同的实验类：
- `long_term_forecast` → `Exp_Long_Term_Forecast`（默认）
- `anomaly_detection` → `Exp_Anomaly_Detection`

macOS 兼容层 (`compat/setup_mamba_compat()`) 必须在**所有其他 import 之前**调用——它通过修改 `sys.path`，在 Apple Silicon 上加载 `mamba-ssm-macos` 替代原生 `mamba-ssm`。

### 模型注册机制

模型通过 `experiments/exp_basic.py` 中的 `model_dict` 注册。每个 `model/` 下的模型模块导出一个 `Model` 类，`Exp_Basic._build_model()` 通过 `self.model_dict[args.model].Model(args)` 实例化模型。新增模型步骤：在 `model/` 下创建 `NewModel.py` 并定义 `Model` 类，在 `experiments/exp_basic.py` 中导入并添加到 `model_dict`。

### DualMamba (TSSM) 架构

双分支并行编码器，用于多变量预测：

1. **TDE（时间分解编码器）**：`SeriesDecomposition` → 趋势/季节性分别 `PatchEmbedding` → 门控融合 → Mamba 层（沿**时间**维度建模）。层数由 `--e_layers` 控制。
2. **SSE（频谱相似度编码器）**：`FFT` → 马氏距离 → Softmax 相似度 → `GumbelSoftmax` 软聚合 → `PatchEmbedding` → Mamba 层（沿**变量**维度建模）。层数由 `--d_layers` 控制。
3. TDE + SSE 输出**门控融合** → `FlattenHead` MLP → 预测输出。

核心文件：`model/DualMamba.py`、`layers/dual_mamba_modules.py`。

张量形状流：`[B, L, N]` → RevIN → 双分支 → `[B, N, num_patches, d_model]` → 门控融合 → `FlattenHead` → `[B, pred_len, N]`。

### FSSM-AD 架构

频域异常检测模型：

FFT + 频域分片 → Fourier-KAN 投影 → 能量感知通道融合 (CFM) → Mamba Block → 门控锐化温度机制 → 预测头 (iFFT + Linear) → 双域异常评分（时域预测误差 + 频域能量偏差）。

核心文件：`model/FSSM_AD.py`、`layers/fssm_ad_modules.py`。

### Mamba Block

`layers/mixer_seq_simple.py` 提供 `create_block()` 工厂函数，两个模型共用。`layers/samba_simple.py` 包含 `causal_conv1d` 的纯 PyTorch 回退实现，用于 macOS 兼容。

### 数据

数据集目录为 `./dataset/`（注意不是 `./data/`）。支持的数据集：
- 预测任务：ETTh1/h2/m1/m2、Weather、Electricity、Traffic、Solar、PEMS
- 异常检测：PSM、MSL、SMAP、SMD、SWaT

数据加载链路：`data_provider/data_factory.py` → `data_provider/data_loader.py`。

### 输出路径

- 模型检查点：`./checkpoints/<setting>/checkpoint.pth`
- 测试可视化：`./test_results/<setting>/`（PDF 文件）
- 评估指标：`./results/<setting>/metrics.npy`
- 训练日志：`./logs/<model>/<data>_<seq>_<pred>_training.log`
- 汇总结果：`result_long_term_forecast.txt`（追加写入）

## 常用命令

### 环境搭建
```bash
uv venv --python 3.10
source .venv/bin/activate
uv pip install -e .
cd mamba-ssm-macos && uv pip install -r requirements.txt && cd ..
```

### 运行训练
```bash
export PYTORCH_ENABLE_MPS_FALLBACK=1

# 长期预测（DualMamba）
bash ./scripts/DualMamba/weather.sh

# 异常检测（FSSM-AD）
bash ./scripts/FSSM_AD/PSM.sh
```

### 代码格式化
```bash
black --line-length 100 --target-version py310 <file>
isort --profile black --line-length 100 <file>
```

## 开发约定

- 模型前向接口统一为 `forward(x_enc, x_mark_enc, x_dec, x_mark_dec, mask=None)`，所有模型必须遵循此签名。
- RevIN 归一化在 `DualMamba.forecast()` 中内联实现，未使用独立模块。
- `--model` 参数值必须与 `Exp_Basic.model_dict` 中的键严格匹配。
- 设备优先级：CUDA → MPS → CPU。FFT 操作在 MPS 上回退到 CPU。
