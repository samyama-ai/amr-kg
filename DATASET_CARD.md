---
license: cc-by-4.0
pretty_name: AMR Knowledge Graph (NCBI AMRFinderPlus + CDC AR Threats)
tags:
  - knowledge-graph
  - samyama
  - property-graph
  - antimicrobial-resistance
language:
  - en
---

# Dataset Card for `amr-kg` (`v1.0.0`)

One-Health Antimicrobial Resistance knowledge graph built for Samyama Graph and Large-Scale Federation Run 11 (`4,646` nodes, `11,288` edges, `8/8` verified showcase queries in `queries/amr-kg.sgqueries`).

## Structure (`data/snapshots/amr-kg.sgsnap`)
- **Labels:** `AMRFamily` (`OEH` `IS_A` hierarchy), `AMRGene` (distinct NCBI AMRFinderPlus gene families; kept distinct from human HGNC `:Gene` to prevent cross-species orthologue collisions), `AMRMutation` (chromosomal resistance point-mutation groups), `Drug` (`38` clinical antibiotics with `chembl_id` & `inchikey`), `AntibioticClass`, `Pathogen` (`33` bacterial taxa with US CDC AR Threat tiers), `Disease` (`MONDO` IDs), `Country` (`ISO-3166-1`), `AMRSurveillanceMetric`.
- **Data Version:** Live `NCBI AMRFinderPlus 2026-10-29.1` (`SHA-256` manifest committed in `data/raw_ncbi/manifest_sha256.json`).
- **Provenance & Licensing (`TRUST-03` & `KG-04`):** `100%` of nodes and edges carry `provenance = "public-primary"`, `source`, and `license` (`US-Public-Domain`, `CC0-1.0`, `CC-BY-4.0`, `OGL-UK-3.0`, `GODL-India`). Zero CARD or WHO `CC BY-NC-SA` rows are included.
