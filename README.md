# AMR Knowledge Graph (Paper 8 problem 6)

Antimicrobial-resistance KG. Used for the antibiotic-regimen-selection
optimization in samyama-research paper 8 (problem 6).

## Data sources & licenses

| Source | Location | License | Redistributable |
|---|---|---|---|
| **CARD** (Comprehensive Antibiotic Resistance Database) | `data/card-data.tar.bz2` (4.6 MB) | McMaster academic; **commercial use requires written permission** | **NO** — gitignored. Use locally only. |
| (planned) NCBI Pathogen Detection | TBD | Public domain | yes |
| (planned) WHO priority pathogen list | TBD | WHO (open) | yes |

Per CARD's download README, Samyama (for-profit) cannot redistribute CARD
content. The optimization spec.json published in samyama-research must
either (a) be derived stats only or (b) come from a permissive source.

## Files (local only)
- `data/card-data.tar.bz2` — original CARD bundle
- `data/aro_categories_index.tsv` — 6,403 ARGs × (Drug Class, Resistance Mechanism)
- `data/shortname_antibiotics.tsv` — 78 antibiotics
- `data/shortname_pathogens.tsv` — 97 pathogens
