### chapter2-related-work ###
为毕业论文撰写第二章"相关工作与理论基础"，涵盖状态空间模型、序列分解、频域分析、异常检测评估等核心技术的理论介绍，同时补充大量近五年文献引用使总引用数达到100+。

# 第二章"相关工作与理论基础"写作计划

## 范文调研总结

通过对 thesis 目录下全部 10 篇毕业论文的第二章进行系统学习，归纳出以下写作规范：

- **标题**：多用"相关工作与理论基础"或"理论知识与相关技术"
- **篇幅**：10-14 页（约 8000-14000 字符）
- **结构**：先理论基础（含公式推导），后相关工作/技术应用，末尾"本章小结"
- **公式**：每个核心技术 2-5 个关键公式，带编号和引用
- **引用**：分散在行文中，每段 2-5 个引用，不集中堆砌
- **过渡**：章节开头有总领段落说明本章内容安排，各节之间自然过渡

## Proposed Changes

### 章节结构设计

#### [NEW] [chapter2.tex](file:///Users/wuziao/PycharmProjects/SAMBA/SEUThesisLatexTemplate-master/chapters/chapter2.tex)

> [!IMPORTANT]
> 当前 chapter2.tex 是模板内容（label 为 `chp:initialization`），需要完全替换为新内容，label 改为 `chp:related_work` 以匹配第一章的交叉引用。

完整的第二章结构如下：

```
\chapter{相关工作与理论基础}
\label{chp:related_work}

[总领段落：说明本章内容安排，约 150 字]

2.1 状态空间模型
    [引言段：从 RNN 的局限性引出 SSM 的动机]
    
    2.1.1 经典状态空间模型
        - 连续时间状态空间方程：状态方程 + 观测方程（2 个公式）
        - 离散化方法：零阶保持 ZOH（2 个公式）
        - 与 RNN/CNN 的等价关系
        引用：Kalman1960, Gu2022S4 等
    
    2.1.2 结构化状态空间模型 S4
        - HiPPO 初始化理论（1 个公式）
        - 对角化参数化 S4D
        - 长序列建模优势：线性复杂度 O(T) + 理论无限感受野
        引用：gu2022s4, gu2022hippo, gupta2022diagonal 等
    
    2.1.3 选择性状态空间模型 Mamba
        - 输入依赖的参数化：B, C, Delta 由输入动态生成（3 个公式）
        - 硬件感知的并行扫描算法
        - 与 Transformer 的对比（线性 vs 二次复杂度）
        - Mamba-2 的改进
        引用：gu2023mamba, dao2024mamba2 等

2.2 序列分解方法
    - 经典时间序列分解：加法模型 Y=T+S+R（1 个公式）
    - STL 分解
    - 深度学习中的序列分解：滑动平均分解（Autoformer）（2 个公式）
    - 趋势成分与季节性成分的分别建模策略
    引用：cleveland1990stl, wu2021autoformer, wang2024timemixer 等

2.3 频域分析方法
    2.3.1 傅里叶变换基础
        - 离散傅里叶变换 DFT（1 个公式）
        - 快速傅里叶变换 FFT 的计算复杂度
        - 频谱表示：幅度谱与相位谱（2 个公式）
        - 频域滤波与频带划分
        引用：cooley1965fft, oppenheim1999discrete 等
    
    2.3.2 频域方法在时间序列分析中的应用
        - 频域注意力（FEDformer）
        - 频域插值预测（FITS）
        - 频域分片（Frequency Patching, CATCH）
        - 可学习频率分解（FreDN）
        引用：zhou2022fedformer, xu2024fits, wu2024catch, an2025fredn 等

2.4 其他关键技术
    2.4.1 Kolmogorov-Arnold 网络
        - KAN 的基本原理：边上的可学习激活函数（2 个公式）
        - 与 MLP 的对比
        - Fourier-KAN：用傅里叶基函数替代 B-spline
        引用：liu2024kan, xu2024fourierkan 等
    
    2.4.2 Gumbel-Softmax 采样
        - 离散采样的可微分近似（2 个公式）
        - 温度参数的作用与退火策略
        引用：jang2017categorical, maddison2017concrete 等
    
    2.4.3 可逆实例归一化
        - RevIN 的动机：缓解时间序列分布偏移
        - 归一化与反归一化过程（2 个公式）
        引用：kim2022revin 等

2.5 评价指标
    2.5.1 时间序列预测评价指标
        - 均方误差 MSE（1 个公式）
        - 平均绝对误差 MAE（1 个公式）
    
    2.5.2 时间序列异常检测评价指标
        - 精确率 Precision、召回率 Recall、F1 分数（3 个公式）
        - Point-Adjust 评估协议的原理
        引用：xu2022anomaly 等

2.6 本章小结
    [总结本章介绍的技术，过渡到第三章]
```

