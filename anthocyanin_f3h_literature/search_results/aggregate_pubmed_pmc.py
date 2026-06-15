import json
import urllib.parse
import urllib.request
import time
from pathlib import Path

base = Path('/Users/wuziao/PycharmProjects/SAMBA/anthocyanin_f3h_literature/search_results')

pmids = []
for p in base.glob('pubmed_*_ids.json'):
    try:
        data = json.loads(p.read_text(encoding='utf-8'))
        pmids.extend(data.get('esearchresult', {}).get('idlist', []))
    except Exception:
        pass
pmids = sorted(set(pmids))

pubmed_records = []
if pmids:
    for i in range(0, len(pmids), 100):
        chunk = pmids[i:i+100]
        ids = ','.join(chunk)
        url = 'https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esummary.fcgi?' + urllib.parse.urlencode({
            'db': 'pubmed',
            'id': ids,
            'retmode': 'json',
            'tool': 'aone_copilot'
        })
        with urllib.request.urlopen(url, timeout=30) as r:
            data = json.loads(r.read().decode('utf-8'))
        for pmid in chunk:
            rec = data.get('result', {}).get(pmid)
            if not rec:
                continue
            article_ids = rec.get('articleids', []) or []
            doi = ''
            pmcid = ''
            for a in article_ids:
                if a.get('idtype') == 'doi':
                    doi = a.get('value', '')
                if a.get('idtype') == 'pmc':
                    pmcid = a.get('value', '')
            pubmed_records.append({
                'source': 'PubMed',
                'pmid': pmid,
                'pmcid': pmcid,
                'doi': doi,
                'title': rec.get('title', ''),
                'authors': [a.get('name', '') for a in rec.get('authors', [])[:8]],
                'journal': rec.get('fulljournalname') or rec.get('source', ''),
                'pubdate': rec.get('pubdate', ''),
                'url': f'https://pubmed.ncbi.nlm.nih.gov/{pmid}/'
            })
        time.sleep(0.5)

pmc_records = []
for p in base.glob('europepmc_*.json'):
    try:
        data = json.loads(p.read_text(encoding='utf-8'))
    except Exception:
        continue
    for rec in data.get('resultList', {}).get('result', []) or []:
        pmc_records.append({
            'source': 'EuropePMC',
            'pmid': rec.get('pmid', ''),
            'pmcid': rec.get('pmcid', ''),
            'doi': rec.get('doi', ''),
            'title': rec.get('title', ''),
            'authors': rec.get('authorString', ''),
            'journal': rec.get('journalTitle', ''),
            'pubdate': rec.get('firstPublicationDate') or rec.get('journalInfo', {}).get('printPublicationDate', ''),
            'abstract': rec.get('abstractText', ''),
            'isOpenAccess': rec.get('isOpenAccess', ''),
            'citedByCount': rec.get('citedByCount', ''),
            'url': 'https://europepmc.org/article/' + rec.get('source', '') + '/' + rec.get('id', '') if rec.get('source') and rec.get('id') else ''
        })

seen = set()
merged = []
for rec in pubmed_records + pmc_records:
    key = (rec.get('doi') or rec.get('pmid') or rec.get('pmcid') or rec.get('title','').lower()).strip().lower()
    if not key or key in seen:
        continue
    seen.add(key)
    merged.append(rec)

(base / 'pubmed_pmc_candidates.json').write_text(json.dumps(merged, ensure_ascii=False, indent=2), encoding='utf-8')
print(json.dumps({'pubmed_ids': len(pmids), 'pubmed_records': len(pubmed_records), 'europepmc_records': len(pmc_records), 'merged': len(merged)}, ensure_ascii=False, indent=2))
