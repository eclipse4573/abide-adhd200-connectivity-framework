# Resting-state fMRI connectivity: ABIDE I vs ADHD-200

A reproducible pipeline for comparative functional-connectivity analysis and
machine-learning classification of two publicly released resting-state fMRI
cohorts: autistic participants from ABIDE I and participants with ADHD from
ADHD-200.

The pipeline runs in eight stages, from identity and provenance verification
through connectivity construction, connection-level statistics, cross-validated
classification, stability and permutation testing, to an automatically
generated figure and table package. Validation is deliberately the largest part
of it: the cohort is screened for identity, provenance and signal quality
before a single correlation is computed, and the design's own confounding is
measured and reported rather than left out.

## The central limitation, stated first

Every autistic participant comes from ABIDE I and every participant with ADHD
comes from ADHD-200. Diagnosis is therefore perfectly coupled with dataset, and
no analysis of these two releases alone can separate a diagnosis effect from a
dataset effect. The correct description of the task is **an exploratory
between-dataset contrast**, not a diagnostic classifier. The completed run sets
`inferential_claim_supported=False` in its own output, and the reported
statistics, accuracy and permutation p-value do not change that.

This limitation is a property of the available data, not of the implementation.
It is recorded here, in the output, and in every generated figure caption.

## Pipeline

| Stage | Script | Does |
| --- | --- | --- |
| 01 | `01_download_data.py` | Joins phenotype records to scan files by source subject ID, verifies filenames, writes the identity audit and exclusion ledger |
| 02 | `02_prepare_features.py` | Reconstructs each file's derivative provenance, runs signal and atlas QC, computes Pearson and Fisher-z connectivity |
| 03 | `03_statistical_analysis.py` | Two-sided Welch tests on Fisher z across all connections, Cohen's d, 95% intervals, Benjamini–Hochberg FDR |
| 04 | `04_machine_learning.py` | Stratified 5-fold cross-validation; one held-out prediction per participant per model |
| 05 | `05_stability_and_permutation.py` | Selection stability over 100 resampled training sets; 500-run permutation null |
| 07 | `07_model_assessment.py` | Confusion counts and class-specific metrics from the saved predictions |
| 08 | `08_feature_prioritization.py` | Evidence matrix over all connections against thresholds fixed before analysis |
| 06 | `06_make_report.py` | Figures, tables, captions and the final report, built only from saved artifacts |

`main.py` runs them in dependency order (01 → 02 → 03 → 04 → 05 → 07 → 08 → 06).

## Data is not included

ABIDE I and ADHD-200 are redistributable only under their own data use terms,
and run outputs contain per-participant rows. Neither is committed here. Obtain
the data from its sources:

- **ABIDE I preprocessed** (C-PAC, `filt_global`, `rois_cc200` derivatives) via
  the ABIDE Preprocessed Initiative or Nilearn's `fetch_abide_pcp`.
- **ADHD-200** preprocessed derivatives and phenotype manifests via the
  ADHD-200 Preprocessed Initiative / FCP-INDI.

Expected layout once obtained:

```
input/ABIDE_I/ABIDE_pcp/Phenotypic_V1_0b_preprocessed1.csv
input/ABIDE_I/ABIDE_pcp/cpac/filt_global/*_rois_cc200.1D
input/ADHD_200/RawDataBIDS/processed_rois/<site>/<id>_roi_CC200.txt
external/ADHD200/manifests/          # phenotype CSVs, CPAC subject list
external/ADHD200/atlas/              # ADHD200_parcellate_200.nii.gz
external/ADHD200/denoised/           # cached denoised BOLD images
```

Any of these can be relocated with an environment variable; see `config.py`.
The main ones are `ADHD200_ROOT`, `ADHD200_MANIFEST_DIR`, `ADHD200_ATLAS`,
`ADHD200_DENOISED_DIR`, `ABIDE_PHENOTYPE` and `ABIDE_ROI_DIR`. Set them before
running, because they are read at import time.

## Setup

Python 3.11.

```bash
python3.11 -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m pip install pytest
```

## Running

The pipeline runs in two checkpoints. Checkpoint 1 builds an immutable,
identity-verified cohort and its connectivity matrices. Checkpoint 2 runs the
science against one completed Checkpoint 1 directory and nothing else.

```bash
python main.py --checkpoint 1
# -> output/runs/<run-id>/

python main.py --checkpoint 2 --run-dir output/runs/<run-id>
```

A completed run is never edited or partially regenerated. Change an input, a
setting or the source and you start a new run.

## Results from the frozen run

Run `20260928T101357120582Z`. 429 participants (398 ASD, 31 ADHD) passed
identity, provenance and signal QC out of 466 locally available records. 200
verified CC200 parcels yielded 19,900 connections per participant.

