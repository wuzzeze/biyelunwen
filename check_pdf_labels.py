#!/usr/bin/env python
"""检查 PDF 子图的标签是否正确"""
import os
import sys

# 尝试使用 PyMuPDF (fitz) 读取 PDF 文本
try:
    import fitz
    HAS_PYMUPDF = True
except ImportError:
    HAS_PYMUPDF = False

# 尝试使用 pypdf 读取 PDF 文本
try:
    from pypdf import PdfReader
    HAS_PYPDF = True
except ImportError:
    HAS_PYPDF = False

def check_pdf_with_pymupdf(pdf_path):
    """使用 PyMuPDF 检查 PDF 标签"""
    doc = fitz.open(pdf_path)
    text = ""
    for page in doc:
        text += page.get_text()
    doc.close()
    return text

def check_pdf_with_pypdf(pdf_path):
    """使用 pypdf 检查 PDF 标签"""
    reader = PdfReader(pdf_path)
    text = ""
    for page in reader.pages:
        text += page.extract_text()
    return text

def main():
    if not HAS_PYMUPDF and not HAS_PYPDF:
        print("[ERROR] 需要安装 PyMuPDF 或 pypdf 库")
        print("  安装命令: pip install pymupdf 或 pip install pypdf")
        sys.exit(1)

    pdf_files = [
        '/Users/wuziao/PycharmProjects/SAMBA/SEUThesisLatexTemplate-master/figures/content/Weather_96_CFPT.pdf',
        '/Users/wuziao/PycharmProjects/SAMBA/SEUThesisLatexTemplate-master/figures/content/ETTh2_96_CFPT.pdf',
        '/Users/wuziao/PycharmProjects/SAMBA/SEUThesisLatexTemplate-master/figures/content/Traffic_96_CFPT.pdf',
    ]

    for pdf_path in pdf_files:
        if not os.path.exists(pdf_path):
            print(f"[ERROR] 文件不存在: {pdf_path}")
            continue

        print(f"\n[CHECK] {os.path.basename(pdf_path)}")

        # 优先使用 PyMuPDF
        if HAS_PYMUPDF:
            text = check_pdf_with_pymupdf(pdf_path)
        else:
            text = check_pdf_with_pypdf(pdf_path)

        # 检查是否包含 "CFPT" 标签
        if 'CFPT' in text:
            print(f"  [OK] 包含 'CFPT' 标签")
        else:
            print(f"  [ERROR] 未找到 'CFPT' 标签")
            print(f"  [INFO] PDF 文本内容（前 500 字符）:")
            print(f"  {text[:500]}")

if __name__ == '__main__':
    main()
