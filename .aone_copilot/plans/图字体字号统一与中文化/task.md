### 图字体字号统一与中文化 ###

# 图字体字号统一与中文化 - 任务清单

## 阶段一：公共配置 + 清理历史遗留

- [x] 更新 `figure_style.py`：简化为 `apply_thesis_font()` 仅统一字体
- [x] 删除历史遗留脚本 `gen_fssm_ad_architecture.py`
- [x] 删除历史遗留脚本 `gen_mamba_selective.py`
- [x] 删除历史遗留脚本 `generate_mamba_selective_fig.py`

## 阶段二：统一第三章图字体（4 个脚本）

- [x] 修改 `gen_spectral_similarity_vis.py`：字体统一
- [x] 修改 `gen_tssm_radar.py`：字体统一
- [x] 修改 `gen_hyperparameter_sensitivity.py`：字体统一
- [x] 修改 `gen_lookback_analysis.py`：字体统一
- [x] 运行第三章 4 个脚本并确认生成成功

## 阶段三：统一第四章图字体（5 个脚本）

- [x] 修改 `gen_freq_patching_vis.py`：字体统一
- [x] 修改 `gen_anomaly_detection_vis.py`：字体统一
- [x] 修改 `gen_dual_score_vis.py`：字体统一
- [x] 修改 `gen_fssm_ad_hyperparam.py`：字体统一
- [x] 修改 `gen_fssm_ad_radar.py`：字体统一
- [x] 修改 `gen_freq_patching_module.py`：字体统一
- [x] 运行第四章 6 个脚本并确认生成成功

## 阶段四：预测可视化 + 编译验证

- [x] 修改 `generate_simulated_vis.py`：字体统一
- [x] 运行 `generate_simulated_vis.py` 并复制图片到论文目录
- [x] 编译论文 `main.tex` 生成最终 PDF
- [x] 更新 AGENT.md 记录本次变更


updateAtTime: 2026/4/25 16:16:56

planId: c749df10-788a-4098-acbd-ee7e5297f0a8