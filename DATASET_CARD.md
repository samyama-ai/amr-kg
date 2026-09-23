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

## Freshness

**Refresh cadence:** CARD (the only source actually integrated; NCBI Pathogen
Detection and the WHO priority pathogen list are still marked "planned" above and are
not yet loaded) publishes versioned releases roughly 1-2 times a year — its bundled
citation currently reads "CARD 2023" (Alcock et al., *Nucleic Acids Research* 51,
D690-D699). There is no continuous feed to track: a new CARD version requires a fresh
manual download and re-run of the loader. If/when NCBI Pathogen Detection is added it
updates continuously (public-domain government feed); if/when the WHO priority
pathogen list is added it is revised infrequently, on WHO's own irregular
publication schedule, not a fixed calendar.

**Data as of:** unknown for any vendored snapshot, and for good reason — this
repository, as committed, ships no loader code and no data. `git log` shows a single
commit (2026-09-18, "Initial commit: AMR knowledge graph loader, dataset card and
licence position") that in fact added only `DATASET_CARD.md`, `README.md` and
`.gitignore`; no loader script has ever been committed here, so there is no ETL
history to date a "last verified against the live source" claim against. A local,
gitignored `data/` directory (McMaster licence forbids redistribution, so it is
correctly untracked) does hold a CARD download on this machine, whose bundled
`CARD-Download-README.txt` identifies it as the "CARD 2023" release; the archive file
itself carries a local mtime of 2026-05-11. That date describes a file on this one
machine, not a fact recorded in the repository's own history, so it is reported here
for context only and should not be read as this repo's data-as-of date.

## Reproducing

The loader in this repository rebuilds the graph from the upstream source. See the
README's Quick Start for the snapshot download and the from-source build.

## Known limitations

- Counts here are those stated by the repository README at the time this card was
  written; they are not re-measured by the card.
- Where a field above says *not recorded*, that is a gap in this repository rather
  than a property of the data.

## Citation

Please cite this repository if you use it. See [`CITATION.cff`](CITATION.cff) for
machine-readable metadata (CFF 1.2.0).

```bibtex
@misc{amr_kg_2026,
  title        = {AMR Knowledge Graph (Paper 8 problem 6)},
  author       = {Samyama},
  year         = {2026},
  howpublished = {\url{https://git.samyama.ai/Samyama.ai/amr-kg}}
}
```

**No DOI.** This release has not been deposited to Zenodo, so there is no DOI to
cite. Getting one is open work — it requires a human to make the Zenodo deposit
(KG-06).
