#!/usr/bin/env python
"""使用 OCR 检查 PDF 子图的标签是否正确"""
import os
import sys

# 尝试使用 pdf2image 将 PDF 转换为图像
try:
    from pdf2image import convert_from_path
    HAS_PDF2IMAGE = True
except ImportError:
    HAS_PDF2IMAGE = False

# 尝试使用 pytesseract 进行 OCR
try:
    import pytesseract
    HAS_PYTESSERACT = True
except ImportError:
    HAS_PYTESSERACT = False

def check_pdf_with_ocr(pdf_path):
    """使用 OCR 检查 PDF 标签"""
    if not HAS_PDF2IMAGE:
        print("  [ERROR] 需要安装 pdf2image 库")
        print("  安装命令: pip install pdf2image")
        return None
    
    if not HAS_PYTESSERACT:
        print("  [ERROR] 需要安装 pytesseract 库")
        print("  安装命令: pip install pytesseract")
        return None
    
    # 将 PDF 转换为图像
    images = convert_from_path(pdf_path, dpi=150)
    
    # 对第一页进行 OCR
    text = pytesseract.image_to_string(images[0])
    
    return text

def main():
    if not HAS_PDF2IMAGE and not HAS_PYTESSERACT:
        print("[ERROR] 需要安装 pdf2image 和 pytesseract 库")
        print("  安装命令: pip install pdf2image pytesseract")
        print("  还需要安装 tesseract-ocr: brew install tesseract (macOS)")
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

        text = check_pdf_with_ocr(pdf_path)
        
        if text is None:
            continue

        # 检查是否包含 "CFPT" 标签
        if 'CFPT' in text.upper():
            print(f"  [OK] 包含 'CFPT' 标签")
        else:
            print(f"  [WARNING] 未找到 'CFPT' 标签")
            print(f"  [INFO] OCR 识别的文本内容（前 500 字符）:")
            print(f"  {text[:500]}")

if __name__ == '__main__':
    main()
