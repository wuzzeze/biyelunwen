import pdfplumber
import re
import json

papers = [
    'iTransformer.pdf',
    'TIMEMIXER++.pdf',
    'FreDN.pdf',
    'CFPT.pdf',
    'CoRA.pdf',
    'MMPD.pdf',
    'MoFo.pdf',
    'TQNet.pdf',
    'CaTSG,.pdf',
    'OCE-TS.pdf',
    'Ts-Lif.pdf',
    'MambaSL.pdf',
    'OLinear.pdf',
    'TimePro.pdf',
    'LightGTS.pdf',
    'TimeBase.pdf',
    'DecompNet.pdf',
    'EMAformer.pdf',
    'TokenMerge.pdf',
    'WaveToken-Base.pdf',
    'surveyOnDiffusion.pdf',
    'ChannelNormalization.pdf',
    '2406.07050v1.pdf'
]

def extract_paper_info(pdf_path):
    """Extract title, abstract, and key info from PDF"""
    info = {
        'title': '',
        'abstract': '',
        'introduction': '',
        'method': '',
        'first_3000_chars': ''
    }
    
    try:
        with pdfplumber.open(pdf_path) as pdf:
            # Extract first few pages for title, abstract, and intro
            text = ''
            for i, page in enumerate(pdf.pages[:3]):  # First 3 pages
                page_text = page.extract_text()
                if page_text:
                    text += page_text + '\n'
            
            info['first_3000_chars'] = text[:3000]
            
            # Try to extract title (usually first line or before Abstract)
            lines = text.split('\n')
            for i, line in enumerate(lines[:10]):
                if 'Abstract' in line or 'ABSTRACT' in line:
                    info['title'] = '\n'.join(lines[:i]).strip()
                    break
            
            # Extract Abstract
            abstract_match = re.search(r'Abstract[:\s]*\n(.*?)(?=\n\s*\n|\nIntroduction|\nKeywords|\n\d+\.|$)', text, re.DOTALL | re.IGNORECASE)
            if abstract_match:
                info['abstract'] = abstract_match.group(1).strip()[:1000]
            
            # Extract Introduction first paragraph
            intro_match = re.search(r'Introduction[:\s]*\n(.*?)(?=\n\s*\n|\n\d+\.|$)', text, re.DOTALL | re.IGNORECASE)
            if intro_match:
                info['introduction'] = intro_match.group(1).strip()[:1000]
                
    except Exception as e:
        info['error'] = str(e)
    
    return info

results = {}
for paper in papers:
    path = f'papers/{paper}'
    print(f"Processing {paper}...")
    results[paper] = extract_paper_info(path)

# Save results
with open('papers_summary.json', 'w') as f:
    json.dump(results, f, indent=2)

print("\n=== Summary ===")
for paper, info in results.items():
    print(f"\n{'='*60}")
    print(f"Paper: {paper}")
    print(f"{'='*60}")
    if 'error' in info:
        print(f"Error: {info['error']}")
    else:
        print(f"Title: {info['title'][:200]}")
        print(f"\nAbstract:\n{info['abstract'][:500]}")
        print(f"\nIntro:\n{info['introduction'][:500]}")
