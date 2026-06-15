#!/usr/bin/env python3
"""合并两个PDF文件"""

from pypdf import PdfWriter, PdfReader
import os

# 定义输入和输出路径
pdf1 = "xiaoqing_paper/学术论坛-220236131-吴子澳.pdf"
pdf2 = "xiaoqing_paper/论文审核表-吴子澳.pdf"
output_pdf = "xiaoqing_paper/合并后的文档.pdf"

# 检查文件是否存在
if not os.path.exists(pdf1):
    print(f"错误: 文件不存在 - {pdf1}")
    exit(1)
if not os.path.exists(pdf2):
    print(f"错误: 文件不存在 - {pdf2}")
    exit(1)

# 创建PdfWriter对象
writer = PdfWriter()

# 读取并添加第一个PDF的所有页面
print(f"正在处理: {pdf1}")
reader1 = PdfReader(pdf1)
for page in reader1.pages:
    writer.add_page(page)
print(f"  已添加 {len(reader1.pages)} 页")

# 读取并添加第二个PDF的所有页面
print(f"正在处理: {pdf2}")
reader2 = PdfReader(pdf2)
for page in reader2.pages:
    writer.add_page(page)
print(f"  已添加 {len(reader2.pages)} 页")

# 写入合并后的PDF
with open(output_pdf, "wb") as output_file:
    writer.write(output_file)

print(f"\n合并完成！")
print(f"输出文件: {output_pdf}")
print(f"总页数: {len(reader1.pages) + len(reader2.pages)}")
