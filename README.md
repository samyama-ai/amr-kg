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
python3 scripts/validate_kg.py
```
