import json
import re
import urllib.request
from pathlib import Path

root = Path('/Users/wuziao/PycharmProjects/SAMBA/anthocyanin_f3h_literature')
base = root / 'search_results'
pdf_dir = root / 'pdfs'
pdf_dir.mkdir(parents=True, exist_ok=True)
records = json.loads((base / 'screened_candidates.json').read_text(encoding='utf-8'))

def safe_name(text):
    text = re.sub(r'[^A-Za-z0-9一-龥\-_. ]+', '', str(text or ''))
    text = re.sub(r'\s+', '_', text).strip('_')
    return text[:120] or 'paper'

def first_author(rec):
    authors = rec.get('authors') or []
    if isinstance(authors, list) and authors:
        return str(authors[0]).split()[-1]
    if isinstance(authors, str) and authors:
        return authors.split(',')[0].split()[-1]
    return 'Unknown'

# Hand-checked legal OA PDF fallbacks from PMC / Frontiers pages.
fallback_pdf = {
    '10.1111/pbi.14261': 'https://pmc.ncbi.nlm.nih.gov/articles/PMC11022804/pdf/PBI-22-1238.pdf',
    '10.3389/fpls.2022.959698': 'https://www.frontiersin.org/articles/10.3389/fpls.2022.959698/pdf',
    '10.3389/fpls.2024.1458916': 'https://www.frontiersin.org/articles/10.3389/fpls.2024.1458916/pdf',
}

candidates = []
seen = set()
for rec in records:
    if rec.get('scores', {}).get('decision') != 'include':
        continue
    doi = str(rec.get('doi') or '').lower()
    url = rec.get('oa_pdf') or fallback_pdf.get(doi, '')
    if not url:
        continue
    key = doi or rec.get('title')
    if key in seen:
        continue
    seen.add(key)
    candidates.append((rec, url))

# Prioritize the most relevant open PDFs, cap to avoid bulk downloading.
candidates = candidates[:12]
log = []
headers = {'User-Agent': 'Mozilla/5.0 Aone-Copilot literature search'}
for rec, url in candidates:
    year = rec.get('year_int') or rec.get('year') or str(rec.get('pubdate') or '')[:4] or 'NA'
    filename = f"{year}_{safe_name(first_author(rec))}_{safe_name(rec.get('title'))}.pdf"
    path = pdf_dir / filename
    status = {'title': rec.get('title'), 'doi': rec.get('doi'), 'url': url, 'path': str(path), 'success': False, 'error': ''}
    try:
        req = urllib.request.Request(url, headers=headers)
        with urllib.request.urlopen(req, timeout=45) as resp:
            data = resp.read()
        ctype = resp.headers.get('Content-Type', '')
        if len(data) < 1000 or (b'%PDF' not in data[:2048] and 'pdf' not in ctype.lower()):
            status['error'] = f'not_pdf_or_too_small content_type={ctype} bytes={len(data)}'
        else:
            path.write_bytes(data)
            status['success'] = True
            status['bytes'] = len(data)
    except Exception as e:
        status['error'] = str(e)
    log.append(status)

(base / 'download_log.json').write_text(json.dumps(log, ensure_ascii=False, indent=2), encoding='utf-8')
print(json.dumps({'attempted': len(log), 'downloaded': sum(1 for x in log if x['success']), 'failed': sum(1 for x in log if not x['success'])}, ensure_ascii=False, indent=2))
