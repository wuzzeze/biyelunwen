import pdfplumber

pdf_path = "papers/SDE.pdf"
output_path = "SDE_full_text.txt"

with pdfplumber.open(pdf_path) as pdf:
    full_text = ""
    for i, page in enumerate(pdf.pages):
        text = page.extract_text()
        if text:
            full_text += f"=== Page {i+1} ===\n"
            full_text += text
            full_text += "\n\n"
    
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(full_text)
    
    print(f"Extracted {len(pdf.pages)} pages to {output_path}")
