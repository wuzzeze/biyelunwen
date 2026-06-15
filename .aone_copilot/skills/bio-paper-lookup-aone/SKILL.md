---
name: bio-paper-lookup-aone
description: 生物医学论文检索与定位主入口。Use this skill when the user wants to search, find, look up, retrieve, screen, or download biology/biomedicine papers from PubMed, PMC, bioRxiv, medRxiv, Semantic Scholar, OpenAlex, Crossref, Unpaywall, CORE, arXiv, 星辰学术, or general web sources. Trigger on phrases like “找生物方向论文”, “PubMed搜一下”, “查PMID/PMCID/DOI”, “找open access PDF”, “筛CRISPR论文”, “找近五年生物医学文献”.
---

# Bio Paper Lookup for Aone

## Purpose

Use this skill as the first-choice workflow for biology, biomedical, clinical, genomics, drug-discovery, and life-science paper search tasks in Aone Copilot.

This is an Aone-adapted integration of selected Scientific Agent Skills. It should not rely on Claude-only tool names. Use Aone available tools such as `web_search`, `web_fetch`, `shell`, `mcp_chrome-devtools_*`, and existing Aone paper-search skills where appropriate.

## Best-fit use cases

Use this skill when the user asks to:

- Find papers on a biological or biomedical topic
- Search PubMed, PMC, bioRxiv, medRxiv, Semantic Scholar, OpenAlex, Crossref, Unpaywall, CORE, or arXiv
- Look up a DOI, PMID, PMCID, arXiv ID, or paper title
- Find open access PDFs
- Compare published papers and preprints
- Retrieve metadata for candidate papers before screening
- Build an initial candidate pool for a literature review

## Database selection guide

### Biomedical literature

- **PubMed**: first choice for biomedical citations, abstracts, MeSH terms, clinical and life-science papers.
- **PMC**: first choice for biomedical full text and PMCID/PMID/DOI conversion.
- **bioRxiv**: biology preprints.
- **medRxiv**: clinical and health science preprints.

### Broad scholarly indexes

- **Semantic Scholar**: citation counts, influential-citation context, TLDR, related papers, author profiles.
- **OpenAlex**: broad coverage, concepts, institutions, citation metadata, author/entity disambiguation.
- **Crossref**: DOI metadata and publisher records.

### Open access and full text

- **Unpaywall**: open access status and legal OA PDF links for DOI-bearing papers.
- **CORE**: open access repository full text.
- **PMC**: biomedical full text when PMCID exists.

### Existing Aone local skills/tools

- Use `/Users/wuziao/PycharmProjects/SAMBA/.aone_copilot/skills/paper-search-read-download/SKILL.md` for arXiv and ACM-specific search/download workflows.
- Use `/Users/wuziao/.aone_copilot/skills/tbstars-scholar-paper-search/SKILL.md` for Alibaba 星辰学术 search and download workflows.

## Search strategy

### 1. Clarify the question when needed

If the topic is broad, ask for or infer:

- disease/organism/tissue/cell type
- intervention, target, gene, protein, drug, pathway, or method
- date range, usually “last 5 years” if user asks for recent work
- paper type: review, systematic review, clinical trial, benchmark, preprint, experimental paper
- output size: top 10, top 20, all candidates, or screened shortlist

### 2. Construct biological search queries

Use synonyms and identifiers. For biomedical topics, prefer PubMed-compatible Boolean style:

```text
("CRISPR" OR "Cas9" OR "gene editing") AND ("off-target" OR "off target") AND (human OR clinical OR cell)
```

For disease or clinical questions, consider PICO:

- Population: disease, patient group, species, tissue
- Intervention/exposure: drug, gene editing, biomarker, omics method
- Comparator: control, standard care, alternative method
- Outcome: efficacy, toxicity, survival, diagnostic accuracy

### 3. Query multiple sources when useful

For comprehensive biomedical searches, use at least:

- PubMed for authoritative biomedical indexing
- Semantic Scholar or OpenAlex for citation and related-paper context
- bioRxiv/medRxiv for recent preprints when recency matters
- Unpaywall/PMC for full text or PDF availability

### 4. Return structured results

For each paper, report fields when available:

- title
- authors
- year
- venue/journal/preprint server
- DOI / PMID / PMCID / arXiv ID
- abstract or short summary
- citation count or influence indicator
- source database(s)
- open access / PDF link if found
- relevance note

## Aone execution hints

### API and shell usage

When using public APIs, prefer `shell` with `curl` and save long outputs to local JSON files under a task-specific directory, for example:

```bash
mkdir -p paper_search_results
curl -s "https://pubmed.ncbi.nlm.nih.gov/?term=CRISPR+off-target" > paper_search_results/pubmed_page.html
```

For NCBI E-utilities, set `tool=acopilot` and include an email if the user provides one. Without an API key, keep requests slow and limited.

### Browser usage

Use browser tools for interactive sites, CAPTCHA, or pages where scripted access fails. If a website blocks automation, explain the limitation and ask the user to help with verification instead of repeatedly retrying.

## Output templates

### Initial search result table

```markdown
## Search Scope
- Topic:
- Databases:
- Date range:
- Search strings:

## Candidate Papers
| Rank | Paper | Year | Venue | IDs | Why relevant | OA/PDF |
|---:|---|---:|---|---|---|---|

## Notes
- Missing metadata:
- Recommended next step:
```

### DOI / PMID lookup result

```markdown
## Identifier Lookup
- Input:
- Matched paper:
- DOI:
- PMID:
- PMCID:
- Journal/year:
- Abstract:
- OA/PDF:
- Databases checked:
```

## Quality handoff

After collecting candidate papers, hand off to `bio-literature-screening-aone` for title/abstract/full-text screening, or `bio-research-quality-aone` for quality scoring and ranking.
