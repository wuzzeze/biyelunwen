### thesis-defense-pptx ###
## 阶段一：准备与分析
- [ ] 创建 defense_ppt/ 工作目录及 images/ 子目录
- [ ] 用 thumbnail.py 生成模板 89 页缩略图并视觉确认各版式
- [ ] 编写 template-inventory.md（标注每页版式用途与选用索引）
- [ ] 编写 outline.md（24 页答辩大纲：标题/要点/配图/模板源页/备注）
- [ ] 批量将选用的 PDF 图片转为 PNG（150dpi）存入 images/

## 阶段二：复制重排
- [ ] 编写 rearrange-order.txt（24 页模板索引序列）
- [ ] 用 rearrange.py 生成 working.pptx 并核对页数

## 阶段三：填充文本
- [ ] 用 inventory.py 提取 working.pptx 文本到 text-inventory.json
- [ ] 编写 replacement-text.json（封面/目录/背景/现状部分，论文内容）
- [ ] 编写 replacement-text.json（TSSM 第3章部分）
- [ ] 编写 replacement-text.json（FSSM-AD 第4章部分）
- [ ] 编写 replacement-text.json（系统/总结/展望/致谢部分）
- [ ] 用 replace.py 应用替换生成 filled.pptx

## 阶段四：插入图片
- [ ] 编写 insert-images.py 并运行，插入架构图/雷达图/可视化图/系统截图

## 阶段五：演讲者备注
- [ ] 编写 答辩讲稿.md（24 页逐页口播词，含开场白与结束语）
- [ ] 编写脚本将讲稿写入各页 notes_slide 备注

## 阶段六：验证与产出
- [ ] 生成最终缩略图并逐页视觉检查，修正文字溢出/图片错位
- [ ] 输出 答辩PPT_吴子澳.pptx 并验证页数
- [ ] 编写 答辩问答预案.md（结合盲审意见的预测问题与回答）
- [ ] [manual] 用户用 PowerPoint/Keynote 打开核对版式、内容、图片、试讲时长

updateAtTime: 2026/5/30 23:49:27

planId: 2aff2b43-003c-4423-95cd-12ac090a3ce3