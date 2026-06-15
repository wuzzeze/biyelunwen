### 硕士答辩PPT制作 ###
基于东南大学89页答辩模板，为《面向多变量时间序列的预测与预测驱动异常检测方法研究》制作15-20分钟答辩PPT（约22页，两模型为主系统为辅），并配套演讲者备注、逐页讲稿和答辩问答。

# 硕士学位论文答辩 PPT 制作方案

为东南大学硕士论文《面向多变量时间序列的预测与预测驱动异常检测方法研究》制作答辩材料。采用 pptx skill 的**工作流二（基于模板创建 PPT）**，复用目录下现成的东南大学答辩模板（89 页，16:9），保留校徽、松针绿/金陵黄配色与规范版式，填充论文内容。

## 答辩定位

- **时长**：15-20 分钟 → PPT 正文约 22 页（含封面/目录/结束页），讲解节奏约 0.8 分钟/页
- **侧重**：两模型为主（TSSM 第三章 + FSSM-AD 第四章约占 60%），系统为辅（第五章约 15%），开场与结论约 25%
- **配套产物**：PPT 内嵌演讲者备注 + 逐页讲稿（口播词）+ 答辩预测问题与回答（结合盲审意见）

## 内容结构（22 页规划）

| 页 | 模块 | 内容 | 配图 |
|----|------|------|------|
| 1 | 封面 | 论文标题、作者、导师、答辩信息 | 校徽（模板自带） |
| 2 | 目录 | 研究背景→预测方法→异常检测→系统→总结 | 模板目录版式 |
| 3 | 研究背景 | 多变量时序四大应用场景、IoT数据爆发、预测驱动异常检测递进关系 | 四场景示意 |
| 4 | 研究现状与问题 | 技术演进(RNN→Transformer→SSM)、四大问题↔三大贡献对照 | — |
| 5 | 章节分隔 | 第一部分：TSSM 多变量时序预测 | 模板分隔页 |
| 6 | TSSM动机 | 三大痛点：维度纠缠/时间模式异质/变量噪声；为何选Mamba | — |
| 7 | TSSM架构 | 双分支并行总览（TDE+SSE+门控融合） | tssm_framework.pdf |
| 8 | TDE编码器 | 序列分解→门控融合→Mamba沿时间扫描 | tde_architecture.pdf |
| 9 | SSE编码器 | FFT→可学习马氏距离→Gumbel-Softmax稀疏聚合 | sse_architecture.pdf |
| 10 | TSSM主实验 | 7数据集SOTA：Weather0.227/ECL0.162/Traffic0.395 | tssm_radar.pdf |
| 11 | TSSM消融+效率 | 各模块贡献、3.87M参数、回看窗口越长越好 | hyperparameter/lookback |
| 12 | 章节分隔 | 第二部分：FSSM-AD 预测驱动异常检测 | 模板分隔页 |
| 13 | FSSM-AD动机 | 频域价值、预测驱动范式、与TSSM技术迁移 | freq_patching_vis.pdf |
| 14 | FSSM-AD架构 | 五大机制：频域分片/Fourier-KAN/CFM/GST/双域评分 | fssm_ad_architecture.pdf |
| 15 | 双域评分 | 时域抓突变+频域抓渐变互补 | dual_score_vis.pdf |
| 16 | FSSM-AD主实验 | 5数据集20点16项SOTA、Aff-F1全优 | fssm_ad_radar.pdf |
| 17 | FSSM-AD消融+可视化 | 各模块贡献、2.83M参数、异常检测效果 | anomaly_detection_vis.pdf |
| 18 | 章节分隔 | 第三部分：分析系统 | 模板分隔页 |
| 19 | 系统设计 | 前后端分离(Vue3+FastAPI)、四层架构、工厂模式九模型 | system_architecture.pdf |
| 20 | 系统展示 | 训练监控/预测/异常检测界面演示 | 5_train_monitor/5_predict/5_anomaly.jpg |
| 21 | 总结与展望 | 三大贡献回顾、三点未来展望 | — |
| 22 | 致谢页 | 感谢各位老师 | 模板致谢页 |

## 制作流程（pptx skill 工作流二）

### 准备阶段
- 环境检查：确认 python-pptx、markitdown、libreoffice、poppler 等依赖
- 工作目录：在 `SEUThesisLatexTemplate-master/` 下创建 `defense_ppt/` 工作目录
- 模板缩略图：`thumbnail.py 东南大学.pptx` 生成缩略图，确认每页版式（已初步分析：内容页 0-48、素材页 49-63、说明页 64-88）
- 图片转换：将引用的 PDF 图片转为 PNG（PPT 需位图），用 pdftoppm/sips 处理 `tssm_framework.pdf` 等架构图

### 制作阶段（rearrange → inventory → replace）
- **重排选页**：用 `rearrange.py` 从模板中挑选 22 个合适版式页，按结构顺序复制重排为 `working.pptx`
- **提取文本清单**：用 `inventory.py working.pptx text-inventory.json` 提取每页可填充的文本形状
- **生成替换内容**：编写 `replacement-text.json`，为每页形状填入论文内容（标题/要点/数据），未填充的形状自动清空
- **应用替换**：用 `replace.py` 生成填充文本后的 PPT
- **插入图片**：模板替换不处理图片，需用 python-pptx 脚本将转换好的 PNG 架构图/雷达图/系统截图插入对应页的占位区域

### 备注与讲稿
- **演讲者备注**：用 python-pptx 为每页写入 notes（演讲提示）
- **逐页讲稿**：生成 `defense_script.md`，每页对应一段口播词（控制总时长 15-20 分钟）
- **答辩问答**：生成 `defense_qa.md`，结合盲审意见准备预测问题与回答

### 验证阶段
- 生成最终 PPT 缩略图，视觉检查布局、文字溢出、图片位置
- 转 PDF 预览（soffice --convert-to pdf）

## 答辩问答重点（基于盲审意见）

盲审核心质疑点需重点准备：
1. **单 seed 实验** → 准备"实验在固定种子下保证可复现，多种子重复是后续工作"的回应
2. **异常检测阈值** → 解释 Point-Adjust 协议与阈值设置合理性
3. **组合式创新/与 [66] Fourier-KAN-Mamba 重合** → 强调 CFM 能量感知融合、双域评分、GST 是本文原创设计，明确区分借鉴与改进边界
4. **表 3.4 数据疑似重复** → 准备数据正确性说明
5. **系统测试单薄** → 坦诚定位为研究原型

> [!IMPORTANT]
> 模板中带 `_old` 后缀的图片为旧版本，必须使用新版（如用 `tssm_framework.pdf` 而非 `tssm_framework_old.pdf`）。

## Verification Plan

### Automated Tests
- `python "$SKILL_DIR/scripts/thumbnail.py" output.pptx thumbnails --cols 4` 生成缩略图网格检查布局
- `soffice --headless --convert-to pdf output.pptx` 转 PDF 验证可正常打开
- python-pptx 脚本校验最终页数与文本内容

### Manual Verification
- 用户在 PowerPoint/Keynote 中打开最终 PPT，检查校徽、配色、版式是否正确
- 用户对照讲稿试讲，确认时长在 15-20 分钟
- 用户审阅答辩问答，补充个性化回答

updateAtTime: 2026/5/30 23:48:06

planId: 2aff2b43-003c-4423-95cd-12ac090a3ce3