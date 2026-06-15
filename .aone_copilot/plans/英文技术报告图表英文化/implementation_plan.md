### 英文技术报告图表英文化 ###
将英文技术报告中 5 张含中文标签的脚本生成图改为英文版本。在大论文项目 SEUThesisLatexTemplate-master 下新建英文版生成脚本，运行后将 PDF 拷贝到英文技术报告目录。

# 英文技术报告图表英文化

将英文技术报告中脚本生成的图表从中文标签改为英文标签。工作方式：在大论文项目 `SEUThesisLatexTemplate-master` 下新建英文版生成脚本，运行生成英文 PDF 后拷贝到 `英文技术报告/figures/`。

## 图表分类总览

| 图片 | 来源脚本 | 中文标签 | 处理方式 |
|---|---|---|---|
| `tssm_radar.pdf` | `gen_tssm_radar.py` | 无 | **直接用，不处理** |
| `fssm_ad_radar.pdf` | `gen_fssm_ad_radar.py` | 无 | **直接用，不处理** |
| `hyperparameter_sensitivity.pdf` | `gen_hyperparameter_sensitivity.py` | 无 | **直接用，不处理** |
| `spectral_similarity_vis.pdf` | `gen_spectral_similarity_vis.py` | 有 | **需英文化** |
| `freq_patching_vis.pdf` | `gen_freq_patching_vis.py` | 有 | **需英文化** |
| `anomaly_detection_vis.pdf` | `gen_anomaly_detection_vis.py` | 有 | **需英文化** |
| `dual_score_vis.pdf` | `gen_dual_score_vis.py` | 有 | **需英文化** |
| `Weather_96_combined.pdf` | `generate_simulated_vis.py`（SAMBA根目录） | 有 | **需英文化** |
| `ETTh2_96_combined.pdf` | `generate_simulated_vis.py`（SAMBA根目录） | 有 | **需英文化** |
| 4张模型结构图 | 用户手绘 | — | **用户自行修改** |

---

## Proposed Changes

### Component 1: 预测可视化图英文化（Weather_96_combined + ETTh2_96_combined）

