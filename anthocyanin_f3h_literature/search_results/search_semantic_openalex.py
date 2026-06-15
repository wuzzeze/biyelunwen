import json
import time
import urllib.parse
import urllib.request
from pathlib import Path

base = Path('/Users/wuziao/PycharmProjects/SAMBA/anthocyanin_f3h_literature/search_results')
queries = [
    "flavonoid 3 hydroxylase anthocyanin substrate enzyme activity",
    "F3'H anthocyanin substrate in vitro enzyme assay plant",
    "Nicotiana benthamiana transient expression anthocyanin biosynthesis",
    "agroinfiltration tobacco transient expression anthocyanin pathway",
    "Tartary buckwheat FtF3'H1 anthocyanin",
    "B-ring hydroxylation anthocyanins flavonoid 3 hydroxylase leucoanthocyanidins",
]

def fetch_json(url, headers=None):
    req = urllib.request.Request(url, headers=headers or {'User-Agent': 'aone-copilot literature search'})
    with urllib.request.urlopen(req, timeout=45) as r:
        return json.loads(r.read().decode('utf-8'))

semantic_records = []
for q in queries:
    safe = ''.join(c if c.isalnum() else '_' for c in q)[:90]
    params = urllib.parse.urlencode({
        'query': q,
        'limit': 20,
        'fields': 'title,authors,year,venue,publicationVenue,abstract,externalIds,citationCount,influentialCitationCount,isOpenAccess,openAccessPdf,url,publicationTypes'
    })
    url = f'https://api.semanticscholar.org/graph/v1/paper/search?{params}'
    try:
        data = fetch_json(url)
        (base / f'semanticscholar_{safe}.json').write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding='utf-8')
        for rec in data.get('data', []) or []:
            ext = rec.get('externalIds') or {}
            semantic_records.append({
                'source': 'SemanticScholar',
                'query': q,
                'title': rec.get('title',''),
                'authors': [a.get('name','') for a in rec.get('authors', [])[:8]],
                'year': rec.get('year',''),
                'venue': rec.get('venue','') or (rec.get('publicationVenue') or {}).get('name',''),
                'doi': ext.get('DOI',''),
                'pmid': ext.get('PubMed',''),
                'pmcid': ext.get('PubMedCentral',''),
                'citationCount': rec.get('citationCount',''),
                'influentialCitationCount': rec.get('influentialCitationCount',''),
                'isOpenAccess': rec.get('isOpenAccess',''),
                'pdf': (rec.get('openAccessPdf') or {}).get('url',''),
                'url': rec.get('url',''),
                'abstract': rec.get('abstract',''),
                'publicationTypes': rec.get('publicationTypes', [])
            })
    except Exception as e:
        (base / f'semanticscholar_{safe}.error.txt').write_text(str(e), encoding='utf-8')
    time.sleep(1.2)

openalex_records = []
for q in queries:
    safe = ''.join(c if c.isalnum() else '_' for c in q)[:90]
    params = urllib.parse.urlencode({
        'search': q,
        'per-page': 25,
        'sort': 'relevance_score:desc',
        'mailto': 'wuziao.wza@alibaba-inc.com'
    })
    url = f'https://api.openalex.org/works?{params}'
    try:
        data = fetch_json(url)
        (base / f'openalex_{safe}.json').write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding='utf-8')
        for rec in data.get('results', []) or []:
            doi = (rec.get('doi') or '').replace('https://doi.org/', '')
            openalex_records.append({
                'source': 'OpenAlex',
                'query': q,
                'title': rec.get('display_name',''),
                'authors': [a.get('author',{}).get('display_name','') for a in rec.get('authorships', [])[:8]],
                'year': rec.get('publication_year',''),
                'venue': (rec.get('primary_location') or {}).get('source',{}).get('display_name',''),
                'doi': doi,
                'pmid': '',
                'pmcid': '',
                'citationCount': rec.get('cited_by_count',''),
                'isOpenAccess': (rec.get('open_access') or {}).get('is_oa',''),
                'pdf': ((rec.get('primary_location') or {}).get('pdf_url') or ''),
                'url': rec.get('id',''),
                'abstract': '',
                'publicationTypes': [rec.get('type','')]
            })
    except Exception as e:
        (base / f'openalex_{safe}.error.txt').write_text(str(e), encoding='utf-8')
    time.sleep(0.4)

seen = set()
merged = []
for rec in semantic_records + openalex_records:
    key = (rec.get('doi') or rec.get('pmid') or rec.get('title','').lower()).strip().lower()
    if not key or key in seen:
        continue
    seen.add(key)
    merged.append(rec)

(base / 'semantic_openalex_candidates.json').write_text(json.dumps(merged, ensure_ascii=False, indent=2), encoding='utf-8')
print(json.dumps({'semantic_records': len(semantic_records), 'openalex_records': len(openalex_records), 'merged': len(merged)}, ensure_ascii=False, indent=2))
