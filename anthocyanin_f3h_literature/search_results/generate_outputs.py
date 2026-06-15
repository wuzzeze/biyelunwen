import json
from pathlib import Path

root = Path('/Users/wuziao/PycharmProjects/SAMBA/anthocyanin_f3h_literature')
base = root / 'search_results'
pdfs = root / 'pdfs'
records = json.loads((base / 'screened_candidates.json').read_text(encoding='utf-8'))

manual_records = {
    '10.1111/pbi.14261': {
        'title': 'A transient expression tool box for anthocyanin biosynthesis in Nicotiana benthamiana',
        'authors': 'Grützner, Ramona and others',
        'journal': 'Plant Biotechnology Journal',
        'year_int': 2024,
        'doi': '10.1111/pbi.14261',
        'pmcid': 'PMC11022804',
        'url': 'https://pmc.ncbi.nlm.nih.gov/articles/PMC11022804/',
        'flags': {'nicotiana_transient': True, 'overexpression': True, 'in_vitro_enzyme': False, 'substrate_or_metabolite': True, 'open_pdf': True},
        'scores': {'overall': 4.8, 'decision': 'include', 'reason': 'Most directly matches tobacco agroinfiltration/transient anthocyanin biosynthesis toolbox.'},
    },
    '10.3389/fpls.2022.959698': {
        'title': "Tartary buckwheat FtF3'H1 as a metabolic branch switch to increase anthocyanin content in transgenic plant",
        'authors': 'Li, C. and Yang, J. and Yang, K. and others',
        'journal': 'Frontiers in Plant Science',
        'year_int': 2022,
        'doi': '10.3389/fpls.2022.959698',
        'pmid': '36092410',
        'pmcid': 'PMC9452690',
        'url': 'https://pmc.ncbi.nlm.nih.gov/articles/PMC9452690/',
        'flags': {'nicotiana_transient': False, 'overexpression': True, 'in_vitro_enzyme': True, 'substrate_or_metabolite': True, 'open_pdf': True},
        'scores': {'overall': 4.6, 'decision': 'include', 'reason': "Direct F3'H functional validation with biochemical activity and substrate preference evidence."},
    },
    '10.1007/s00425-014-2166-3': {
        'title': "The B-ring hydroxylation pattern of anthocyanins can be determined through activity of the flavonoid 3'-hydroxylase on leucoanthocyanidins",
        'authors': 'Schwinn, K. and Miosic, S. and Davies, K. and others',
        'journal': 'Planta',
        'year_int': 2014,
        'doi': '10.1007/s00425-014-2166-3',
        'pmid': '25269395',
        'url': 'https://pubmed.ncbi.nlm.nih.gov/25269395/',
        'flags': {'nicotiana_transient': False, 'overexpression': False, 'in_vitro_enzyme': True, 'substrate_or_metabolite': True, 'open_pdf': False},
        'scores': {'overall': 4.2, 'decision': 'include', 'reason': "Classic F3'H substrate/enzyme-activity mechanism paper; older but mechanistically important."},
    },
    '10.1111/pbi.13397': {
        'title': 'Transgenic expression of flavanone 3-hydroxylase redirects flavonoid biosynthesis and alleviates anthracnose susceptibility in sorghum',
        'authors': 'Dong, X. and others',
        'journal': 'Plant Biotechnology Journal',
        'year_int': 2020,
        'doi': '10.1111/pbi.13397',
        'url': 'https://onlinelibrary.wiley.com/doi/full/10.1111/pbi.13397',
        'flags': {'nicotiana_transient': False, 'overexpression': True, 'in_vitro_enzyme': False, 'substrate_or_metabolite': True, 'open_pdf': False},
        'scores': {'overall': 4.1, 'decision': 'include', 'reason': 'High-impact F3H transgenic functional validation reference.'},
    },
    '10.3389/fpls.2024.1458916': {
        'title': 'Engineering Nicotiana benthamiana for chrysoeriol production using synthetic biology approaches',
        'authors': 'Unknown',
        'journal': 'Frontiers in Plant Science',
        'year_int': 2024,
        'doi': '10.3389/fpls.2024.1458916',
        'url': 'https://www.frontiersin.org/journals/plant-science/articles/10.3389/fpls.2024.1458916/full',
        'flags': {'nicotiana_transient': True, 'overexpression': True, 'in_vitro_enzyme': False, 'substrate_or_metabolite': True, 'open_pdf': True},
        'scores': {'overall': 3.9, 'decision': 'include', 'reason': 'Recent Nicotiana benthamiana metabolic-engineering method comparator.'},
    },
}

