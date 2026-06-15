# AGENT.md — AI 协作接力文档
# ⚠️ 强制规则：任何 AI 在修改本项目的任何文件后，必须同步更新本文档的相关部分（尤其是「当前进度」和「最近变更日志」）。
# 用途：当切换到新的 AI 工具/IDE 时，将本文件作为首条消息发送，即可一次问答恢复全部上下文并继续工作。
# 最后更新：2026-04-25 16:30 by Aone Copilot

---

## 一、项目概览

| 项目 | 说明 |
|------|------|
| 作者 | 吴子澳（东南大学硕士研究生） |
| 论文主题 | 基于状态空间模型的多变量时间序列分析方法研究（拟改题） |
| 模型名称 | TSSM（第三章）/ FSSM-AD（第四章） |
| 代码名称 | DualMamba（TSSM）/ FSSM_AD（异常检测） |
| 开发环境 | macOS Apple Silicon (M2)，Python 3.10+，PyTorch，mamba-ssm-macos |
| 仓库根目录 | `/Users/wuziao/PycharmProjects/SAMBA`（实验代码项目） |
| 论文项目 | `SEUThesisLatexTemplate-master/`（LaTeX 论文项目，独立于实验代码） |

---

## 二、关键目录结构

```
SAMBA/                                # ★ 实验代码项目（根目录）
├── model/DualMamba.py               # TSSM 模型代码（第三章）
├── model/FSSM_AD.py                 # FSSM-AD 模型代码（第四章）
├── layers/dual_mamba_modules.py     # TSSM 核心模块
├── layers/fssm_ad_modules.py        # FSSM-AD 核心模块
├── layers/mixer_seq_simple.py       # Mamba Block
├── experiments/exp_long_term_forecasting.py  # 预测实验类
├── experiments/exp_anomaly_detection.py     # 异常检测实验类
├── data_provider/                   # 数据加载（含异常检测数据集）
├── scripts/FSSM_AD/                 # FSSM-AD 运行脚本（PSM/MSL/SMAP/SMD/SWaT）
├── run.py                           # 统一入口（支持 long_term_forecast / anomaly_detection）
├── run_anomaly.py                   # 异常检测独立入口（备用）
├── DualMamba_Design_Document.md     # TSSM 设计文档
├── FSSM_AD_Design_Document.md       # FSSM-AD 设计文档
├── generate_*.py                    # 辅助可视化脚本
├── .copilot_context/TSSM_THESIS_CONTEXT.md  # 详细上下文记忆文档
├── .aone_copilot/plans/             # 执行计划存档
│
├── SEUThesisLatexTemplate-master/   # ★ 毕业大论文 LaTeX 项目（独立于实验代码）
│   ├── main.tex                     # 主文件
│   ├── main.pdf                     # 编译输出（103页）
│   ├── chapters/                    # 各章 .tex 文件
│   │   ├── abstract.tex             # ★ 摘要（已完成，中文821字/英文418词）
│   │   ├── chapter1.tex             # ★ 第一章 绪论（已完成）
│   │   ├── chapter2.tex             # ★ 第二章 相关工作与理论基础（已完成，323行）
│   │   ├── chapter3.tex             # ★ 第三章 TSSM（已完成，596行）
│   │   ├── chapter4.tex             # ★ 第四章 FSSM-AD（已完成，516行）
│   │   ├── chapter5.tex             # ★ 第五章 系统设计与实现（已完成，14图7表）
│   │   └── chapter6.tex             # ★ 第六章 总结与展望（已完成）
│   ├── reference.bib                # 参考文献库（115条，全部117处引用均已对应）
│   ├── figures/content/             # 图片（含 TSSM/FSSM-AD 架构图、可视化图、系统截图、SVG 图等）
│   ├── papers/                      # 参考论文 PDF
│   └── thesis/                      # 参考毕业论文 PDF（paper1/2/3.txt）
│
├── system/                          # ★ 多变量时间序列分析系统（第五章）
│   ├── backend/                     # FastAPI 后端
│   │   ├── routes/                  # API 路由（dashboard/anomaly/model_arch/compare）
│   │   └── services/               # 服务层（mock_data 等）
│   └── frontend/                    # Vue3 前端
│       └── src/views/              # 页面（Dashboard/Train/Anomaly/Visualization/Compare）
│
└── AGENT.md                         # ★ 本文件
```

> **重要**：根目录 `SAMBA/` 是实验代码项目，`SEUThesisLatexTemplate-master/` 是论文 LaTeX 项目，两者独立。修改论文后需在 LaTeX 项目目录下编译：`xelatex → bibtex → xelatex × 2`。

---

## 三、TSSM 模型核心架构（速查）