**Connection-level statistics** (Fisher z, Welch, Benjamini–Hochberg):

| | Connections |
| --- | ---: |
| Tested | 19,900 |
| Nominal p < 0.05 | 4,944 |
| BH q < 0.05 | 1,396 |
| Undefined tests | 0 |

**Classification** (pooled held-out predictions, one per participant):

| Model | Accuracy | Balanced accuracy | Sensitivity | Specificity | ROC-AUC |
| --- | ---: | ---: | ---: | ---: | ---: |
| Logistic regression (primary) | 0.890 | **0.748** | 0.915 | 0.581 | 0.860 |
| Linear SVM | 0.914 | 0.626 | 0.962 | 0.290 | 0.863 |
| Random forest | 0.932 | 0.532 | 1.000 | 0.065 | 0.825 |

The cohort is 398 against 31, so raw accuracy is the wrong headline. The random
forest reaches the highest accuracy of the three by predicting the majority
class almost everywhere: its specificity is 6.5% and its balanced accuracy is
near chance. Balanced accuracy is the predefined primary metric for that
reason.

**Permutation null** (500 runs, labels reshuffled and the whole
selection-and-model sequence refitted each time):

| | |
| --- | ---: |
| Observed balanced accuracy | 0.7476 |
| Null mean (SD) | 0.5005 (0.0286) |
| Empirical p | 0.0020 |
| Completed / failed | 500 / 0 |

0.0020 is `(0 + 1) / (500 + 1)`, the smallest value attainable with 500
permutations. It says the observed structure exceeded this global-label null.
It does not establish exchangeability across sources, and it does not separate
diagnosis from dataset.

**Candidate connections.** All 19,900 connections were scored in one evidence
matrix against thresholds fixed in `config.py` before the analysis ran: q < 0.05,
fold-selection frequency ≥ 0.80, resampling stability ≥ 0.80, direction
consistency ≥ 0.80. 35 connections met the full intersection and 22 of those
also met the stability threshold. They are candidates for follow-up, not
validated biomarkers. CC200 parcel anatomical names were not available locally,
so numeric parcel IDs are retained rather than invented labels.

## Design decisions worth noting

- **Identity is joined on source subject IDs**, never on row order. An earlier
  version matched phenotype rows to files by sorted position, which silently
  addressed the wrong subject for every ABIDE record. Filenames are
  cross-checked against `FILE_ID`, and a duplicate or orphan file is a hard
  error.
- **Provenance is reconstructed, not assumed.** Each file's route is
  established from checksums, file headers, source manifests, the installed
  Nilearn fetcher definition, the cached C-PAC subject list and the local
  atlas. Files that cannot be traced to a recognised route are excluded rather
  than accepted on the strength of their filename.
- **Atlas padding is caught.** 30 ADHD files came from a 190-label atlas whose
  output had been padded to 200 columns with zeros. Those ten absent parcels
  would have entered the correlation matrix as measured connectivity. They are
  excluded, along with 5 files with constant signals and 2 with unverifiable
  provenance.
- **Undefined correlations stay undefined.** No zero substitution: an
  unmeasurable connection is not the same as an absence of association.
- **No leakage.** Feature selection, imputation and scaling are fitted inside
  each training fold, within the estimator pipeline, never on the full matrix.
- **Thresholds are predefined** in `config.py` and the run records the
  effective settings it actually used.

## Reproducibility

Each run writes to its own immutable directory recording the run ID, effective
configuration, library versions, input and source file hashes, and per-stage
status. Checkpoint 2 verifies the Checkpoint 1 directory before it will start.
Figures, tables and the final report are generated only from saved artifacts,
so no number in the output was transcribed by hand.

`requirements.txt` specifies minimum versions. For an exact environment, pin
with `pip freeze > requirements-lock.txt`.

## Tests

```bash
python -m pytest -q
```

Seven contract tests cover acquisition, feature construction, statistics,
pipeline settings, stability and permutation arithmetic, model assessment and
the report structure.

## Repository layout

```
main.py                            Orchestration, two checkpoints
config.py                          Settings and path resolution
local_validation.py                Identity joins, provenance, QC, connectivity
research_analysis.py               Statistics, models, stability, prioritization
publication_report.py              Figures, tables, captions, final report
run_support.py                     Run directories, hashing, manifests
01..08_*.py                        Stage entry points
provenance/                        Historical acquisition source, retained as evidence
tests/                             Contract tests
documentation.md                   Full methods, module-by-module notes, audit history
examples/                          Aggregate-only outputs from the frozen run
```

`documentation.md` is the detailed record, including the audit that found the
identity defect and the register of issues raised against earlier versions.

## License

Code is released under the MIT License (`LICENSE`). The ABIDE I and ADHD-200
datasets are not covered by it and remain subject to their own terms.
