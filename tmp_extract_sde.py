import pdfplumber

pdf_path = "papers/SDE.pdf"

with pdfplumber.open(pdf_path) as pdf:
    for i, page in enumerate(pdf.pages):
        print(f"=== Page {i+1} ===")
        text = page.extract_text()
        if text:
            print(text)
        print("\n")