```
输入 [B,L,N] → RevIN 归一化
  ├── TDE（时间分解编码器）：序列分解→趋势/季节性分别Patch嵌入→门控融合→Mamba(沿时间维度)
  └── SSE（频谱相似度编码器）：FFT→马氏距离→Softmax相似度→Gumbel-Softmax软聚合→Patch嵌入→Mamba(沿变量维度)
      └── 门控融合 → 投影 → FlattenHead → RevIN反归一化 → 输出 [B,pred_len,N]
```

---

## 四、当前进度

### 大论文章节状态

| 章节 | 文件 | 状态 | 说明 |
|------|------|------|------|
| 摘要 | `chapters/abstract.tex` | ✅ 已完成 | 中文821字、英文418词 |
| 第一章 绪论 | `chapters/chapter1.tex` | ✅ 已完成 | 重构叙事逻辑，引用51篇文献，含异常检测综述补引（luo2025hybrid+sellam2025maat） |
| 第二章 相关工作 | `chapters/chapter2.tex` | ✅ 已完成 | 相关工作与理论基础，323行，引用101篇文献 |
| 第三章 TSSM | `chapters/chapter3.tex` | ✅ 已完成 | 596行，10图7表，3.1动机+3.2模型+3.3实验(含效率分析+回看窗口分析)+3.4小结 |
| 第四章 FSSM-AD | `chapters/chapter4.tex` | ✅ 已完成 | 516行，6图7表，2.1动机(含单通路vs双分支论证)+2.2模型(5模块)+2.3实验(含计算效率+异常检测可视化)+2.4小结，**所有占位图已补齐** |
| 第五章 系统设计 | `chapters/chapter5.tex` | ✅ 已完成 | 系统设计与实现，410行，14图7表 |
| 第六章 总结与展望 | `chapters/chapter6.tex` | ✅ 已完成 | TSSM 最优数据集补充 Weather |
| 致谢 | `chapters/acknowledgement.tex` | ⬜ 待写 | |

### 图表统计（与参考论文对比）

| | 图 | 表 | 合计 |
|---|:---:|:---:|:---:|
| 参考论文中位数 | 22 | 16 | 42 |
| **本文** | **33** | **21** | **54** |

> 实际统计：chapter1=1、chapter2=2、chapter3=10、chapter4=6、chapter5=14，共 33 张图；chapter3=7、chapter4=7、chapter5=7，共 21 个表。本文图表数已超过参考论文中位数，结构饱满。第四章所有占位图均已补齐。

### 小论文
- **状态**：✅ 已完成，无需再做任何修改
- **用途**：可作为写作风格和内容参考

### 代码
- **TSSM（第三章）**：✅ 模型代码完整可用，实验已跑完
- **FSSM-AD（第四章）**：✅ 模型代码已整合到统一入口，支持通过 `run.py --task_name anomaly_detection` 运行
  - 模型：`model/FSSM_AD.py` + `layers/fssm_ad_modules.py`
  - 实验类：`experiments/exp_anomaly_detection.py`
  - 运行脚本：`scripts/FSSM_AD/{PSM,MSL,SMAP,SMD,SWaT}.sh`
  - 设计文档：`FSSM_AD_Design_Document.md`
  - 支持合成数据模式：`run_anomaly.py --use_synthetic`
- **系统（第五章）**：✅ 前后端代码已搭建
  - 后端：`system/backend/`（FastAPI，含 routes/services/mock_data）
  - 前端：`system/frontend/`（Vue3，含 Dashboard/Train/Anomaly/Visualization/Compare 页面）
- **可视化脚本**：齐全，已生成第三章和第五章所有图片
- **第四章图片**：✅ 全部图片已生成。架构图：`fssm_ad_architecture.pdf`、`freq_patching_module.pdf`；可视化图：`fssm_ad_radar.pdf`（主实验雷达图）、`freq_patching_vis.pdf`（时域 vs 频域分片对比）、`anomaly_detection_vis.pdf`（异常检测可视化）、`dual_score_vis.pdf`（双域评分曲线）、`fssm_ad_hyperparam.pdf`（超参数敏感性）

---

## 五、最近变更日志

> 每次修改项目后，在此处顶部插入一条记录，保留最近 20 条。

