### 盲审意见修订 ###
修复全文文献引用问题和前后文逻辑不一致，包括：补充 2 篇遗漏引用、第一章总结段补充 LLM 论述、第六章补充 Weather 数据集、清理模板无关 bib 条目

# 全文文献引用与逻辑一致性修复

## 调研结论

经过系统调研，论文引用数为 115 是因为 LLM 段落引用的 6 篇文献在第二章中已被引用，不会新增引用数量。真正的问题是：

1. bib 中有 2 篇与论文主题高度相关的文献（`luo2025hybrid`、`sellam2025maat`）从未被引用，属于遗漏
2. 第一章总结段落完全未提及 LLM 方向，形成逻辑断裂
3. 第六章 TSSM 最优数据集遗漏了 Weather

## Proposed Changes

### 第一章绪论

#### [MODIFY] [chapter1.tex](file:///Users/wuziao/PycharmProjects/SAMBA/SEUThesisLatexTemplate-master/chapters/chapter1.tex)

**修改 1：预测方法总结段补充 LLM 论述**

在"综合来看，现有的多变量时间序列预测方法在以下方面仍存在不足"段落中，在三个不足点之后、"值得注意的是"过渡句之前，增加 1 句关于 LLM 方向的总结性说明，解释为何本文选择 SSM 而非 LLM 路线。

**修改 2：异常检测综述补充 2 篇遗漏引用**

在异常检测综述的适当位置引用 `luo2025hybrid`（ICLR 2025 多元时序异常检测）和 `sellam2025maat`（Mamba 自适应异常 Transformer）。
- `luo2025hybrid`：可在异常检测的重构/预测方法段落中引用
- `sellam2025maat`：可在异常检测的频域/SSM 相关段落中引用

> [!IMPORTANT]
> 需要先用 paper-search skill 验证这 2 篇论文的真实性和准确性，确认后再引用。

---

### 第六章总结

#### [MODIFY] [chapter6.tex](file:///Users/wuziao/PycharmProjects/SAMBA/SEUThesisLatexTemplate-master/chapters/chapter6.tex)

**修改 3：补充 Weather 数据集**

chapter6 总结中 TSSM 最优数据集仅列举了"ECL、Traffic 和 ETTm2"3 个，遗漏了 Weather。需改为"Weather、ECL、Traffic 和 ETTm2"4 个数据集，与摘要和 chapter3 保持一致。

---

### 参考文献清理

#### [MODIFY] [reference.bib](file:///Users/wuziao/PycharmProjects/SAMBA/SEUThesisLatexTemplate-master/reference.bib)

**修改 4：删除模板无关 bib 条目**

删除以下 9 个模板自带/无关条目（保留 `luo2025hybrid`、`sellam2025maat`、`sen2019think` 用于引用）：
- `seugs2015rule`（东南大学格式规定）
- `seugs2018license`（授权声明模板）
- `muzi2020ctex`（知乎文章）
- `blum2013learning`（数据库隐私）
- `feng2019androidsecurity`（Android安全）
- `forrest2008evolution`（系统调用监控）
- `gibbs1998bayesian`（高斯过程博士论文）
- `srivastava2011operating`（操作系统接口）
- `williams2006gaussian`（高斯过程教材）

清理后 bib 条目数将从 127 降至 118，引用数将从 115 增至 117-118（取决于 sen2019think 是否引用）。

---

## Verification Plan

### Automated Tests
1. 用 paper-search skill 验证 `luo2025hybrid` 和 `sellam2025maat` 的论文真实性
2. 执行完整 LaTeX 编译：`xelatex` → `bibtex` → `xelatex` × 2
3. 检查编译日志中无 `LaTeX Error` 和 `Citation undefined`
4. `grep` 验证引用数量变化
5. 确认 bib 中所有条目均在正文中被引用（零未引用条目）


updateAtTime: 2026/4/24 21:44:05

planId: c3301d11-bc85-47b0-834c-d1ce61f83303