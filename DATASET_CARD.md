---
license: other
pretty_name: AMR Knowledge Graph (Paper 8 problem 6)
tags:
  - knowledge-graph
  - samyama
  - property-graph
  - antimicrobial-resistance
language:
  - en
---

# Dataset Card for `amr-kg`

**Antimicrobial-resistance KG. Used for the antibiotic-regimen-selection**

> Part of the **Samyama** ecosystem. This card describes the dataset; the repository
> holds the loader and source-data specifics.

## Structure

_Not recorded in this repository's README._ Node labels, edge types and per-label
counts should be added here — a dataset card without them cannot be used to decide
whether the data fits a question.

## Provenance and licence

Apache 2.0 covers the loader. The data does **not** all travel with it.

- **CARD** (Comprehensive Antibiotic Resistance Database) — McMaster academic licence;
  commercial use requires written permission and **redistribution is not permitted**.
  Samyama is for-profit, so the archive is gitignored and never published. Run the loader
  against your own CARD download.
- **NCBI Pathogen Detection** (planned) — U.S. government work, public domain.
- **WHO priority pathogen list** (planned) — WHO, open, and see the WHO note below.

**So this repository ships the loader, not the graph**, and any snapshot built from CARD
stays local. WHO material carries CC BY-NC-SA 3.0 IGO, which would make a joined graph
non-commercial and share-alike even without CARD.


## Reproducing

The loader in this repository rebuilds the graph from the upstream source. See the
README's Quick Start for the snapshot download and the from-source build.

## Known limitations

- Counts here are those stated by the repository README at the time this card was
  written; they are not re-measured by the card.
- Where a field above says *not recorded*, that is a gap in this repository rather
  than a property of the data.
