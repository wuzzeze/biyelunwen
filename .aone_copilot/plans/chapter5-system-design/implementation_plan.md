### chapter5-system-design ###
为论文新增第五章"多变量时间序列分析系统的设计与实现"，包含系统架构图、功能模块图等 SVG 图表的生成，界面截图使用占位符。同时将原第五章"总结与展望"顺延为第六章，并回改第一章的论文结构安排。


# 论文第五章"多变量时间序列分析系统的设计与实现"

## 背景与目标

论文当前结构为五章（绪论 → 相关工作 → TSSM → FSSM-AD → 总结与展望），但 `chapter5.tex` 和 `chapter6.tex` 均为 LaTeX 模板占位内容。需要：
1. 将 `chapter5.tex` 替换为"多变量时间序列分析系统的设计与实现"
2. 将 `chapter6.tex` 替换为"总结与展望"
3. 修改第一章的"论文结构安排"和"本文研究内容"，从"五章"改为"六章"

### 参考论文结构

参考熊伟《面向视频的人体动作质量评估系统的设计与实现》第五章：

```
第五章 系统设计与实现
├── 5.1 系统需求分析（功能性需求 + 非功能性需求）
├── 5.2 系统总体设计（功能模块设计图 + 整体架构设计图）
├── 5.3 系统详细设计与实现（数据库设计 + 各模块详细设计）
├── 5.4 系统测试（测试环境 + 功能性测试截图 + 非功能性测试）
└── 5.5 本章小结
```

### 图表生成方案

| 图表 | 生成方式 | 说明 |
|------|---------|------|
| 系统功能模块图 | **手写 SVG → PDF** | 树状结构展示 8 大功能模块 |
| 系统整体架构图 | **手写 SVG → PDF** | 四层架构（表示层/API层/业务层/数据层+引擎层） |
| 数据库 ER 关系图 | **手写 SVG → PDF** | 6 张表的关系 |
| 系统界面截图 | **占位符** | 用户手动截图替换 |

SVG 图将直接用 Python 代码生成，然后通过 `cairosvg` 或 `rsvg-convert` 转为 PDF，放入 `figures/content/` 目录供 LaTeX 引用。

---

## User Review Required

> [!IMPORTANT]
> 新增第五章后，论文将从"五章"变为"六章"，需要同步修改第一章的论文结构安排和研究内容部分。

> [!WARNING]
> 系统界面截图需要用户手动截取并放入 `figures/content/` 目录，替换 LaTeX 中的 `\fbox` 占位图。

> [!NOTE]
> SVG 图表将生成在 `SEUThesisLatexTemplate-master/figures/content/` 目录下，文件名为 `system_modules.pdf`、`system_architecture.pdf`、`system_er.pdf`。

---

## Proposed Changes

### 图表生成

#### [NEW] system_modules.svg → system_modules.pdf
系统功能模块图，展示 SAMBA 系统的 8 大功能模块：
- 数据管理模块（数据集上传、查看、删除、内置数据集）
- 模型管理模块（架构注册、权重管理、checkpoint 扫描）
- 模型训练模块（超参数配置、训练监控、Loss/LR/梯度曲线）
- 时间序列预测模块（模型选择、预测执行、结果存储）
- 异常检测模块（模型选择、检测执行、异常标注）
- 结果可视化模块（预测曲线、异常区间、多变量展示）
- 实验对比模块（同数据集校验、指标对比、排名分析）
- 系统仪表盘（全局统计、任务概览）

#### [NEW] system_architecture.svg → system_architecture.pdf
系统整体架构图，四层架构：
- 表示层：Vue 3 + Element Plus + ECharts（8 个页面视图）
- API 层：FastAPI RESTful API（8 个路由模块，30 个端点）
- 业务服务层：6 个 Service 模块（数据/模型/训练/预测/异常/Mock）
- 数据持久层 + 模型引擎层：SQLAlchemy + SQLite / PyTorch + mamba-ssm + 工厂模式

#### [NEW] system_er.svg → system_er.pdf
数据库 ER 关系图，展示 6 张表的关系：
- datasets ←(1:N)→ train_tasks / predict_tasks / anomaly_tasks
- model_architectures ←(1:N)→ model_info
- model_info ←(1:N)→ train_tasks / predict_tasks / anomaly_tasks

---

### 第一章修改

#### [MODIFY] [chapter1.tex](file:///Users/wuziao/PycharmProjects/SAMBA/SEUThesisLatexTemplate-master/chapters/chapter1.tex)

1. 修改 `\section{本文研究内容}` 部分：在两项研究贡献之后，新增第三项贡献——系统设计与实现
2. 修改 `\section{论文结构安排}` 部分：
   - "本文共分为五章" → "本文共分为六章"
   - 新增第五章描述
   - 原第五章"总结与展望"改为第六章

---

### 第五章编写

#### [MODIFY] [chapter5.tex](file:///Users/wuziao/PycharmProjects/SAMBA/SEUThesisLatexTemplate-master/chapters/chapter5.tex)

完全替换模板占位内容。章节结构：

```latex
\chapter{多变量时间序列分析系统的设计与实现}
\label{chp:system}

\section{系统需求分析}
  \subsection{系统功能性需求}
  \subsection{系统非功能性需求}

\section{系统总体设计}
  \subsection{系统功能模块设计}  % 引用功能模块图
  \subsection{系统整体架构设计}  % 引用架构图 + 技术选型表

\section{系统详细设计与实现}
  \subsection{数据库设计}  % ER图 + 6张表的字段定义表格
  \subsection{数据管理模块的详细设计与实现}  % API表 + 核心函数
  \subsection{模型管理模块的详细设计与实现}  % 工厂模式 + 架构注册
  \subsection{训练与推理模块的详细设计与实现}  % 训练/预测/异常检测流程
  \subsection{实验对比模块的详细设计与实现}  % 合理性校验 + 对比分析

\section{系统测试与展示}
  \subsection{系统运行环境}  % 硬件/软件环境表
  \subsection{系统功能展示}  % 界面截图（占位图）
  \subsection{系统性能分析}

\section{本章小结}
```

---

### 第六章编写

#### [MODIFY] [chapter6.tex](file:///Users/wuziao/PycharmProjects/SAMBA/SEUThesisLatexTemplate-master/chapters/chapter6.tex)

完全替换模板占位内容。章节结构：

```latex
\chapter{总结与展望}
\label{chp:conclusion}

\section{本文总结}
  % 回顾四个核心问题 + TSSM/FSSM-AD/系统三项工作总结

\section{未来展望}
  % 更高效SSM架构、多任务统一框架、在线学习、可解释性、应用落地
```

---

## Verification Plan

### Automated Tests
- 检查生成的 SVG 文件语法正确性
- 检查 SVG → PDF 转换成功
- 检查 LaTeX 文件中的 `\label` 和 `\ref` 交叉引用一致性

### Manual Verification
- 用户执行 `xelatex main.tex` 编译验证
- 用户检查图表显示效果
- 用户补充系统界面截图替换占位图
- 用户审阅第五章内容是否与系统实际功能匹配


updateAtTime: 2026/4/16 10:48:32

planId: 46b26567-666a-4f13-82d3-a72d2873734b