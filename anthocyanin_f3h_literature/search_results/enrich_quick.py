import json
import time
import urllib.parse
import urllib.request
from pathlib import Path

base = Path('/Users/wuziao/PycharmProjects/SAMBA/anthocyanin_f3h_literature/search_results')
email = 'wuziao.wza@alibaba-inc.com'

priority_dois = {
    '10.1111/pbi.14261': 'A transient expression tool box for anthocyanin biosynthesis in Nicotiana benthamiana',
    '10.3389/fpls.2022.959698': "Tartary buckwheat FtF3'H1 as a metabolic branch switch to increase anthocyanin content in transgenic plant",
    '10.1007/s00425-014-2166-3': "The B-ring hydroxylation pattern of anthocyanins can be determined through activity of the flavonoid 3'-hydroxylase on leucoanthocyanidins",
    '10.1021/acs.jafc.4c11168': 'Two AcMYB22 Alleles Differently Regulate Flavonoid Biosynthesis',
    '10.3389/fpls.2024.1458916': 'Engineering Nicotiana benthamiana for chrysoeriol production using synthetic biology',
}

records = []
for fn in ['pubmed_pmc_candidates.json', 'semantic_openalex_candidates.json']:
    p = base / fn
    if p.exists():
        records.extend(json.loads(p.read_text(encoding='utf-8')))

for doi, title in priority_dois.items():
    records.append({'source': 'manual_seed', 'doi': doi, 'title': title})

keywords = [
    'f3\'h', 'flavonoid 3', 'hydroxylase', 'anthocyanin', 'substrate', 'enzyme activity',
    'in vitro', 'leucoanthocyanidin', 'dihydrokaempferol', 'naringenin', 'eriodictyol',
    'nicotiana', 'tobacco', 'transient', 'agroinfiltration', 'overexpression',
    'benthamiana', 'branch switch', 'tool box'
]

def norm(s):
    return ' '.join(str(s or '').lower().replace('′', "'").replace('’', "'").split())

def score(rec):
    text = norm(' '.join(str(rec.get(k,'')) for k in ['title','abstract','journal','venue','query']))
    s = sum(2 if k in ["f3'h", 'anthocyanin', 'hydroxylase'] and k in text else 1 for k in keywords if k in text)
    year = rec.get('year') or rec.get('pubdate') or ''
    ys = ''.join(c for c in str(year)[:4] if c.isdigit())
    if ys and int(ys) >= 2020:
        s += 3
    if rec.get('doi') in priority_dois:
        s += 10
    return s

seen = set()
unique = []
for rec in records:
    key = norm(rec.get('doi') or rec.get('pmid') or rec.get('pmcid') or rec.get('title'))
    if not key or key in seen:
        continue
    seen.add(key)
    rec['initial_relevance_score'] = score(rec)
    unique.append(rec)

unique.sort(key=lambda r: (r.get('initial_relevance_score',0), int(r.get('citationCount') or 0) if str(r.get('citationCount') or '').isdigit() else 0), reverse=True)
selected = unique[:60]
# Always ensure manual seeds present
for rec in unique:
    if rec.get('doi') in priority_dois and rec not in selected:
        selected.append(rec)

def fetch_json(url):
    req = urllib.request.Request(url, headers={'User-Agent': f'aone-copilot mailto:{email}'})
    with urllib.request.urlopen(req, timeout=20) as r:
        return json.loads(r.read().decode('utf-8'))

for idx, rec in enumerate(selected, 1):
    doi = (rec.get('doi') or '').strip()
    if doi:
        try:
            up_url = 'https://api.unpaywall.org/v2/' + urllib.parse.quote(doi) + '?' + urllib.parse.urlencode({'email': email})
            data = fetch_json(up_url)
            safe = ''.join(c if c.isalnum() else '_' for c in doi)[:80]
            (base / f'unpaywall_quick_{safe}.json').write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding='utf-8')
            best = data.get('best_oa_location') or {}
            rec['is_oa_unpaywall'] = data.get('is_oa', '')
            rec['oa_pdf'] = best.get('url_for_pdf') or ''
            rec['oa_url'] = best.get('url') or ''
            rec['publisher'] = data.get('publisher', '')
            if not rec.get('journal') and data.get('journal_name'):
                rec['journal'] = data.get('journal_name')
            if not rec.get('year') and data.get('year'):
                rec['year'] = data.get('year')
            time.sleep(0.2)
        except Exception as e:
            rec['unpaywall_error'] = str(e)[:120]
    if doi and (not rec.get('journal') or not rec.get('year')):
        try:
            cr_url = 'https://api.crossref.org/works/' + urllib.parse.quote(doi) + '?' + urllib.parse.urlencode({'mailto': email})
            data = fetch_json(cr_url).get('message', {})
            rec['journal'] = rec.get('journal') or ((data.get('container-title') or [''])[0])
            rec['year'] = rec.get('year') or ((data.get('issued', {}).get('date-parts') or [['']])[0][0])
            rec['type'] = rec.get('type') or data.get('type', '')
            if data.get('title') and not rec.get('title'):
                rec['title'] = data.get('title')[0]
            time.sleep(0.2)
        except Exception as e:
            rec['crossref_error'] = str(e)[:120]

(base / 'enriched_candidates.json').write_text(json.dumps(selected, ensure_ascii=False, indent=2), encoding='utf-8')
print(json.dumps({
    'input_records': len(records),
    'unique_records': len(unique),
    'selected_records': len(selected),
    'with_doi': sum(1 for r in selected if r.get('doi')),
    'with_oa_pdf': sum(1 for r in selected if r.get('oa_pdf')),
    'manual_seed_included': sum(1 for r in selected if r.get('doi') in priority_dois)
}, ensure_ascii=False, indent=2))
