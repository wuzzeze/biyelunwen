### 英文技术报告 ###
将毕业论文第三章(TSSM)和第四章(FSSM-AD)合并翻译为一篇IEEE英文技术报告，使用IEEETrans会议模板，输出到`英文技术报告/`目录。

# 英文技术报告：合并翻译毕业论文第三章(TSSM)与第四章(FSSM-AD)

将毕业论文中 TSSM（多变量时间序列预测）和 FSSM-AD（异常检测）两个技术章节合并翻译为一篇 IEEE 格式的英文技术报告。适当精简内容，新建精简版 bib，作者信息保持模板默认。

## Proposed Changes

### 图片资源准备

将毕业论文中需要的 13 张图片复制到报告目录的 `figures/` 子目录下。

#### [NEW] figures/ 目录

从 `SEUThesisLatexTemplate-master/figures/content/` 复制以下 13 张图：

**TSSM（8张）：**
- `tssm_overall_framework.pdf` — 整体架构图
- `tde_architecture.pdf` — TDE 结构图
- `sse_architecture.pdf` — SSE 结构图
- `tssm_radar.pdf` — 性能雷达图
- `spectral_similarity_vis.pdf` — 频谱相似度热力图
- `vis_weather_96.pdf` — Weather 预测可视化
- `vis_etth2_96.pdf` — ETTh2 预测可视化
- `hyperparameter_sensitivity.pdf` — 超参数敏感性分析

**FSSM-AD（5张）：**
- `fssm_ad_architecture.pdf` — 整体架构图
- `freq_patching_vis.pdf` — 时域 vs 频域分片对比
- `fssm_ad_radar.pdf` — 性能雷达图
- `anomaly_detection_vis.pdf` — 异常检测可视化
- `dual_score_vis.pdf` — 双域异常评分曲线

---

### 参考文献

#### [NEW] [references.bib](file:///Users/wuziao/PycharmProjects/SAMBA/英文技术报告/references.bib)

从 `SEUThesisLatexTemplate-master/reference.bib` 中筛选约 25-30 条技术报告实际引用的参考文献，新建精简版 bib 文件。包括：
- TSSM 引用的 14 条（kim2022reversible, wu2021autoformer, nie2023patchtst, gu2023mamba, cheng2025duet, jang2017categorical 等基线方法）
- FSSM-AD 引用的条目（wang2024fkm, xu2022anomaly 等基线方法）
- Introduction/Related Work 中可能新增的引用

---

### 主文件

#### [MODIFY] [conference_101719.tex](file:///Users/wuziao/PycharmProjects/SAMBA/英文技术报告/conference_101719.tex)

将模板内容替换为完整的技术报告。整体结构如下：

**Title**: "State Space Models for Multivariate Time Series Analysis: A Unified Framework for Forecasting and Anomaly Detection"

**Section I: Introduction**（~1页）
- MTS 分析的重要性与挑战
- TSSM 的动机与贡献（预测任务）
- FSSM-AD 的动机与贡献（异常检测任务）
- 统一 SSM 框架的思路
- 贡献列表（合并两章的 contributions）

**Section II: Related Work**（~0.5页）
- (A) State Space Models (S4/Mamba)
- (B) Multivariate Time Series Forecasting
- (C) Time Series Anomaly Detection

**Section III: TSSM for Time Series Forecasting**（~2页）
- (A) Overall Framework（含架构图 Fig.1）
- (B) Temporal Decomposition Encoder（含 TDE 结构图 Fig.2，公式 5-6 个）
- (C) Spectral Similarity Encoder（含 SSE 结构图 Fig.3，公式 4-5 个）
- (D) Gated Fusion and Prediction Head（公式 2-3 个）

**Section IV: TSSM Experiments**（~1.5页）
- (A) Datasets and Setup（含数据集统计表 Tab.I）
- (B) Main Results（含主实验表 Tab.II，雷达图 Fig.4）
- (C) Ablation Study（含消融表 Tab.III）
- (D) Spectral Similarity Analysis（含热力图 Fig.5）
- (E) Prediction Visualization（含可视化 Fig.6-7）
- (F) Hyperparameter Sensitivity（含 Fig.8）

**Section V: FSSM-AD for Anomaly Detection**（~2页）
- (A) Overall Framework（含架构图 Fig.9）
- (B) Frequency Patching and Fourier-KAN（含分片对比图 Fig.10，公式 3-4 个）
- (C) Energy-aware Channel Fusion Module（公式 4-5 个）
- (D) Gated Sharpening Temperature（公式 2-3 个）
- (E) Dual-domain Anomaly Scoring（公式 2-3 个）

**Section VI: FSSM-AD Experiments**（~1.5页）
- (A) Datasets and Setup
- (B) Main Results（含主实验表 Tab.IV，雷达图 Fig.11）
- (C) Ablation Study（含消融表 Tab.V）
- (D) Anomaly Detection Visualization（含 Fig.12-13）

**Section VII: Conclusion**（~0.3页）
- 两个模型的贡献总结
- Future Work

**图表统计**：13 张图 + 5 张表（TSSM: 8图3表, FSSM-AD: 5图2表）

> [!IMPORTANT]
> 由于文件内容较长，将分多次写入：先创建基础框架（Title/Abstract/宏包/Section骨架），再逐 Section 填充内容。

---

## Verification Plan

### Automated Tests
- 在 `英文技术报告/` 目录下执行 `pdflatex conference_101719.tex` 编译验证
- 检查无 undefined reference 和 missing figure 错误
- 验证 bibtex 编译无缺失引用

### Manual Verification
- 用户检查 PDF 输出的排版效果
- 用户确认翻译质量和内容精简程度


updateAtTime: 2026/5/7 17:04:53

planId: 759ed665-b54f-436f-be63-246b2d9757a4