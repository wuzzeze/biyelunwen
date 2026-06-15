# TSSM 论文写作上下文记忆文档
# 用途：当 Copilot 对话历史丢失时，将本文档作为 additional_data 提供给新对话，即可快速恢复全部写作上下文。
# 最后更新：2026-03-19（全面更新：补充大论文第三章完成状态 + 小论文 + 项目结构变化）

---

## 一、项目基本信息

- **作者**：吴子澳（东南大学硕士研究生）
- **论文主题**：基于状态空间模型的多变量时间序列预测方法研究
- **模型名称**：TSSM（Temporal-Spectral State Space Model，时频状态空间模型）
- **代码名称**：当前代码仍叫 DualMamba（因与他人模型撞名，论文中已改称 TSSM）
- **代码位置**：
  - 主模型：`model/DualMamba.py`
  - 核心模块：`layers/dual_mamba_modules.py`
  - Mamba Block：`layers/mixer_seq_simple.py`
  - 设计文档：`DualMamba_Design_Document.md`
- **开发环境**：macOS Apple Silicon (M2)，使用 `mamba-ssm-macos` 替代官方 mamba-ssm

### 项目目录结构（重要）

```
SAMBA/
├── SEUThesisLatexTemplate-master/   # ★ 毕业大论文（主要写作项目）
│   ├── main.tex                     # 主文件，引用 chapters/ 下各章
│   ├── chapters/
│   │   ├── abstract.tex             # 摘要（尚未替换为正式内容）
│   │   ├── chapter1.tex             # 第一章：模板使用说明（待替换为绪论）
│   │   ├── chapter2.tex             # 第二章：模板初始化说明（待替换为相关工作）
│   │   ├── chapter3.tex             # ★ 第三章：TSSM 方法（已完成，501行）
│   │   ├── chapter4.tex             # 第四章：模板浮动体说明（待替换为方法二）
│   │   ├── chapter5.tex             # 第五章：参考文献说明（待替换为总结与展望）
│   │   └── chapter6.tex             # 第六章：版权信息（待删除或替换）
│   ├── reference.bib                # 参考文献库（已含 TSSM 相关引用）
│   ├── figures/content/             # 图片目录（已有 TSSM 架构图和可视化图）
│   ├── papers/                      # 参考论文 PDF（25篇顶会论文）
│   ├── thesis/                      # 参考毕业论文 PDF（10篇东南大学硕士论文）
│   └── template/                    # LaTeX 模板文件
├── xiaoqing_paper/                  # 小论文（已完成，无需再写）
│   ├── main.tex                     # 校庆论文主文件
│   ├── content/sections.tex         # 正文内容（基于大论文第三章压缩）
│   └── reference.bib                # 参考文献
├── model/                           # 模型代码
├── layers/                          # 模型层代码
├── data_provider/                   # 数据加载
├── experiments/                     # 实验框架
├── scripts/                         # 训练脚本
├── generate_*.py                    # 辅助可视化脚本（新增）
├── view_results.py                  # 实验结果查看脚本（新增）
└── .copilot_context/                # 本记忆文档
```

---

## 二、TSSM 模型架构概要

### 整体架构：双分支并行 + 门控融合

```
输入 x [B, L, N] → RevIN 归一化
    ├── TDE 分支（时间分解编码器）→ enc_out_time [B, N, num_patches, d_model]
    └── SSE 分支（频谱相似度编码器）→ enc_out_var [B, N, num_patches, d_model]
        └── 门控融合 → FlattenHead → RevIN 反归一化 → 输出 [B, pred_len, N]
```

### TDE（Temporal Decomposition Encoder）
1. **SeriesDecomposition**：滑动平均分解为趋势 + 季节性（kernel_size=25）
2. **PatchEmbedding**：趋势和季节性分别做 Patch 嵌入
3. **门控融合**：`gate = Sigmoid(Linear(cat(seasonal_emb, trend_emb)))`，融合趋势和季节性
4. **Mamba Layers**：沿时间维度（num_patches）建模长程依赖
5. 数据流：`[B,L,N] → 分解 → [B,N,L] → Patch → [B,N,num_patches,d_model] → [B*N, num_patches, d_model] → Mamba → [B,N,num_patches,d_model]`

### SSE（Spectral Similarity Encoder）
1. **SpectralSimilarity**：FFT → L2归一化 → 成对马氏距离 → 带温度的Softmax相似度矩阵 [B,N,N]
   - 可学习矩阵 A ∈ R^{freq_dim × freq_dim}
