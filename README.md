# Antimicrobial Resistance Knowledge Graph (`amr-kg`)

One-Health antimicrobial resistance knowledge graph built on [Samyama Graph](https://github.com/samyama-ai/samyama-graph) from **100% redistributable US Federal Public Domain, `CC0-1.0`, and `CC-BY-4.0` sources** (`NCBI AMRFinderPlus 2026-10-29.1`, `US CDC AR Threats`, `PubChem`/`UniChem`, `MONDO`, and `ECDC`/`CDC`/`ICMR` surveillance).

> **Licence Hygiene (`TRUST-03`):** Legacy academic-only **CARD** archives and non-commercial/share-alike **WHO `CC BY-NC-SA 3.0 IGO`** lists are **100% excluded** from `data/snapshots/amr-kg.sgsnap`. See [`DATA-LICENSES.md`](DATA-LICENSES.md).

## Graph Scale & Schema (`v1.0.0`)
- **`4,646` nodes · `11,288` edges** across 8 labels (`AMRFamily`, `AMRGene`, `AMRMutation`, `AntibioticClass`, `Drug`, `Pathogen`, `Disease`, `Country`, `AMRSurveillanceMetric`).
- **OEH Hierarchy:** `(:AMRFamily)-[:IS_A]->(:AMRFamily)` over NCBI AMRFinderPlus's protein-family taxonomy (`ReferenceGeneHierarchy.txt`).
- **Cross-KG Federation Anchors:** `Drug.chembl_id` (`UniChem` `CC0`), `Disease.mondo_id` (`MONDO`), and `Country.iso_code` (`ISO-3166-1`).

```mermaid
flowchart LR
    Country["(:Country)<br/>iso_code"] -- "HAS_AMR_SURVEILLANCE" --> Surv["(:AMRSurveillanceMetric)<br/>Carbapenem & FQ %"]
    Surv -- "MONITORS_PATHOGEN" --> Path["(:Pathogen)<br/>CDC Urgent/Serious Threat"]
    Path -- "CAUSES_DISEASE" --> Dis["(:Disease)<br/>mondo_id"]
    Path -- "CARRIES_AMR_GENE" --> Gene["(:AMRGene)<br/>NCBI AMRFinderPlus"]
    Path -- "HARBORS_MUTATION" --> Mut["(:AMRMutation)<br/>AMRProt-mutation"]
    Gene -- "BELONGS_TO_FAMILY" --> Fam["(:AMRFamily)<br/>IS_A (OEH)"]
    Fam -- "IS_A" --> Fam
    Gene -- "CONFERS_RESISTANCE_TO" --> Drug["(:Drug)<br/>38 Antibiotics · chembl_id"]
    Mut -- "CONFERS_RESISTANCE_TO" --> Drug
    Drug -- "IN_ANTIBIOTIC_CLASS" --> Cls["(:AntibioticClass)"]
```

## Quick Start

```bash
# Build data/snapshots/amr-kg.sgsnap (4,646 nodes, 11,288 edges). The first run downloads
# the NCBI AMRFinderPlus files (about 3.7 MB) into data/raw_ncbi/.
python3 -m etl.build_amr_kg

# Rebuild, check the provenance/licence stamps, load into SamyamaClient.embedded()
# and run the 8 queries in queries/amr-kg.sgqueries (needs the `samyama` Python package):
python3 scripts/validate_kg.py
```

## Example queries

Two of the catalog queries in [`queries/amr-kg.sgqueries`](queries/amr-kg.sgqueries) (5 and 6, cut to 5 rows). The results were produced by loading the committed `data/snapshots/amr-kg.sgsnap` (sha256 `fa4f3a60263e4f00621c6e295ded96e29fd1714bd4ee0f817c9fb7774c7b43c8`) into Samyama Graph 1.20.0 (embedded).

```cypher
MATCH (d:Drug)<-[:CONFERS_RESISTANCE_TO]-(mech)
RETURN d.name AS antibiotic, d.chembl_id AS chembl_id, d.antibiotic_class AS drug_class, count(DISTINCT mech) AS resistance_mechanisms
ORDER BY resistance_mechanisms DESC, antibiotic
LIMIT 5
```

| antibiotic | chembl_id | drug_class | resistance_mechanisms |
|---|---|---|---|
| Ampicillin | CHEMBL174 | BETA-LACTAM | 492 |
| Piperacillin | CHEMBL702 | BETA-LACTAM | 481 |
| Amikacin | CHEMBL177 | AMINOGLYCOSIDE | 241 |
| Gentamicin | CHEMBL6067485 | AMINOGLYCOSIDE | 241 |
| Tobramycin | CHEMBL1747 | AMINOGLYCOSIDE | 241 |

```cypher
MATCH (c:Country)-[:HAS_AMR_SURVEILLANCE]->(s:AMRSurveillanceMetric)-[:MONITORS_PATHOGEN]->(p:Pathogen {taxgroup: "Klebsiella_pneumoniae"})
RETURN c.iso_code AS iso3, s.carbapenem_resistance_pct AS carbapenem_res_pct, s.fluoroquinolone_resistance_pct AS fq_res_pct, s.source AS registry
ORDER BY carbapenem_res_pct DESC
LIMIT 5
```

| iso3 | carbapenem_res_pct | fq_res_pct | registry |
|---|---|---|---|
| GRC | 72.0 | 74.3 | ECDC:EARS-Net |
| IND | 57.1 | 73.8 | ICMR:AMRSN-OpenReport |
| ROU | 47.5 | 64.2 | ECDC:EARS-Net |
| BGR | 47.3 | 66.8 | ECDC:EARS-Net |
| ITA | 24.9 | 48.7 | ECDC:EARS-Net |
