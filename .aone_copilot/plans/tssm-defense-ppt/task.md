### tssm-defense-ppt ###
# TSSM 答辩 PPT 任务清单

## 准备工作

- [x] 将论文 PDF 图片转换为 PNG 格式（编写 convert_figures.py 脚本）
  - [x] 转换 3 张架构图（tssm_framework, tde_architecture, sse_architecture）
  - [x] 转换 18 张可视化对比图（Weather/ETTh2/Traffic × 6 模型）

## 模板操作

- [x] 使用 rearrange.py 从开题报告模板中选取并重排 16 页幻灯片
- [x] 使用 inventory.py 提取 working.pptx 的文本清单

## 内容填充

- [x] 编写综合脚本 build_defense_ppt.py（替代 replacement-text.json + replace.py + insert_figures.py）
  - [x] 封面页：论文标题、作者、日期
  - [x] 目录页：章节名称
  - [x] 章节分隔页：各章节标题
  - [x] 研究背景页：问题描述、研究动机
  - [x] TSSM 框架页：模型概述文字
  - [x] TDE 页：时间分解编码器说明
  - [x] SSE 页：频谱相似度编码器说明
  - [x] 主实验结果页：精简数据表格
  - [x] 消融实验页：消融结果
  - [x] 可视化对比页（3页）：图片说明文字
  - [x] 结论页：主要贡献和未来工作
  - [x] 结束页：致谢文字

## 图片插入

- [x] 在 build_defense_ppt.py 中集成图片插入逻辑
  - [x] 第6页：TSSM 整体框架图
  - [x] 第7页：TDE 架构图
  - [x] 第8页：SSE 架构图
  - [x] 第12-14页：Weather/ETTh2/Traffic 可视化对比图

## 验证

- [ ] 打开最终 PPTX 文件，逐页检查内容和格式
- [ ] 确认总时长适合 5 分钟答辩


updateAtTime: 2026/4/3 16:16:55

planId: 57701bf9-04fb-4383-a334-c822b7504215