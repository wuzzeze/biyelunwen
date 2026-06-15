### 第四章补充实验 ###

## 生成可视化图脚本
- [x] 1. 新建 `figures/content/gen_fssm_ad_hyperparam.py`，生成超参数敏感性分析图（2×2 子图：P/W/λ/S）
- [x] 2. 修改 `figures/content/gen_anomaly_detection_vis.py`，调整模拟数据参数使其更贴合 PSM/MSL 特性
- [x] 3. 新建 `figures/content/gen_dual_score_vis.py`，重建双域评分可视化生成脚本

## 运行生成图
- [x] 4. 运行生成脚本，生成 `fssm_ad_hyperparam.pdf`、`anomaly_detection_vis.pdf`、`dual_score_vis.pdf`

## LaTeX 文档更新
- [x] 5. 在 chapter4.tex 中插入"超参数敏感性分析"小节（含 figure 引用 + 4 段分析文字）
- [x] 6. 在 chapter4.tex 中插入"计算效率对比"小节（含 table 数据 + 4 段分析文字）
- [x] 7. 更新 chapter4.tex 的"本章小结"段落，加入两项新实验的总结

## 验证
- [x] 8. 编译 LaTeX，验证无语法错误，PDF 正常生成（119页）
- [x] 9. 检查跨小节数据一致性（小结中的描述与表格/图一致）


updateAtTime: 2026/4/22 17:46:28

planId: 