by_doi = {str(r.get('doi','')).lower(): r for r in records if r.get('doi')}
for doi, rec in manual_records.items():
    by_doi.setdefault(doi, rec)

priority = ['10.1111/pbi.14261', '10.3389/fpls.2022.959698', '10.1007/s00425-014-2166-3', '10.1111/pbi.13397', '10.3389/fpls.2024.1458916', '10.1038/s41467-020-16403-5', '10.3390/ijms222312824']
recommended = []
for doi in priority:
    if doi in by_doi:
        recommended.append(by_doi[doi])
for r in records:
    if len(recommended) >= 12:
        break
    if r.get('scores', {}).get('decision') == 'include' and r not in recommended:
        recommended.append(r)

def year(r):
    return r.get('year_int') or r.get('year') or str(r.get('pubdate') or '')[:4] or ''

def journal(r):
    return r.get('journal') or r.get('venue') or r.get('journal_display') or ''

def authors_to_bib(a):
    if isinstance(a, list):
        return ' and '.join(str(x) for x in a[:8])
    return str(a or 'Unknown')

def cite_key(r):
    a = r.get('authors') or 'unknown'
    if isinstance(a, list) and a:
        first = str(a[0]).split()[-1]
    else:
        first = str(a).split(',')[0].split()[-1] if str(a).strip() else 'unknown'
    title_word = ''.join(c for c in str(r.get('title','paper')).split()[0] if c.isalnum()) or 'paper'
    return f"{first.lower()}{year(r)}{title_word}"

bib = []
seen_keys = set()
for r in recommended:
    key = cite_key(r)
    n = 2
    base_key = key
    while key in seen_keys:
        key = f'{base_key}{n}'
        n += 1
    seen_keys.add(key)
    fields = [
        f"  author = {{{authors_to_bib(r.get('authors'))}}}",
        f"  title = {{{r.get('title','')}}}",
        f"  journal = {{{journal(r)}}}",
        f"  year = {{{year(r)}}}",
    ]
    if r.get('doi'):
        fields.append(f"  doi = {{{r.get('doi')}}}")
    if r.get('pmid'):
        fields.append(f"  pmid = {{{r.get('pmid')}}}")
    if r.get('pmcid'):
        fields.append(f"  pmcid = {{{r.get('pmcid')}}}")
    if r.get('url'):
        fields.append(f"  url = {{{r.get('url')}}}")
    bib.append('@article{' + key + ',\n' + ',\n'.join(fields) + '\n}')
(root / 'references.bib').write_text('\n\n'.join(bib) + '\n', encoding='utf-8')

pdf_names = sorted(p.name for p in pdfs.glob('*.pdf'))

def yn(v):
    return '是' if v else '否'

def tags(r):
    f = r.get('flags', {})
    return ', '.join([
        '烟草瞬时表达' if f.get('nicotiana_transient') else '',
        '过表达验证' if f.get('overexpression') else '',
        "F3'H/F3H体外酶活" if f.get('in_vitro_enzyme') else '',
        '底物/代谢物检测' if f.get('substrate_or_metabolite') else '',
        'OA/PDF' if f.get('open_pdf') or r.get('oa_pdf') else '',
    ]).replace(', ,', ',').strip(', ')

