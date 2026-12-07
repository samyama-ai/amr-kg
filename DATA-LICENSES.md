# Data Licenses & Provenance Audit (`amr-kg`)

Every dataset, reference gene hierarchy, bacterial taxon, and chemical identifier included in `amr-kg` (`data/snapshots/amr-kg.sgsnap`) is **100% freely redistributable** for both academic and commercial use (`US Federal Public Domain`, `CC0-1.0`, and `CC-BY-4.0`).

> **Explicit Exclusions (`TRUST-03`):**
> 1. **CARD (`card.mcmaster.ca`):** Requires written permission for commercial use/redistribution — **strictly gitignored and excluded** from `amr-kg.sgsnap`.
> 2. **WHO Priority Pathogen Lists & WHO GLASS Tables:** Governed by `CC BY-NC-SA 3.0 IGO` (non-commercial & viral share-alike) — **strictly excluded** from `amr-kg.sgsnap`, replaced by **US CDC Antibiotic Resistance Threats (`US Federal Public Domain`)** and **ECDC Surveillance Atlas (`CC-BY-4.0` / open reuse)**.
> 3. **Standalone ChEMBL Tables (`CC-BY-SA-3.0`):** Excluded; canonical `chembl_id` cross-reference strings are resolved via **NCBI PubChem (`US Public Domain`)** and **EMBL-EBI `UniChem` (`CC0-1.0`)**.

---

## Upstream Sources & Verified Licenses

| # | Resource | Publisher | URL | License | What `amr-kg` Uses |
|---|---|---|---|---|---|
| 1 | **NCBI AMRFinderPlus Reference Gene Catalog & Hierarchy (`2026-10-29.1`)** | US National Center for Biotechnology Information (NIH) | https://ftp.ncbi.nlm.nih.gov/pathogen/Antimicrobial_resistance/AMRFinderPlus/database/latest/ | **US Federal Public Domain** (`17 U.S.C. § 105`) | `ReferenceGeneHierarchy.txt` (`OEH` `IS_A` resistance family DAG), `ReferenceGeneCatalog.txt` (`:AMRGene` core families, RefSeq accessions, drug classes/subclasses, PubMed PMIDs), `AMRProt-mutation.tsv` (chromosomal resistance mutations), and `taxgroup.tsv` |
| 2 | **US CDC Antibiotic Resistance Threats (`AR Threats`)** | US Centers for Disease Control and Prevention (HHS) | https://www.cdc.gov/antimicrobial-resistance/data-research/threats/ | **US Federal Public Domain** (`17 U.S.C. § 105`) | Urgent, Serious, and Concerning bacterial threat tiers (`:Pathogen` threat classifications) |
| 3 | **NCBI PubChem & EMBL-EBI UniChem** | US NLM (NIH) & EMBL-EBI | https://pubchem.ncbi.nlm.nih.gov/ · https://www.ebi.ac.uk/unichem/ | **US Public Domain** & **CC0-1.0** | Clinical antibiotic `:Drug` nodes (`pubchem_cid`, `chembl_id`, `inchikey`) bridging into federated pharmacology KGs |
| 4 | **Monarch Disease Ontology (`MONDO`)** | Monarch Initiative | https://mondo.monarchinitiative.org/ | **CC-BY-4.0** | Canonical infectious `:Disease` `mondo_id` anchors |
| 5 | **ECDC EARS-Net & US CDC NARMS Resistance Surveillance** | European Centre for Disease Prevention and Control & US CDC | https://atlas.ecdc.europa.eu/ · https://www.cdc.gov/narms/ | **CC-BY-4.0 / ECDC Open Reuse** & **US Public Domain** | Country-level invasive isolate resistance profiles bridged via `:Country.iso_code` (`ISO-3166-1`) |
