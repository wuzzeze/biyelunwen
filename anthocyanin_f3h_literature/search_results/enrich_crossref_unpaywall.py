import json
import time
import urllib.parse
import urllib.request
from pathlib import Path

base = Path('/Users/wuziao/PycharmProjects/SAMBA/anthocyanin_f3h_literature/search_results')
email = 'wuziao.wza@alibaba-inc.com'

records = []
for fn in ['pubmed_pmc_candidates.json', 'semantic_openalex_candidates.json']:
    p = base / fn
    if p.exists():
        records.extend(json.loads(p.read_text(encoding='utf-8')))

def norm_title(t):
    return ' '.join((t or '').lower().split())

seen = set()
merged = []
for rec in records:
    key = (rec.get('doi') or rec.get('pmid') or rec.get('pmcid') or norm_title(rec.get('title'))).strip().lower()
    if not key or key in seen:
        continue
    seen.add(key)
    rec.setdefault('oa_pdf', '')
    rec.setdefault('oa_url', '')
    rec.setdefault('crossref_score', '')
    rec.setdefault('crossref_subject', [])
    rec.setdefault('enrichment_notes', [])
    merged.append(rec)

priority_words = [
    'anthocyanin', 'flavonoid', 'hydroxylase', "f3", 'substrate', 'enzyme',
    'naringenin', 'dihydrokaempferol', 'leucoanthocyanidin', 'nicotiana',
    'tobacco', 'transient', 'agroinfiltration', 'overexpression'
]

def relevance(rec):
    text = ' '.join(str(rec.get(k,'')) for k in ['title','abstract','journal','venue']).lower()
    return sum(1 for w in priority_words if w in text)

merged.sort(key=lambda r: (relevance(r), int(str(r.get('citationCount') or r.get('citedByCount') or 0).isdigit() and (r.get('citationCount') or r.get('citedByCount') or 0))), reverse=True)

# enrich top 100 relevant records to avoid excessive public API calls
for idx, rec in enumerate(merged[:100], 1):
    doi = (rec.get('doi') or '').strip()
    title = rec.get('title') or ''

    if not doi and title:
        try:
            params = urllib.parse.urlencode({'query.title': title, 'rows': 1, 'mailto': email})
            url = 'https://api.crossref.org/works?' + params
            req = urllib.request.Request(url, headers={'User-Agent': f'aone-copilot mailto:{email}'})
            with urllib.request.urlopen(req, timeout=30) as r:
                data = json.loads(r.read().decode('utf-8'))
            (base / f'crossref_title_{idx}.json').write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding='utf-8')
            items = data.get('message', {}).get('items', [])
            if items:
                item = items[0]
                if item.get('DOI'):
                    doi = item.get('DOI')
                    rec['doi'] = doi
                    rec['crossref_score'] = item.get('score', '')
                    rec['journal'] = rec.get('journal') or (item.get('container-title') or [''])[0]
                    rec['year'] = rec.get('year') or rec.get('pubdate') or ((item.get('issued', {}).get('date-parts') or [['']])[0][0])
                    rec['crossref_subject'] = item.get('subject', [])
                    rec['enrichment_notes'].append('doi_from_crossref_title')
        except Exception as e:
            rec['enrichment_notes'].append('crossref_failed:' + str(e)[:80])
        time.sleep(0.4)

    doi = (rec.get('doi') or '').strip()
    if doi:
        try:
            url = 'https://api.unpaywall.org/v2/' + urllib.parse.quote(doi) + '?' + urllib.parse.urlencode({'email': email})
            req = urllib.request.Request(url, headers={'User-Agent': f'aone-copilot mailto:{email}'})
            with urllib.request.urlopen(req, timeout=30) as r:
                data = json.loads(r.read().decode('utf-8'))
            safe = ''.join(c if c.isalnum() else '_' for c in doi)[:80]
            (base / f'unpaywall_{safe}.json').write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding='utf-8')
            best = data.get('best_oa_location') or {}
            rec['oa_url'] = best.get('url') or data.get('oa_locations', [{}])[0].get('url', '') if data.get('oa_locations') else best.get('url','')
            rec['oa_pdf'] = best.get('url_for_pdf') or ''
            rec['is_oa_unpaywall'] = data.get('is_oa', '')
            rec['journal_if'] = ''
            rec['enrichment_notes'].append('unpaywall_checked')
        except Exception as e:
            rec['enrichment_notes'].append('unpaywall_failed:' + str(e)[:80])
        time.sleep(0.35)

(base / 'enriched_candidates.json').write_text(json.dumps(merged, ensure_ascii=False, indent=2), encoding='utf-8')
print(json.dumps({'input_records': len(records), 'deduped': len(merged), 'enriched_top': min(100, len(merged)), 'with_doi': sum(1 for r in merged if r.get('doi')), 'with_oa_pdf': sum(1 for r in merged if r.get('oa_pdf'))}, ensure_ascii=False, indent=2))
