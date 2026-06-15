---
name: bio-database-lookup-aone
description: 生物医学论文筛选中的背景数据库查询技能。Use this skill when the user asks to look up genes, proteins, variants, diseases, drugs, compounds, pathways, clinical trials, expression datasets, protein interactions, structures, or biological annotations from databases such as NCBI Gene, GEO, SRA, UniProt, STRING, BioGRID, PDB, AlphaFold, Reactome, KEGG, GO, ClinVar, OMIM, GWAS Catalog, Open Targets, ChEMBL, PubChem, DrugBank, BindingDB, or ClinicalTrials.gov.
---

# Bio Database Lookup for Aone

## Purpose

Use this skill to support biological paper search and screening with factual background checks from public biomedical databases.

This skill is an Aone-focused subset of the Scientific Agent Skills database-lookup, biopython, and bioservices capabilities. It emphasizes the databases most useful for biology-related literature triage.

## When to use

Use this skill when the user asks questions like:

- 查这个基因、蛋白、变异、药物、疾病、通路的背景
- 这个靶点有哪些通路或相互作用
- 查 ClinVar / UniProt / KEGG / Reactome / PubChem / ChEMBL
- 查某疾病相关临床试验
- 查某基因表达数据集、GEO 数据集或 TCGA 相关背景
- 判断一篇生物论文中的 biological entity 是否合理

## Database selection guide

### Genes and genomic context

- **NCBI Gene**: gene summary, aliases, genomic location, links to PubMed and other resources.
- **Ensembl**: transcripts, genomic coordinates, orthologs, variants.
- **GEO**: gene expression datasets and experiment series.
- **SRA / ENA**: sequencing run metadata and raw sequencing experiment records.
- **dbSNP / gnomAD**: population variant identifiers and allele frequencies.

### Proteins and structures

- **UniProt**: protein function, sequence, isoforms, domains, organism, reviewed status.
- **PDB / RCSB**: experimental protein structures.
- **AlphaFold DB**: predicted structures.
- **InterPro**: domains and protein families.
- **Human Protein Atlas**: human tissue and cell expression.

### Pathways and interactions

- **Reactome**: curated biological pathways.
- **KEGG**: pathways, genes, compounds, enzymes.
- **Gene Ontology / QuickGO**: function, process, component annotations.
- **STRING**: functional protein association networks.
- **BioGRID**: genetic and protein interactions.

### Disease and clinical context

- **ClinVar**: clinical significance of variants.
- **OMIM**: Mendelian gene-disease relationships.
- **GWAS Catalog**: SNP-trait associations.
- **Open Targets**: target-disease evidence.
- **DisGeNET**: gene-disease associations.
- **ClinicalTrials.gov**: registered clinical trials.
- **cBioPortal / GDC / TCGA**: cancer genomics studies and alterations.

### Drugs and compounds

- **PubChem**: compound identifiers, synonyms, properties, structures.
- **ChEMBL**: bioactivity, targets, assays, IC50/Ki/Kd.
- **DrugBank**: drug pharmacology and target information.
- **BindingDB**: binding affinity data.
- **OpenFDA / DailyMed**: labels, adverse events, regulatory information.

## Workflow

### 1. Identify entity type

Classify the query as one or more of:

- gene
- protein
- variant
- disease
- drug or compound
- pathway
- clinical trial
- dataset
- organism or species

Do not assume human if the organism is unspecified. Ask or state the assumption.

### 2. Select databases

Choose the smallest database set that answers the user’s question. Use multiple databases when cross-validation matters.

Examples:

- Gene background: NCBI Gene + UniProt + Reactome
- Variant clinical interpretation: ClinVar + gnomAD + OMIM
- Drug-target relation: ChEMBL + DrugBank + Open Targets
- Pathway context: Reactome + KEGG + GO
- Clinical trial landscape: ClinicalTrials.gov + PubMed

### 3. Query and preserve evidence

Use Aone tools such as `web_search`, `web_fetch`, `shell` with `curl`, or browser tools.

For long API responses, save raw outputs locally before parsing:

```bash
mkdir -p bio_database_results
curl -s "API_URL" > bio_database_results/source.json
```

Always report:

- database queried
- endpoint or URL when available
- identifier used
- date of lookup if relevant
- uncertainty or missing data

### 4. Summarize for paper screening

Translate database results into paper-screening relevance:

- Does the entity match the paper’s biological context?
- Is the gene/protein/pathway known in this disease or organism?
- Are clinical or experimental claims plausible?
- Are there known variants, interactions, drugs, or trials that affect interpretation?

## Output templates

### Entity background report

```markdown
## Entity Background
- Query:
- Entity type:
- Organism/species assumption:
- Databases checked:

## Key Findings
- 

## Database Evidence
| Database | Identifier | Key result | URL/source |
|---|---|---|---|

## Relevance to Paper Screening
- Supports inclusion because:
- Raises caution because:
- Missing evidence:
```

### Clinical trial lookup

```markdown
## Clinical Trial Landscape
- Disease/condition:
- Intervention/target:
- Registry:

| Trial ID | Phase | Status | Condition | Intervention | Key eligibility | Link |
|---|---|---|---|---|---|---|
```

## Handoff

- Use `bio-paper-lookup-aone` to find papers linked to the entity.
- Use `bio-literature-screening-aone` to apply inclusion/exclusion criteria.
- Use `bio-research-quality-aone` to evaluate evidence quality for papers using this biological entity.
