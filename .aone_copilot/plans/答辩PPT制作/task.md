### 答辩PPT制作 ###

- [x] 阶段A-1：用 inventory.py 提取东南大学.pptx 全部文本框结构到 template-inventory.json
- [x] 阶段A-2：生成模板缩略图网格并人工核对各版式页用途，记录到 template-inventory.md
- [x] 阶段B-1：编写 outline.md，确定22页内容到模板页索引的精确映射
- [x] 阶段B-2：用 rearrange.py 按映射复制/重排模板页，生成 working.pptx
- [x] 阶段C-1：用 inventory.py 提取 working.pptx 待填文本框到 text-inventory.json
- [x] 阶段C-2：基于论文章节内容编写封面/目录/背景页的 replacement-text.json（第1-6页）
- [x] 阶段C-3：编写 TSSM 部分文本替换内容（第7-13页，数据以chapter3.tex为准）
- [x] 阶段C-4：编写 FSSM-AD 部分文本替换内容（第14-19页，数据以chapter4.tex为准）
- [x] 阶段C-5：编写系统/总结/致谢页文本替换内容（第20-23页）
- [x] 阶段C-6：用 replace.py 应用全部文本替换生成 output_text.pptx
- [x] 阶段C-7：编写 PDF转PNG 脚本，将复用的论文图（tssm_framework/fssm_ad_architecture/雷达图/可视化/系统截图等）转为PNG
- [x] 阶段C-8：编写 insert_figures.py，用 python-pptx 将图片按页插入到对应位置
- [x] 阶段D-1：生成最终PPT缩略图，逐页核对文字溢出/图文重叠/对比度问题（程序化验证通过，LibreOffice未装完，用户后续人工验证）
- [x] 阶段D-2：修正发现的视觉问题并重新生成，迭代至干净（replace.py溢出检测修复6处后通过）
- [x] 阶段E-1：编写 add_notes.py，为每页写入精简演讲者备注
- [x] 阶段E-2：产出 答辩讲稿.md（逐页完整口播逐字稿，标注时间检查点，15-20分钟配速）
- [x] 阶段E-3：产出 答辩问答.md（结合盲审意见的预测问题与回答）
- [ ] [manual] 用户在 PowerPoint/WPS 打开 .pptx 验证版式/配色/文字/图片正常
- [ ] [manual] 用户按讲稿试讲一遍验证时长落在15-20分钟
- [ ] [manual] 用户核对所有数据与论文一致


updateAtTime: 2026/5/30 23:53:20

planId: 2aff2b43-003c-4423-95cd-12ac090a3ce3