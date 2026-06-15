from pypdf import PdfWriter, PdfReader

files = [
    "xiaoqing_paper/学术论坛-220236131-吴子澳.pdf",
    "xiaoqing_paper/论文审核表-吴子澳.pdf",
]
output = "xiaoqing_paper/合并-吴子澳.pdf"

writer = PdfWriter()
for f in files:
    reader = PdfReader(f)
    for page in reader.pages:
        writer.add_page(page)

with open(output, "wb") as out:
    writer.write(out)

print(f"合并完成: {output}，共 {len(writer.pages)} 页")