---

### 引用补充计划

> [!IMPORTANT]
> 当前已引用 57 篇（去重），bib 中有 74 条。目标 100+ 篇。第二章需要新增约 43-50 条引用。

**需要新增的 bib 条目（按方向分类）**：

| 方向 | 预计新增数 | 代表性论文 |
|------|-----------|-----------|
| SSM 理论（S4/HiPPO/S4D/Mamba/Mamba2） | 8 | gu2022hippo, gupta2022diagonal, dao2024mamba2, smith2023s5, hasani2023liquid 等 |
| 序列分解（STL/EMD） | 3 | cleveland1990stl, huang1998emd, woo2022etsformer 等 |
| 频域分析（FFT 理论/信号处理） | 4 | cooley1965fft, oppenheim1999discrete, bracewell1986fourier 等 |
| KAN/Fourier-KAN | 3 | liu2024kan, xu2024fourierkan, kolmogorov1957 等 |
| Gumbel-Softmax | 2 | jang2017categorical(已有), maddison2017concrete |
| RevIN/归一化 | 2 | kim2022revin(已有), ulyanov2016instance |
| 时间序列综述/基准 | 3 | qiu2024tfb(已有), wu2023timesnet(已有), das2024decoder(已有) |
| 近两年新方法 2024-2025 | 15+ | dao2024mamba2, wang2024smamba, liu2024moderntcn(已有), woo2024unified, chen2024pathformer, liu2025channel(已有), dong2024timesiam, liu2024timer, jin2024timellm, zhang2024crossgnn, wang2024card, nie2024channel, cao2024tempo, chang2024llmts 等 |
| 异常检测评估 | 3 | kim2022padjust, schmidl2022anomaly, wu2021current 等 |
| **合计** | **~43-50** | |

> [!NOTE]
> 近两年（2024-2025）论文占新增引用的 50% 以上，满足用户"近两年占比要多"的要求。

#### [MODIFY] [reference.bib](file:///Users/wuziao/PycharmProjects/SAMBA/SEUThesisLatexTemplate-master/reference.bib)

新增约 43-50 条 bib 条目。

---

### 写作风格要求

参考 10 篇范文的共性规律：

1. **章节开头**：总领段落说明本章内容安排（参考黎张子康、徐天宇的写法）
2. **公式风格**：先文字描述直觉，再给出数学公式，公式后有文字解释各符号含义（参考程昊、徐天宇的写法）
3. **段落过渡**：各节之间用自然语言过渡，不使用四级标题或 `\textbf` 段前标题
4. **引用方式**：分散在行文中，每段 2-5 个引用
5. **nomenclature**：首次出现的缩写定义 nomenclature 条目
6. **本章小结**：总结本章介绍的技术，自然过渡到第三章

---

### 交叉引用修复

> [!WARNING]
> 第一章中引用了 `\ref{chp:related_work}` 和 `\ref{chp:conclusion}`。新写的 chapter2 必须使用 `\label{chp:related_work}`。`\ref{chp:conclusion}` 的修复留到写第五章时处理。

---

## Verification Plan

### Automated Tests
- 编译论文：`cd SEUThesisLatexTemplate-master && xelatex -interaction=nonstopmode main.tex && bibtex main && xelatex main.tex && xelatex main.tex`
- 检查交叉引用：确认 `\ref{chp:related_work}` 不再显示 ??
- 统计总引用数：`cat chapters/*.tex | grep -o '\\cite{[^}]*}' | ... | sort -u | wc -l` 确认 >= 100

### Manual Verification
- 用户审阅第二章内容的技术准确性和公式正确性
- 用户确认引用数量和年份分布是否满足要求
- 用户检查 PDF 排版效果

updateAtTime: 2026/4/14 20:14:31

planId: 3034d314-261b-4ed8-95b3-e10e8e6611c6