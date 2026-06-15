### 英文技术报告 ###
# 英文技术报告任务清单

## 资源准备
- [x] 创建 `英文技术报告/figures/` 目录，从毕业论文复制 13 张图片
- [x] 从 `reference.bib` 筛选并创建精简版 `英文技术报告/references.bib`（31条）

## 主文件撰写（conference_101719.tex）
- [x] 创建基础框架：宏包引入、Title、Author、Abstract、Keywords、Section 骨架
- [x] 撰写 Section I: Introduction
- [x] 撰写 Section II: Related Work
- [x] 撰写 Section III: TSSM for Time Series Forecasting（方法部分）
  - [x] III-A: Overall Framework + 架构图
  - [x] III-B: Temporal Decomposition Encoder + 公式
  - [x] III-C: Spectral Similarity Encoder + 公式
  - [x] III-D: Gated Fusion and Prediction Head
- [x] 撰写 Section IV: TSSM Experiments
  - [x] IV-A: Datasets and Setup + 数据集表
  - [x] IV-B: Main Results + 主实验表 + 雷达图
  - [x] IV-C: Ablation Study + 消融表
  - [x] IV-D~F: Spectral Analysis + Visualization + Hyperparameter
- [x] 撰写 Section V: FSSM-AD for Anomaly Detection（方法部分）
  - [x] V-A: Overall Framework + 架构图
  - [x] V-B: Frequency Patching and Fourier-KAN + 公式
  - [x] V-C: Energy-aware Channel Fusion Module + 公式
  - [x] V-D: Gated Sharpening Temperature + 公式
  - [x] V-E: Dual-domain Anomaly Scoring + 公式
- [x] 撰写 Section VI: FSSM-AD Experiments
  - [x] VI-A: Datasets and Setup
  - [x] VI-B: Main Results + 主实验表 + 雷达图
  - [x] VI-C: Ablation Study + 消融表
  - [x] VI-D: Anomaly Detection Visualization
- [x] 撰写 Section VII: Conclusion

## 编译验证
- [x] pdflatex + bibtex 编译通过，无错误
- [x] 检查所有图表正确显示、引用无 undefined
- [ ] 用户审阅 PDF 输出效果

## 图表英文化

- [x] 创建 `gen_simulated_vis_en.py`：预测可视化英文版（Weather_96_combined + ETTh2_96_combined）
- [x] 创建 `gen_spectral_similarity_vis_en.py`：频谱相似度可视化英文版
- [x] 创建 `gen_freq_patching_vis_en.py`：频域分片可视化英文版
- [x] 创建 `gen_anomaly_detection_vis_en.py`：异常检测可视化英文版
- [x] 创建 `gen_dual_score_vis_en.py`：双域异常评分可视化英文版
- [x] 运行 5 个英文版脚本，确认成功生成 PDF
- [x] 检查生成的 PDF 无中文残留
- [x] 将 6 张英文 PDF 拷贝到 `英文技术报告/figures/` 覆盖旧版
- [ ] 用户目视确认英文图表效果


updateAtTime: 2026/5/7 17:04:53

planId: 759ed665-b54f-436f-be63-246b2d9757a4