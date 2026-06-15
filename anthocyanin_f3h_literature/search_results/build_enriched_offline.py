import json
from pathlib import Path

base = Path('/Users/wuziao/PycharmProjects/SAMBA/anthocyanin_f3h_literature/search_results')
manual = [
    {
        'source': 'manual_seed',
        'doi': '10.1111/pbi.14261',
        'pmcid': 'PMC11022804',
        'title': 'A transient expression tool box for anthocyanin biosynthesis in Nicotiana benthamiana',
        'journal': 'Plant Biotechnology Journal',
        'year': 2024,
        'url': 'https://pmc.ncbi.nlm.nih.gov/articles/PMC11022804/',
        'oa_pdf': 'https://pmc.ncbi.nlm.nih.gov/articles/PMC11022804/pdf/PBI-22-1238.pdf',
        'manual_note': 'Directly matches Nicotiana benthamiana transient expression toolbox.'
    },
    {
        'source': 'manual_seed',
        'doi': '10.3389/fpls.2022.959698',
        'pmid': '36092410',
        'title': "Tartary buckwheat FtF3'H1 as a metabolic branch switch to increase anthocyanin content in transgenic plant",
        'journal': 'Frontiers in Plant Science',
        'year': 2022,
        'url': 'https://www.frontiersin.org/articles/10.3389/fpls.2022.959698/full',
        'oa_pdf': 'https://www.frontiersin.org/articles/10.3389/fpls.2022.959698/pdf',
        'manual_note': "Directly matches F3'H functional validation and anthocyanin accumulation."
    },
    {
        'source': 'manual_seed',
        'doi': '10.1007/s00425-014-2166-3',
        'pmid': '25269395',
        'title': "The B-ring hydroxylation pattern of anthocyanins can be determined through activity of the flavonoid 3'-hydroxylase on leucoanthocyanidins",
        'journal': 'Planta',
        'year': 2014,
        'url': 'https://pubmed.ncbi.nlm.nih.gov/25269395/',
        'manual_note': "Classic mechanistic F3'H substrate/enzyme activity paper."
    },
    {
        'source': 'manual_seed',
        'doi': '10.3389/fpls.2024.1458916',
        'title': 'Engineering Nicotiana benthamiana for chrysoeriol production using synthetic biology approaches',
        'journal': 'Frontiers in Plant Science',
        'year': 2024,
        'url': 'https://www.frontiersin.org/journals/plant-science/articles/10.3389/fpls.2024.1458916/full',
        'oa_pdf': 'https://www.frontiersin.org/articles/10.3389/fpls.2024.1458916/pdf',
        'manual_note': 'Recent Nicotiana benthamiana metabolic engineering reference; useful method comparator.'
    },
    {
        'source': 'manual_seed',
        'doi': '10.1021/acs.jafc.4c11168',
        'title': 'Two AcMYB22 Alleles Differently Regulate Flavonoid Biosynthesis',
        'journal': 'Journal of Agricultural and Food Chemistry',
        'year': 2025,
        'url': 'https://pubs.acs.org/doi/10.1021/acs.jafc.4c11168',
        'manual_note': 'Recent high-quality flavonoid regulation paper; may be paywalled.'
    },
    {
        'source': 'manual_seed',
        'doi': '10.1111/pbi.13397',
        'title': 'Transgenic expression of flavanone 3-hydroxylase redirects flavonoid biosynthesis and alleviates anthracnose susceptibility',
        'journal': 'Plant Biotechnology Journal',
        'year': 2020,
        'manual_note': 'Recent high-impact F3H functional validation reference.'
    }
]

records = []
for fn in ['pubmed_pmc_candidates.json', 'semantic_openalex_candidates.json']:
    p = base / fn
    if p.exists():
        records.extend(json.loads(p.read_text(encoding='utf-8')))
records.extend(manual)

# DOI -> Unpaywall data from any already saved quick calls.
unpaywall = {}
for p in list(base.glob('unpaywall_quick_*.json')) + list(base.glob('unpaywall_*.json')):
    try:
        data = json.loads(p.read_text(encoding='utf-8'))
        doi = (data.get('doi') or '').lower()
        if doi:
            unpaywall[doi] = data
    except Exception:
        pass

keywords = [
    'anthocyanin', 'flavonoid', 'hydroxylase', "f3'h", 'f3h', 'substrate',
    'enzyme activity', 'in vitro', 'leucoanthocyanidin', 'dihydrokaempferol',
    'naringenin', 'eriodictyol', 'nicotiana', 'tobacco', 'benthamiana',
    'transient', 'agroinfiltration', 'overexpression', 'tool box', 'branch switch'
]

def norm(s):
    return ' '.join(str(s or '').replace('′', "'").replace('’', "'").lower().split())

def score(rec):
    text = norm(' '.join(str(rec.get(k,'')) for k in ['title','abstract','journal','venue','manual_note','query']))
    s = 0
    for kw in keywords:
        if kw in text:
            s += 2 if kw in ['anthocyanin', 'hydroxylase', "f3'h", 'nicotiana', 'substrate'] else 1
    year = str(rec.get('year') or rec.get('pubdate') or '')[:4]
    if year.isdigit():
        y = int(year)
        if y >= 2024:
            s += 5
        elif y >= 2020:
            s += 3
        elif y >= 2014:
            s += 1
    if rec.get('source') == 'manual_seed':
        s += 8
    cited = rec.get('citationCount') or rec.get('citedByCount') or 0
    try:
        if int(cited) >= 100:
            s += 2
        elif int(cited) >= 30:
            s += 1
    except Exception:
        pass
    return s

seen = set()
unique = []
for rec in records:
    key = norm(rec.get('doi') or rec.get('pmid') or rec.get('pmcid') or rec.get('title'))
    if not key or key in seen:
        continue
    seen.add(key)
    doi = norm(rec.get('doi')).lower()
    if doi in unpaywall:
        data = unpaywall[doi]
        best = data.get('best_oa_location') or {}
        rec['is_oa_unpaywall'] = data.get('is_oa', '')
        rec['oa_pdf'] = rec.get('oa_pdf') or best.get('url_for_pdf') or ''
        rec['oa_url'] = rec.get('oa_url') or best.get('url') or ''
        rec['publisher'] = data.get('publisher', '')
        rec['journal'] = rec.get('journal') or data.get('journal_name', '')
        rec['year'] = rec.get('year') or data.get('year', '')
    rec['initial_relevance_score'] = score(rec)
    unique.append(rec)

unique.sort(key=lambda r: r.get('initial_relevance_score', 0), reverse=True)
selected = unique[:80]
(base / 'enriched_candidates.json').write_text(json.dumps(selected, ensure_ascii=False, indent=2), encoding='utf-8')
print(json.dumps({
    'input_records': len(records),
    'unique_records': len(unique),
    'selected_records': len(selected),
    'with_doi': sum(1 for r in selected if r.get('doi')),
    'with_oa_pdf': sum(1 for r in selected if r.get('oa_pdf'))
}, ensure_ascii=False, indent=2))
