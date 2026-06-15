### 论文全文审查问题修复 ###
修复维度2（代码与论文一致性）中论文内部不自洽的问题、维度7（题注优化）中所有中等及建议问题、bib 条目补充修正，确保论文内部逻辑自洽。


# 论文维度2/7/bib 审查修复

## User Review Required

> [!IMPORTANT]
> 维度2中的以下问题需要用户确认实验实际使用的参数值，以决定修改论文描述还是保持现状：
> 1. TSSM e_layers：论文写 N_layers=1，代码默认 2 — 实验实际用的是哪个？
> 2. FSSM-AD seq_len：论文写 L=96，代码默认 192 — 实验实际用的是哪个？
> 3. SSE α 初始化：设计文档写 0.1，代码实际 0.05 — 论文中描述为"较小的正值"，是否需要明确写出具体数值？
>
> **由于用户明确表示"无需复现，论文内部逻辑自洽即可"，以上问题如果论文内部没有写死具体默认值数字（如只写"较小的正值"），则无需修改。如果论文明确写了具体数值，则需要确认后统一。**

> [!WARNING]
> Fourier-KAN 公式中的 W_in 投影矩阵在代码中不存在（代码用 x/scale 替代）。由于"论文内部逻辑自洽即可"，需要检查论文中 W_in 的定义和后续引用是否自洽。如果论文内部公式和文字描述一致，则无需修改。

## Proposed Changes

### 维度2：论文内部自洽性修复

---

#### [MODIFY] [chapter3.tex](file:///Users/wuziao/PycharmProjects/SAMBA/SEUThesisLatexTemplate-master/chapters/chapter3.tex)

**无需修改的项目（论文内部已自洽）：**
- Fourier-KAN W_in：论文内部公式和文字描述一致（都有 W_in），不影响论文内部逻辑
- SSE α 初始化：论文只写"较小的正值"，未写死具体数字，自洽
- τ_s 温度缩放因子：论文描述为"控制相似度分布的锐度"的参数，未声明可学习，自洽
- 预测头结构：论文只写"MLP"，未限定层数，自洽
- 融合投影层：论文内部逻辑自洽

**需要用户确认的项目（论文写了具体数值）：**
- N_layers 默认值=1 vs 代码 e_layers=2：论文超参数敏感性分析明确写了"默认值 N_layers=1"
- seq_len 默认值=96 vs 代码 seq_len=192：论文超参数敏感性分析明确写了"L=96"

> [!NOTE]
> 这两个参数论文中写了明确数值，需用户确认实验实际使用的值。如果实验用的确实是论文写的值（N_layers=1, L=96），则论文无需修改。

---

### 维度7：题注优化

---

#### [MODIFY] [chapter3.tex](file:///Users/wuziao/PycharmProjects/SAMBA/SEUThesisLatexTemplate-master/chapters/chapter3.tex)

1. **频谱相似度分析 caption**（第505行）：
```diff
- ETTh1 数据集上的频谱相似度分析。上左：7 个通道的原始波形；上右：稀疏化后的频谱相似度矩阵（每行保留 top-3）；下方：各通道的 FFT 幅度谱。
+ ETTh1 数据集频谱相似度分析
```

2. **超参数敏感性 caption**（第519行）：
```diff
- TSSM 在不同超参数设置下的 MSE 变化。虚线标记默认值位置。
+ TSSM 超参数敏感性分析
```

3. **主实验表 caption**（第326行）：
```diff
- TSSM 与基线方法在 7 个数据集上的多变量时间序列预测结果对比
+ TSSM 与基线方法在 7 个数据集上的预测结果对比
```

4. **效率对比表 caption**（第542行）：
```diff
- 模型效率对比（Traffic 数据集，Input=96，Predict=96）
+ 模型效率对比
```

5. **可视化图 caption 去除实验参数**（第415/427/439行）：
```diff
- Weather 数据集上各模型的预测结果可视化（预测长度 96）
+ Weather 数据集预测结果可视化
```
```diff
- ETTh2 数据集上各模型的预测结果可视化（预测长度 96）
+ ETTh2 数据集预测结果可视化
```
```diff
- Traffic 数据集上各模型的预测结果可视化（预测长度 96）
+ Traffic 数据集预测结果可视化
```

6. **雷达图 caption 精简**（第393行）：
```diff
- TSSM 与代表性基线在 7 个数据集上的平均预测性能雷达图
+ TSSM 与代表性基线预测性能雷达图
```

7. **消融实验 caption 统一**（第472行）：
```diff
- TSSM 消融实验结果（平均 MSE / MAE）
+ TSSM 消融实验结果
```

8. **基线方法概述 caption 区分**（第300行）：
```diff
- 基线方法概述
+ TSSM 实验基线方法概述
```

---

#### [MODIFY] [chapter4.tex](file:///Users/wuziao/PycharmProjects/SAMBA/SEUThesisLatexTemplate-master/chapters/chapter4.tex)

1. **效率对比表 caption**（第447行）：
```diff
- 异常检测方法效率对比（SMD 数据集，Input=96，Predict=96）
+ 异常检测方法效率对比
```

2. **基线方法概述 caption 区分**（第290行）：
```diff
- 基线方法概述
+ FSSM-AD 实验基线方法概述
```

---

### 参考文献补充修正

---

#### [MODIFY] [reference.bib](file:///Users/wuziao/PycharmProjects/SAMBA/SEUThesisLatexTemplate-master/reference.bib)

1. **补充 sellam2025maat 的 volume 和 pages**：
```diff
  @article{sellam2025maat,
    ...
+   volume={160},
+   pages={111685},
    year={2025}
  }
```

2. **更新 liu2024kan 为 ICLR 2025 正式版**：
```diff
- @article{liu2024kan,
-   title={KAN: Kolmogorov-Arnold Networks},
-   author={Liu, Ziming and others},
-   journal={arXiv preprint arXiv:2404.19756},
-   year={2024}
- }
+ @inproceedings{liu2024kan,
+   title={KAN: Kolmogorov-Arnold Networks},
+   author={Liu, Ziming and others},
+   booktitle={International Conference on Learning Representations},
+   year={2025}
+ }
```

3. **更新 chang2024llmts 为 ACM TIST 2025 正式版**：
```diff
- @article{chang2024llmts,
-   ...
-   journal={arXiv preprint arXiv:2308.08469},
-   year={2024}
- }
+ @article{chang2024llmts,
+   ...
+   journal={ACM Transactions on Intelligent Systems and Technology},
+   year={2025},
+   doi={10.1145/3719207}
+ }
```

---

## Verification Plan

### Automated Tests

完成所有修改后执行完整编译验证：

```bash
cd /Users/wuziao/PycharmProjects/SAMBA/SEUThesisLatexTemplate-master
xelatex -interaction=nonstopmode main.tex
bibtex main
xelatex -interaction=nonstopmode main.tex
xelatex -interaction=nonstopmode main.tex
```

编译后检查：
- `grep -i "error\|undefined" main.log | grep -v Font`
- 确认无新增引用警告
- 确认输出页数稳定

### Manual Verification

- 用户确认 TSSM N_layers 和 FSSM-AD seq_len 的实际实验值
- 用户检查修改后的 caption 是否符合预期


updateAtTime: 2026/4/24 16:01:07

planId: ec7208ff-81c3-4fcb-903e-5edcabc02361