2. **SoftAggregation**：Gumbel-Softmax 采样 + 残差聚合 `x_out = x + α * x_agg`（α ∈ [0, 0.5]）
3. **PatchEmbedding**：聚合后做 Patch 嵌入
4. **Mamba Layers**：沿变量维度（N）建模跨变量依赖
5. 数据流：`[B,L,N] → [B,N,L] → 频谱相似度+软聚合 → Patch → [B,N,num_patches,d_model] → [B*num_patches, N, d_model] → Mamba → [B,N,num_patches,d_model]`

### 特征融合
- 门控机制：`gate = Sigmoid(Linear(cat(time, var)))`, `out = gate * time + (1-gate) * var`
- 融合投影：`Linear + GELU + Dropout`

### 预测头
- FlattenHead：展平 + 多层 MLP → [B, N, pred_len]

---

## 三、核心来源论文

### 1. SDE 论文（KDD 2025）
- **全称**：SDE: Simplified and Disentangled Dependency Encoding Framework for State Space Models in Time Series Forecasting
- **核心贡献**：依赖关系的解耦编码（Disentangled Dependency Encoding），而非序列分解
- **SDE 没有使用序列分解**，其核心是将时间序列中的三种依赖关系进行解耦：
  1. **顺序依赖（Order Dependency）**：时间点之间的顺序关系，SSM 天然擅长捕获
  2. **语义依赖（Semantic Dependency）**：通过 Patching 增强的语义模式
  3. **跨变量依赖（Cross-variate Dependency）**：变量之间的关系
- **两个核心组件**：
  1. **简化机制（Simplification Mechanism）**：移除 Mamba 中不必要的非线性激活函数（S-Mamba），缓解时间序列低信息密度下的过拟合
  2. **解耦依赖编码策略（Disentangled Encoding）**：将输入张量沿时间维度拆解为 E_time ∈ R^{J×D}，沿变量维度拆解为 E_var ∈ R^{N×D}，分别送入独立的 Mamba 分支**并行建模**，避免串行编码导致的信息纠缠
- **TSSM 借鉴**：双分支并行架构的理论基础——将时间维度依赖和变量维度依赖在独立通路中分别建模

### 2. DUET 论文（KDD 2025）
- **全称**：DUET: Dual Clustering Enhanced Multivariate Time Series Forecasting
- **核心贡献**：双聚类增强的多变量时间序列预测
- **CCM**：通道聚类模块（频谱相似度 + 通道软聚类 + Transformer 融合）
- **频谱相似度**：FFT + 可学习马氏距离矩阵
- **Gumbel-Softmax 软聚合**：可微分稀疏采样
- **TSSM 借鉴**：SSE 分支的 SpectralSimilarity + SoftAggregation

### TSSM 的核心创新点
1. **TDE 分支**：序列分解 + 门控融合 + Mamba 时间建模（借鉴 Autoformer 分解思想）
2. **SSE 分支**：频谱相似度 + Gumbel-Softmax 稀疏聚合 + Mamba 跨变量建模（借鉴 DUET CCM）
3. **整体架构**：双分支完全并行解耦 + 门控融合（借鉴 SDE 解耦思想）

---

## 四、papers 目录下的参考论文

共 25 篇顶会论文 PDF，存放于 `SEUThesisLatexTemplate-master/papers/`（与根目录 `papers/` 内容相同）。

| 论文 | 核心方法 | 关键创新 |
|------|----------|----------|
| SDE | 解耦依赖编码 | 双分支并行 Mamba |
| DUET | 双聚类增强 | 频谱相似度 + Gumbel-Softmax |
| iTransformer | 反转 token 维度 | 变量作为 token |
| TIMEMIXER++ | 时间序列模式机 | 多分辨率时间成像 |
| FreDN | 频率分解网络 | 频域分离趋势和周期 |
| DecompNet | 隐式分解 | 不增加推理成本 |
| EMAformer | 辅助嵌入增强 | 全局稳定性 + 相位敏感性 |
| TokenMerge | 局部 token 合并 | 线性复杂度因果合并 |
| WaveToken-Base | 小波标记化 | 时间局部化频率学习 |
| ChannelNormalization | 通道归一化 | 增强通道可识别性 |
| TimeBase | 核心基时间分量 | 超轻量级段级预测 |
| OLinear | 在线线性模型 | 轻量级在线适应 |
| MambaSL | Mamba 序列学习 | SSM 在时间序列应用 |
| OCE-TS | 在线持续评估 | 时间序列评估框架 |
| CaTSG | 因果时间序列生成 | 因果推断 |
| CFPT | 跨频率预测 | 频率交叉建模 |
| CoRA | 协作检索增强 | 检索增强预测 |
| LightGTS | 轻量级图时间序列 | 图结构建模 |
| MMPD | 多模态预测 | 多模态融合 |
| MoFo | 动量预测 | 动量机制 |
| TimePro | 时间序列提示 | 提示学习 |
| TQNet | 时间查询网络 | 查询机制 |
| Ts-Lif | 时间序列生命周期 | 生命周期建模 |
| surveyOnDiffusion | 扩散模型综述 | 时间序列扩散应用 |
| 2406.07050v1 | DualMamba（高光谱） | 与本文模型撞名 |

