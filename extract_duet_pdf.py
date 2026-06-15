import pdfplumber
import re

pdf_path = "papers/DUET.pdf"

print("=" * 80)
print("开始提取 DUET.pdf 文本内容")
print("=" * 80)

with pdfplumber.open(pdf_path) as pdf:
    full_text = ""
    for i, page in enumerate(pdf.pages):
        text = page.extract_text()
        if text:
            full_text += text + "\n\n"
        print(f"已处理第 {i+1}/{len(pdf.pages)} 页")

# 保存到临时文件
with open("tmp_DUET.txt", "w", encoding="utf-8") as f:
    f.write(full_text)

print("\n" + "=" * 80)
print("提取完成！文本已保存到 tmp_DUET.txt")
print("=" * 80)

# 提取关键信息
print("\n" + "=" * 80)
print("关键信息提取")
print("=" * 80)

# 提取标题和作者
title_match = re.search(r'^(.+)$', full_text, re.MULTILINE)
if title_match:
    print(f"\n论文标题: {title_match.group(1)}")

# 提取摘要
abstract_match = re.search(r'Abstract\s+(.*?)(?=\n\s*\n|\nKeywords|\n1\. Introduction)', full_text, re.DOTALL | re.IGNORECASE)
if abstract_match:
    print(f"\n摘要:\n{abstract_match.group(1).strip()}")

# 提取关键词
keywords_match = re.search(r'Keywords?:\s*(.*?)(?=\n\s*\n|\n1\. Introduction)', full_text, re.DOTALL | re.IGNORECASE)
if keywords_match:
    print(f"\n关键词: {keywords_match.group(1).strip()}")

# 提取参考文献
refs_match = re.search(r'References\s+(.*?)(?=Appendix|$)', full_text, re.DOTALL | re.IGNORECASE)
if refs_match:
    refs_text = refs_match.group(1)
    refs = re.findall(r'\[\d+\].*?(?=\n\[|\n\n|$)', refs_text, re.DOTALL)
    print(f"\n找到 {len(refs)} 条参考文献")
    
    # 保存参考文献
    with open("tmp_DUET_refs.txt", "w", encoding="utf-8") as f:
        for i, ref in enumerate(refs, 1):
            f.write(f"[{i}] {ref.strip()}\n\n")
    print("参考文献已保存到 tmp_DUET_refs.txt")