源脚本 [generate_simulated_vis.py](file:///Users/wuziao/PycharmProjects/SAMBA/generate_simulated_vis.py) 位于 SAMBA 根目录，一个脚本用 `plt.subplots(3,2)` 直接生成 3×2 的 combined 大图，不需要 checkpoint，只需要数据集 CSV。

需要翻译的中文标签：
- `真实值` → `GroundTruth`
- `预测值` → `Prediction`
- `输入` → `Input`
- `预测` → `Forecast`

#### [NEW] [gen_simulated_vis_en.py](file:///Users/wuziao/PycharmProjects/SAMBA/SEUThesisLatexTemplate-master/figures/content/gen_simulated_vis_en.py)

从 `generate_simulated_vis.py` 拷贝，修改：
- 所有中文标签替换为英文
- 移除 `figure_style.py` 的中文字体依赖，改为 `Times New Roman`
- 数据集路径改为相对于大论文项目的路径（`../../dataset/`）
- 输出路径改为当前目录（`./Weather_96_combined.pdf` 等）
- 仅生成 combined 图（不生成单张图）

---

### Component 2: 频谱相似度可视化英文化（spectral_similarity_vis）

源脚本 [gen_spectral_similarity_vis.py](file:///Users/wuziao/PycharmProjects/SAMBA/SEUThesisLatexTemplate-master/figures/content/gen_spectral_similarity_vis.py)，依赖 `ETTh1.csv` 数据集。

需要翻译的中文标签：
- `时间步` → `Time Step`
- `数值` → `Value`
- `ETTh1 七通道时间序列` → `ETTh1 Seven-Channel Time Series`
- `掩码频谱相似度矩阵` → `Masked Spectral Similarity Matrix`
- `频率` → `Frequency`
- `幅度` → `Amplitude`

#### [NEW] [gen_spectral_similarity_vis_en.py](file:///Users/wuziao/PycharmProjects/SAMBA/SEUThesisLatexTemplate-master/figures/content/gen_spectral_similarity_vis_en.py)

从 `gen_spectral_similarity_vis.py` 拷贝，修改所有中文标签为英文，字体改为 Times New Roman。

---

### Component 3: 频域分片可视化英文化（freq_patching_vis）

源脚本 [gen_freq_patching_vis.py](file:///Users/wuziao/PycharmProjects/SAMBA/SEUThesisLatexTemplate-master/figures/content/gen_freq_patching_vis.py)，使用合成数据，无外部依赖。

需要翻译的中文标签：
- `时间步` → `Time Step`
- `数值` → `Value`
- `(a) 时域分片` → `(a) Time-domain Patching`
- `(b) 频域分片` → `(b) Frequency-domain Patching`
- `频率` → `Frequency`
- `幅度` → `Amplitude`

#### [NEW] [gen_freq_patching_vis_en.py](file:///Users/wuziao/PycharmProjects/SAMBA/SEUThesisLatexTemplate-master/figures/content/gen_freq_patching_vis_en.py)

从 `gen_freq_patching_vis.py` 拷贝，修改所有中文标签为英文，字体改为 Times New Roman。

---

### Component 4: 异常检测可视化英文化（anomaly_detection_vis）

源脚本 [gen_anomaly_detection_vis.py](file:///Users/wuziao/PycharmProjects/SAMBA/SEUThesisLatexTemplate-master/figures/content/gen_anomaly_detection_vis.py)，PSM 子图依赖真实 `PSM.csv`（路径 `dataset/dataset/anomaly_detect/data/PSM.csv`），MSL 子图使用模拟数据。

需要翻译的中文标签：
- `真实异常` → `Ground Truth`
- `预测异常` → `Predicted`
- `时间步` → `Time Step`
- `传感器数值` → `Sensor Value`
- `遥测数值` → `Telemetry Value`
- `(a) PSM 数据集` → `(a) PSM Dataset`
- `(b) MSL 数据集` → `(b) MSL Dataset`

#### [NEW] [gen_anomaly_detection_vis_en.py](file:///Users/wuziao/PycharmProjects/SAMBA/SEUThesisLatexTemplate-master/figures/content/gen_anomaly_detection_vis_en.py)

从 `gen_anomaly_detection_vis.py` 拷贝，修改所有中文标签为英文，字体改为 Times New Roman，PSM.csv 路径使用 `../../dataset/dataset/anomaly_detect/data/PSM.csv`。

---

### Component 5: 双域异常评分可视化英文化（dual_score_vis）

源脚本 [gen_dual_score_vis.py](file:///Users/wuziao/PycharmProjects/SAMBA/SEUThesisLatexTemplate-master/figures/content/gen_dual_score_vis.py)，使用合成数据，无外部依赖。

需要翻译的中文标签：
- `真实异常` → `Ground Truth`
- `阈值` → `Threshold`
- `时间步` → `Time Step`
- `(a) 时域预测误差 $S_{\mathrm{temp}}$` → `(a) Temporal Prediction Error $S_{\mathrm{temp}}$`
- `(b) 频域能量分数 $S_{\mathrm{energy}}$` → `(b) Frequency Energy Score $S_{\mathrm{energy}}$`
- `(c) 融合异常分数 $S$` → `(c) Fused Anomaly Score $S$`

#### [NEW] [gen_dual_score_vis_en.py](file:///Users/wuziao/PycharmProjects/SAMBA/SEUThesisLatexTemplate-master/figures/content/gen_dual_score_vis_en.py)

从 `gen_dual_score_vis.py` 拷贝，修改所有中文标签为英文，字体改为 Times New Roman。

---

### Component 6: 拷贝生成的英文 PDF 到英文技术报告

运行所有英文版脚本后，将 5 张新生成的 PDF 拷贝到 `英文技术报告/figures/`，覆盖旧的中文版。

---

## Verification Plan

### Automated Tests
- 依次运行 5 个英文版脚本，确认无报错且成功生成 PDF
- 用 `strings` 命令检查生成的 PDF 中不含中文字符

### Manual Verification
- 请用户打开生成的 PDF 目视确认英文标签正确、布局美观

updateAtTime: 2026/5/13 10:57:14

planId: 0a7d6872-7d08-42ae-a904-55189151e3e6