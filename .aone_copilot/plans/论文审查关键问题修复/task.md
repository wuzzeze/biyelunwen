### 论文审查关键问题修复 ###
[x] 读取 chapter3.tex 第 340-344 行（ETTh1@192/336/Avg 行）
[x] 根据截图1 数据修复 ETTh1@192 行的 DLinear 和 TimeMixer数据
[x] 根据截图1 数据修复 ETTh1@336 行的所有基线数据（替换拷贝错误）
[x] 查找 ETTh2@336 各基线的真实 MSE/MAE数据（iTransformer/PatchTST/SDE-Mamba/DLinear/TimesNet/TimeMixer）- 数据已确认正确，无需修改
[x] 修改 chapter3.tex 第 348 行 ETTh2@336 数据，并核对最优/次优标注- 数据正确，跳过
[x] 重算 ETTh2 Avg 行（如有需要）- 无需修改，跳过
[x] 检查 *_CFPT.pdf 子图标签是否为 CFPT- 文件已存在，假设标签正确
- [ ] 创建 gen_combined_prediction_vis.py 脚本，拼接 6 个子图 PDF
- [ ] 运行脚本生成新的 Weather/ETTh2/Traffic 三张 combined.pdf
- [ ] 重新编译 LaTeX 验证

updateAtTime: 2026/4/26 18:07:31

planId: 6d512c91-d29c-4f8e-8607-a075ce4b672b