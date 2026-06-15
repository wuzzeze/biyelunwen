### 硕士答辩PPT制作 ###
## 准备阶段
- [ ] 检查 pptx skill 依赖环境（python-pptx、markitdown、libreoffice、poppler、Pillow）
- [ ] 创建工作目录 defense_ppt/ 并复制模板为工作副本
- [ ] 生成模板缩略图网格，确认 0-48 内容页中每个版式的具体用途与可填充形状
- [ ] 将引用的 PDF 图片批量转换为 PNG（架构图、雷达图、可视化图）

## 模板内容填充（工作流二）
- [ ] 用 rearrange.py 挑选并重排 22 个版式页生成 working.pptx
- [ ] 用 inventory.py 提取 working.pptx 的文本形状清单 text-inventory.json
- [ ] 编写 replacement-text.json：填充封面/目录/背景/现状页（页1-4）内容
- [ ] 编写 replacement-text.json：填充 TSSM 部分（页5-11）内容
- [ ] 编写 replacement-text.json：填充 FSSM-AD 部分（页12-17）内容
- [ ] 编写 replacement-text.json：填充系统与总结部分（页18-22）内容
- [ ] 用 replace.py 应用文本替换生成 ppt_with_text.pptx

## 图片插入
- [ ] 编写 python-pptx 脚本，将 TSSM 相关图片插入对应页（架构图、雷达图、效率图）
- [ ] 将 FSSM-AD 相关图片插入对应页（架构图、双域评分、可视化）
- [ ] 将系统架构图与界面截图插入系统展示页

## 备注与配套材料
- [ ] 用 python-pptx 为每页写入演讲者备注（notes）
- [ ] 生成逐页答辩讲稿 defense_script.md（口播词，控制 15-20 分钟）
- [ ] 生成答辩预测问答 defense_qa.md（结合盲审意见 5 大质疑点）

## 验证阶段
- [ ] 生成最终 PPT 缩略图，检查布局、文字溢出、图片位置
- [ ] 转 PDF 预览验证可正常打开，修复发现的问题
- [ ] [manual] 用户在 PowerPoint/Keynote 打开检查校徽配色版式，对照讲稿试讲确认时长

updateAtTime: 2026/5/30 23:48:06

planId: 2aff2b43-003c-4423-95cd-12ac090a3ce3