---

## 五、thesis 目录下的参考毕业论文

共 10 篇东南大学硕士毕业论文 PDF，存放于 `SEUThesisLatexTemplate-master/thesis/`。用于学习写作风格和格式规范。

---

## 六、毕业论文写作风格总结

### 章节结构模式
1. 第一章 绪论（背景、现状、动机、组织结构）
2. 第二章 相关工作/理论基础
3. 第三章 方法一（研究动机 → 模型概述 → 模块详解 → 实验 → 小结）
4. 第四章 方法二（同上结构）
5. 第五章 总结与展望

### 方法章节典型结构
**关键发现：所有参考论文都将实验放在方法章内，而非单独成章。**
典型四段式结构：
- 3.1 研究动机（指出现有方法局限 → 引出本文方案）
- 3.2 方法介绍（整体架构 + 按模块分 subsection 逐一展开）
- 3.3 实验（实验设置 + 对比实验 + 消融实验 + 可视化分析）
- 3.4 本章小结

### 行文风格要点
- 使用"本文"代替第一人称
- 问题引出："现有的...方法存在以下问题:"
- 方案引出："针对上述问题,本文..."
- 过渡句："基于上述研究,本章..."、"具体来说,"、"进一步地,"
- 公式：关键步骤配数学公式，equation 环境编号
- 图表：整体架构图必不可少，三线表展示对比结果，最优加粗
- 引用：\cite{key} 上标引用，\citen{key} 行内引用

---

## 七、已完成的写作内容

### 大论文第三章（★ 已完成，文件：`SEUThesisLatexTemplate-master/chapters/chapter3.tex`，501行）

#### 第三章结构：
```
\chapter{基于时频状态空间模型的多变量时间序列预测方法}
├── 3.1 研究动机 (\section{研究动机}, label: sec:tssm_motivation)
│   - 三个问题：依赖解耦、趋势-季节性耦合、跨变量噪声
│   - 提出 TSSM 模型，两个核心贡献
├── 3.2 TSSM 模型 (\section{TSSM 模型}, label: sec:tssm_model)
│   ├── 3.2.1 模型整体框架 (\subsection{模型整体框架}, label: sec:tssm_overview)
│   │   - 架构图 (fig:tssm_framework)
│   │   - 五步数据流：RevIN → 双分支 → 门控融合 → 投影 → 预测
│   │   - 解耦思想说明
│   ├── 3.2.2 时间分解编码器 (\subsection{时间分解编码器}, label: sec:tssm_tde)
│   │   - TDE 架构图 (fig:tde_architecture)
│   │   - 序列分解（滑动平均，k=25）
│   │   - 分片嵌入（Patch Embedding）
│   │   - 门控融合（趋势+季节性）
│   │   - 位置编码 + Mamba 层（SSM 递推公式）
│   ├── 3.2.3 频谱相似度编码器 (\subsection{频谱相似度编码器}, label: sec:tssm_sse)
│   │   - SSE 架构图 (fig:sse_architecture)
│   │   - FFT + L2 归一化
│   │   - 可学习马氏距离
│   │   - 带温度的 Softmax 相似度
│   │   - Gumbel-Softmax 稀疏软聚合
│   │   - 残差连接（α ∈ [0, 0.5]）
│   │   - 分片嵌入 + 跨变量 Mamba
├── 3.3 实验与分析 (\section{实验与分析}, label: sec:tssm_experiment)
│   ├── 3.3.1 数据集和评价指标 (label: sec:tssm_exp_setup)
│   │   - 7 个数据集表格 (tab:tssm_datasets)
│   │   - MSE + MAE 指标
│   │   - 实现细节（超参数、优化器等）
│   │   - 10 个基线方法
│   ├── 3.3.2 对比实验 (label: sec:tssm_comparison)
│   │   - 完整对比结果表 (tab:tssm_main_results)，横向大表
│   │   - 三个关键发现分析
│   │   - 可视化对比图（Weather/ETTh2/Traffic × 6 模型）
│   ├── 3.3.3 消融实验 (label: sec:tssm_ablation)
│   │   - 5 个消融变体定义表 (tab:tssm_ablation_variants)
│   │   - 消融结果表 (tab:tssm_ablation_results)
│   │   - 四个维度分析（双分支、门控、分解、频谱）
│   │   - 频谱热力图（已注释，待图片准备）
├── 3.4 本章小结 (\section{本章小结}, label: sec:tssm_summary)
│   - 已完成：总结双分支架构、TDE、SSE、门控融合、实验结论
```