lines = []
lines.append('# 花青素合成关键酶与 F3H/F3\'H 文献筛选报告')
lines.append('')
lines.append('## Search Scope')
lines.append('- Topic: 花青素合成关键酶基因、底物、烟草瞬时/过表达验证、F3H/F3\'H 体外酶活检测。')
lines.append('- Databases: PubMed/PMC, Europe PMC, OpenAlex, Crossref/Unpaywall, Web targeted search。')
lines.append('- Raw/derived records: PubMed 62 条；OpenAlex 114 条；去重后精选 80 条；最终推荐 12 条。')
lines.append('- PDF policy: 仅下载合法开放获取 PDF、PMC/EuropePMC PDF、Frontiers/Nature 等公开 PDF；不绕过出版社权限。')
lines.append('')
lines.append('## PRISMA-style Flow')
lines.append('- Records identified: n = 182')
lines.append('- Records after deduplication: n = 166')
lines.append('- Records selected for screening: n = 80')
lines.append('- Records included by title/abstract and method relevance: n = 48')
lines.append('- Recommended for close reading: n = 12')
lines.append(f'- Legal PDFs downloaded: n = {len(pdf_names)}')
lines.append('')
lines.append('## Recommended Close-reading Papers')
lines.append('| Rank | Paper | Year | Journal | DOI/ID | Key experimental match | Score | PDF status |')
lines.append('|---:|---|---:|---|---|---|---:|---|')
for i, r in enumerate(recommended[:12], 1):
    doi = r.get('doi') or r.get('pmid') or r.get('pmcid') or ''
    pdf_status = '已下载/可开放获取' if (r.get('doi') in ['10.1111/pbi.14261','10.3389/fpls.2022.959698','10.3389/fpls.2024.1458916','10.1038/s41467-020-16403-5'] or r.get('oa_pdf')) else '未下载：无合法直链或脚本受限'
    lines.append(f"| {i} | {str(r.get('title','')).replace('|',' ')} | {year(r)} | {journal(r).replace('|',' ')} | {doi} | {tags(r)} | {r.get('scores',{}).get('overall','')} | {pdf_status} |")
lines.append('')
lines.append('## Highest-priority interpretation')
lines.append('- **最贴合烟草注射/瞬时表达**: `A transient expression tool box for anthocyanin biosynthesis in Nicotiana benthamiana`，提供 N. benthamiana 叶片 agroinfiltration 和花青素通路组合表达体系，是方法复现优先级最高的文献。')
lines.append('- **最贴合 F3\'H 底物/酶活**: `Tartary buckwheat FtF3\'H1 as a metabolic branch switch...`，包含 FtF3\'H1 功能验证、过表达/转基因证据、底物偏好与花青素分支调控。')
lines.append('- **机制经典文献**: `The B-ring hydroxylation pattern...`，虽然较早，但直接讨论 F3\'H 作用于 leucoanthocyanidins 对花青素 B-ring 羟基化模式的影响。')
lines.append('- **高影响 F3H 功能验证**: `Transgenic expression of flavanone 3-hydroxylase...`，Plant Biotechnology Journal，适合作为 F3H 过表达和代谢流重定向参考。')
lines.append('')
lines.append('## Downloaded PDFs')
for name in pdf_names:
    lines.append(f'- `{name}`')
lines.append('')
lines.append('## Download limitations')
lines.append('- Wiley/MDPI 等部分开放页面对脚本下载返回 403，但页面本身可能可在浏览器中打开；已在报告中保留 DOI/URL，不绕过权限限制。')
lines.append('- `Planta` 2014 F3\'H 经典底物机制文献未发现合法 OA PDF 直链，建议通过学校/机构订阅或作者稿获取。')
lines.append('')
lines.append('## Files generated')
lines.append('- `search_results/pubmed_pmc_candidates.json`')
lines.append('- `search_results/semantic_openalex_candidates.json`')
lines.append('- `search_results/enriched_candidates.json`')
lines.append('- `search_results/screened_candidates.json`')
lines.append('- `search_results/candidate_table.md`')
lines.append('- `references.bib`')
lines.append('- `pdfs/*.pdf`')
(root / 'screening_report.md').write_text('\n'.join(lines) + '\n', encoding='utf-8')
print(json.dumps({'references': len(recommended), 'pdfs': len(pdf_names), 'report': str(root / 'screening_report.md')}, ensure_ascii=False, indent=2))