| 时间 | 操作者 | 变更内容 |
|------|--------|----------|
| 2026-04-25 16:30 | Aone Copilot | 图字体统一：(1)简化 figure_style.py 为 apply_thesis_font()（仅统一字体，不覆盖字号） (2)11 个脚本统一为宋体+TNR+STIX (3)删除历史遗留脚本 gen_fssm_ad_architecture.py/gen_mamba_selective.py/generate_mamba_selective_fig.py (4)全部图片重新生成+编译 103 页 |
| 2026-04-25 14:20 | Aone Copilot | 更新 AGENT.md 至最新状态：同步页数 113→103、第三/四/五章行数与图表数、第四章状态从「初稿」改为「已完成」、删除占位图遗留说明，补充 4-21~4-24 共 22 条变更记录 |
| 2026-04-24 21:53 | Aone Copilot | 参考文献全面审查：用 paper-search skill 验证 luo2025hybrid（Ke-Yuan Shen, ICLR 2025）、sellam2025maat（arXiv:2502.07858）真实性，bib 总数 115 条，bbl=117，所有引用对应正确 |
| 2026-04-24 21:21 | Aone Copilot | 盲审意见修订：(1)第一章异常检测综述补引 luo2025hybrid+sellam2025maat (2)第一章预测方法段补充 LLM 方向总结性说明 (3)第六章 TSSM 最优数据集补充 Weather (4)清理 reference.bib 模板无关 bib 条目 10 条 (5)完整编译 103 页，无 citation undefined |
| 2026-04-24 18:12 | Aone Copilot | 第三章全面审查与修复：按 thesis-review skill 八维度系统检查并修复发现的问题 |
| 2026-04-24 15:19 | Aone Copilot | 论文全文审查问题修复：(1)chapter3 题注优化 8 处（频谱/超参数/主实验/效率/可视化/雷达/消融/基线） (2)chapter4 题注优化 2 处（效率/基线） (3)bib 补充 sellam2025maat 卷期 (4)更新 liu2024kan 为 ICLR 2025、chang2024llmts 为 ACM TIST 2025 |
| 2026-04-24 14:58 | Aone Copilot | 审查修复 thesis-review-skill 自身：补充 caption 简短原则、八维度细化检测方法 |
| 2026-04-24 14:40 | Aone Copilot | 第五章审查修复：按 thesis-review 八维度检查并修复系统设计章节 |
| 2026-04-24 11:33 | Aone Copilot | 参考文献审查修复（首轮）：检查 bib 重复/缺漏、年份准确性 |
| 2026-04-23 19:28 | Aone Copilot | 第二章审查修复：按 thesis-review 八维度检查并修复相关工作章节 |
| 2026-04-23 18:16 | Aone Copilot | 第一章审查修复：按 thesis-review 八维度检查并修复绪论章节 |
| 2026-04-23 17:45 | Aone Copilot | 三四章跨章一致性修复：统一符号定义、术语表述、引用风格 |
| 2026-04-23 17:14 | Aone Copilot | 第三章全面审查修复：(1)统一SDE引用key liu2024sde→sde2025，基线表年份2024→2025 (2)删除reference.bib重复条目liu2024sde (3)消融实验数据集场景描述精确化（4个数据集→3类场景明确对应） (4)补充τ_s默认值=10 (5)更新thesis-review SKILL.md补充caption简短原则；编译通过117页 |
| 2026-04-23 15:40 | Aone Copilot | 第四章全面审查修复：(1)修复双域评分公式从凸组合改为加法形式S=S_temp+λ·S_energy (2)统一λ默认值0.5→0.2（论文/超参数表/敏感性分析共4处） (3)增加研究动机→解决方案显式对应 (4)明确CFM维度省略说明 (5)确认全部图片存在；编译通过119页 |
| 2026-04-21 17:45 | Aone Copilot | 重绘频域分片模块结构图(图4-2)：删除旧文件(5个)，用matplotlib重新生成SVG/PDF，修复排版(减小空白/增大间距)，字体改为宋体+STIX，删除图例/底部公式/溢出标注；创建update-agent-md规则 |
| 2026-04-17 17:00 | Aone Copilot | 完成异常检测领域调研报告：(1)创建anomaly_detection_survey.tex独立调研文档(316行,覆盖13个要点,5表) (2)用drawio-skill绘制FSSM-AD数据流图(fssm_ad_dataflow.drawio) (3)补充3条bib条目(sellam2025maat/luo2025hybrid/hu2025tab) (4)修正FKM-AD参考文献年份2024→2025 (5)sub agent审查通过 |
| 2026-04-17 15:30 | Aone Copilot | 第四章图表绘制：用drawio-skill绘制FSSM-AD整体架构图和频域分片模块结构图(.drawio)，替换chapter4.tex中2个fbox占位为includegraphics引用；热力图搜索确认不存在 |
| 2026-04-16 19:29 | Aone Copilot | 格式修复：(1)chapter3超参数表符号统一$d_{\text{model}}$→$D$、$d_{\text{state}}$→$D_s$ (2)chapter4超参数表$d_{\text{state}}$→$D_s$ (3)chapter3预测步数符号$S$→$F$统一与评价指标一致；完整编译通过111页 |
| 2026-04-16 17:55 | Aone Copilot | 全面审阅并修复论文：(1)清理chapter3三处残留TODO注释 (2)修正消融分析"预期"措辞为基于实际数据的陈述 (3)删除重复nomenclature{TSSM} (4)统一chapter3引用key为kim2022reversible (5)修复chapter4 GST变量名$\mathbf{x}$→$\mathbf{z}$ (6)删除reference.bib重复条目kim2022revin (7)补充3处arXiv编号 (8)删除main.tex中lipsum宏包 |
| 2026-04-16 17:22 | Aone Copilot | 更新 AGENT.md 至最新状态：补充第五章/第六章/摘要/系统代码进度，更新图表统计，补充变更日志 |
| 2026-04-16 17:10 | Aone Copilot | 用 matplotlib 生成 FSSM-AD 架构图和频域分片模块结构图参考版（fssm_ad_architecture.pdf、freq_patching_module.pdf），质量待改进 |
| 2026-04-16 16:54 | Aone Copilot | 统计图表数量：本文25图19表共44个，与参考论文中位数42个持平；第四章4个占位图待补充 |
| 2026-04-16 16:44 | Aone Copilot | 删除 chapter1.tex 中的论文组织结构图及引用；完整编译修复引用（xelatex→bibtex→xelatex×2），113页 |
| 2026-04-16 15:00 | Aone Copilot | 完成中英文摘要重写（abstract.tex）：中文821字、英文418词；对比参考论文摘要字数后确定目标 |
| 2026-04-15 | Aone Copilot | 完成第五/六章撰写 + 搭建系统前后端代码（system/backend FastAPI + system/frontend Vue3）：含 Dashboard/Train/Anomaly/Visualization/Compare 页面，14图7表 |
| 2026-04-14 | Aone Copilot | 完成第一章（94行→重构98行）+ 第二章（340+行）+ 第四章（466行）撰写：新增 ~50 条 bib 条目，第三四章基线表替换升级（含 ModernTCN/MAAT），统一入口整合 run.py 支持 anomaly_detection |
| 2026-04-13 | Aone Copilot | 第四章调研：确定推倒重来改为异常检测任务，下载并精读 5 篇核心论文（CATCH/MAAT/FKM-AD/KAN-AD/SPAGD 等），确定缝合方向 |