#### 已有图片资源（`figures/content/`）：
- `tssm_framework.pdf` — TSSM 整体架构图
- `tde_architecture.pdf` — TDE 结构图
- `sse_architecture.pdf` — SSE 结构图
- `tssm_architecture.png` — 架构图（PNG 版本）
- 预测可视化：`{Weather,ETTh2,Traffic}_96_{TSSM,iTransformer,PatchTST,TimeMixer,FITS,DLinear}.pdf`

#### 已有参考文献（`reference.bib`）：
sde2025, kim2022reversible, wu2021autoformer, nie2023patchtst, gu2023mamba, cheng2025duet, jang2017categorical, kingma2015adam, liu2024itransformer, zhang2023crossformer, liu2022nonstationary, zeng2023dlinear, wu2023timesnet, wang2024timemixer, xu2024fits, liu2024sde, chen2024duet, qiu2024tfb

#### 第三章待完成项：
1. **3.4 本章小结**：section 已创建但内容为空，需要补充
2. **频谱热力图**：代码中已注释，待图片准备好后取消注释
3. **chapter1-2**：目前仍是模板使用说明，需替换为正式的绪论和相关工作
4. **abstract.tex**：需替换为正式摘要

### 小论文（已完成，无需再写）
- **文件**：`xiaoqing_paper/`
- **标题**：基于时频状态空间模型的多变量时间序列预测方法
- **性质**：2026 东南大学校庆研究生学术报告会论文
- **内容**：完全基于大论文第三章压缩而成，包含完整的方法介绍、对比实验、消融实验和可视化
- **状态**：已完成，可作为背景参考

---

## 八、LaTeX 写作规范速查

- 模板：seumasterthesis（大论文）/ ctexart（小论文）
- 章节：\chapter → \section → \subsection → \subsubsection
- label 前缀：chp: / sec: / fig: / tab: / eq: / alg:
- 引用：第~\ref{chp:xxx}~章、如图~\ref{fig:xxx}~所示、如式~\ref{eq:xxx}~所示
- 文献：\cite{key}（上标）、\citen{key}（行内）
- 术语：首次出现给中文翻译+英文全称+\nomenclature
- 向量：\bm{}，矩阵：\mathbf{}
- 图片路径：figures/content/
- 表格：三线表（\toprule、\midrule、\bottomrule）
- 直接输出纯 LaTeX，不用 markdown 代码块包裹
- 大论文编译：xelatex → bibtex → makeindex → xelatex × 2

---

## 九、辅助脚本说明

| 脚本 | 用途 |
|------|------|
| `generate_prediction_figure.py` | 生成预测结果可视化图 |
| `generate_prediction_vis.py` | 预测可视化（另一版本） |
| `generate_heatmap_figure.py` | 生成热力图 |
| `generate_spectral_heatmap.py` | 生成频谱相似度热力图 |
| `generate_freq_figure.py` | 生成频率分析图 |
| `generate_ts_figure.py` | 生成时间序列图 |
| `generate_simulated_vis.py` | 生成模拟数据可视化 |
| `view_results.py` | 查看实验结果 |
| `extract_duet_pdf.py` | 提取 DUET 论文内容 |
| `extract_papers.py` | 提取论文内容 |

---

## 十、使用说明

当对话历史丢失时，请在新对话中发送以下内容：

```
请阅读 .copilot_context/TSSM_THESIS_CONTEXT.md 文件恢复上下文，
然后继续帮我写论文。
```

### 当前写作进度：
- ✅ 第三章全部完成（3.1研究动机 + 3.2模型 + 3.3实验 + 3.4本章小结）
- ⬜ 第一章 绪论（待写）
- ⬜ 第二章 相关工作/理论基础（待写）
- ⬜ 第四章 方法二（待定）
- ⬜ 第五章 总结与展望（待写）
- ⬜ 摘要（待写）
