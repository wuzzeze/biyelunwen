import json
from pathlib import Path

root = Path('/Users/wuziao/PycharmProjects/SAMBA/anthocyanin_f3h_literature')
base = root / 'search_results'
records = json.loads((base / 'enriched_candidates.json').read_text(encoding='utf-8'))

journal_tier = {
    'Nature Communications': 5,
    'Molecular Plant': 5,
    'The Plant Cell': 5,
    'New Phytologist': 5,
    'Plant Biotechnology Journal': 5,
    'Journal of Experimental Botany': 4,
    'Journal of Agricultural and Food Chemistry': 4,
    'Plant Physiology': 4,
    'Plant Journal': 4,
    'Frontiers in Plant Science': 3,
    'Planta': 3,
    'BMC Plant Biology': 3,
    'International Journal of Molecular Sciences': 3,
    'Molecules': 2,
    'Plants': 2,
}

def norm(v):
    return ' '.join(str(v or '').replace('′', "'").replace('’', "'").lower().split())

def year_of(rec):
    y = str(rec.get('year') or rec.get('pubdate') or '')[:4]
    return int(y) if y.isdigit() else 0

def has_any(text, words):
    return any(w in text for w in words)

def journal_score(rec):
    j = rec.get('journal') or rec.get('venue') or ''
    for name, score in journal_tier.items():
        if name.lower() in str(j).lower():
            return score
    return 2

def classify(rec):
    text = norm(' '.join(str(rec.get(k,'')) for k in ['title','abstract','journal','venue','manual_note','query']))
    year = year_of(rec)
    flags = {
        'anthocyanin_or_flavonoid': has_any(text, ['anthocyanin', 'flavonoid', 'flavonol', 'flavanone']),
        'f3h_or_f3h_prime': has_any(text, ["f3'h", 'flavonoid 3', 'flavanone 3', 'hydroxylase', 'cyp75']),
        'substrate_or_metabolite': has_any(text, ['substrate', 'naringenin', 'eriodictyol', 'dihydrokaempferol', 'leucoanthocyanidin', 'metabolite', 'lc-ms', 'hplc', 'up lc']),
        'nicotiana_transient': has_any(text, ['nicotiana', 'tobacco', 'benthamiana', 'transient', 'agroinfiltration', 'agrobacterium']),
        'overexpression': has_any(text, ['overexpression', 'overexpress', 'transgenic', 'expression']),
        'in_vitro_enzyme': has_any(text, ['in vitro', 'enzyme activity', 'enzyme assay', 'prokaryotic expression', 'recombinant protein']),
        'open_pdf': bool(rec.get('oa_pdf')),
    }
    relevance = 1
    if flags['anthocyanin_or_flavonoid']:
        relevance += 1
    if flags['f3h_or_f3h_prime']:
        relevance += 1
    if flags['substrate_or_metabolite']:
        relevance += 1
    if flags['nicotiana_transient'] or flags['in_vitro_enzyme']:
        relevance += 1
    recency = 5 if year >= 2024 else 4 if year >= 2022 else 3 if year >= 2020 else 2 if year >= 2014 else 1
    method = 1 + int(flags['nicotiana_transient']) + int(flags['overexpression']) + int(flags['in_vitro_enzyme']) + int(flags['substrate_or_metabolite'])
    method = min(method, 5)
    impact = journal_score(rec)
    reproducibility = 2 + int(flags['substrate_or_metabolite']) + int(flags['in_vitro_enzyme']) + int(flags['nicotiana_transient'])
    reproducibility = min(reproducibility, 5)
    overall = round(0.30 * relevance + 0.15 * recency + 0.20 * impact + 0.20 * method + 0.15 * reproducibility, 2)
    decision = 'exclude'
    reason = 'low topic/method match'
    if relevance >= 4 and (flags['nicotiana_transient'] or flags['in_vitro_enzyme'] or flags['substrate_or_metabolite']):
        decision = 'include'
        reason = 'matches pathway plus key validation or substrate/enzyme evidence'
    elif relevance >= 3:
        decision = 'maybe'
        reason = 'relevant background or partial method match'
    if rec.get('source') == 'manual_seed':
        decision = 'include'
        reason = rec.get('manual_note') or reason
    return flags, {
        'relevance': relevance,
        'recency': recency,
        'impact': impact,
        'method': method,
        'reproducibility': reproducibility,
        'overall': overall,
        'decision': decision,
        'reason': reason,
    }

screened = []
for rec in records:
    flags, scores = classify(rec)
    item = dict(rec)
    item['year_int'] = year_of(rec)
    item['journal_display'] = rec.get('journal') or rec.get('venue') or ''
    item['flags'] = flags
    item['scores'] = scores
    screened.append(item)

screened.sort(key=lambda r: (r['scores']['decision'] == 'include', r['scores']['overall'], r.get('year_int',0), r.get('initial_relevance_score',0)), reverse=True)
(base / 'screened_candidates.json').write_text(json.dumps(screened, ensure_ascii=False, indent=2), encoding='utf-8')

lines = []
lines.append('| Rank | Decision | Score | Year | Paper | Journal | DOI | Key tags | PDF |')
lines.append('|---:|---|---:|---:|---|---|---|---|---|')
for i, r in enumerate(screened[:30], 1):
    f = r['flags']
    tags = []
    if f['nicotiana_transient']:
        tags.append('烟草/瞬时表达')
    if f['overexpression']:
        tags.append('过表达')
    if f['in_vitro_enzyme']:
        tags.append('体外酶活')
    if f['substrate_or_metabolite']:
        tags.append('底物/代谢物')
    if f['open_pdf']:
        tags.append('OA PDF')
    title = str(r.get('title','')).replace('|',' ')
    journal = str(r.get('journal_display','')).replace('|',' ')
    doi = str(r.get('doi','')).replace('|',' ')
    pdf = 'yes' if r.get('oa_pdf') else ''
    lines.append(f"| {i} | {r['scores']['decision']} | {r['scores']['overall']} | {r.get('year_int') or ''} | {title} | {journal} | {doi} | {', '.join(tags)} | {pdf} |")
(base / 'candidate_table.md').write_text('\n'.join(lines) + '\n', encoding='utf-8')

summary = {
    'total_screened': len(screened),
    'include': sum(1 for r in screened if r['scores']['decision'] == 'include'),
    'maybe': sum(1 for r in screened if r['scores']['decision'] == 'maybe'),
    'exclude': sum(1 for r in screened if r['scores']['decision'] == 'exclude'),
    'with_open_pdf': sum(1 for r in screened if r.get('oa_pdf')),
}
print(json.dumps(summary, ensure_ascii=False, indent=2))