---

## 六、写作规范速查

- **模板**：seumasterthesis（东南大学硕士论文模板）
- **章节命令**：`\chapter` → `\section` → `\subsection`
- **label 前缀**：`chp:` / `sec:` / `fig:` / `tab:` / `eq:` / `alg:`
- **交叉引用**：`第~\ref{chp:xxx}~章`、`如图~\ref{fig:xxx}~所示`
- **文献引用**：`\cite{key}`（上标）、`\citen{key}`（行内）
- **数学符号**：向量 `\bm{}`，矩阵 `\mathbf{}`
- **图片路径**：`figures/content/`
- **表格**：三线表（`\toprule`、`\midrule`、`\bottomrule`）
- **行文风格**：使用"本文"代替第一人称；问题引出 → 方案引出 → 公式推导
- **输出格式**：直接输出纯 LaTeX，不用 markdown 代码块包裹
- **编译**：`xelatex` → `bibtex` → `makeindex` → `xelatex` × 2

---

## 七、深度上下文

如需更详细的信息（模型架构细节、公式推导、来源论文分析、参考论文列表、已有参考文献 bib key 等），请阅读：
- **`.copilot_context/TSSM_THESIS_CONTEXT.md`** — 完整的写作上下文记忆文档
- **`DualMamba_Design_Document.md`** — 模型设计文档（含代码级细节）

---

## 八、AI 协作规则

### 强制要求（所有 AI 工具必须遵守）

1. **修改后必须更新本文件**：每次对项目做出任何修改（写论文、改代码、加图片等），必须：
   - 更新「四、当前进度」中对应章节的状态
   - 在「五、最近变更日志」顶部插入一条记录
   - 如有新的待办事项，更新到进度表中

2. **最小变动原则**：修改代码或论文时，仅改动必要部分，不做"顺带优化"

3. **修改 .tex 文件后必须编译**：每次修改任何 `.tex` 文件后，必须立即执行 LaTeX 编译验证，确保不引入语法错误。编译命令：`cd /Users/wuziao/PycharmProjects/SAMBA/SEUThesisLatexTemplate-master && latexmk -xelatex -interaction=nonstopmode -file-line-error main.tex 2>&1 | tail -30`。编译失败时必须修复后再继续。

4. **写作前先读**：写任何章节前，先阅读 chapter3.tex 学习已有的写作风格和格式规范

5. **LaTeX 直出**：输出论文内容时直接输出纯 LaTeX 代码，不要用 markdown 代码块包裹

6. **保持一致性**：新章节的 label 命名、引用格式、公式编号风格必须与第三章保持一致
