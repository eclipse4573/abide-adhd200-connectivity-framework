# Resting-state fMRI connectivity framework: complete project documentation

**Updated:** 28 September 2026. **Scope:** the current local implementation, intended research design, execution, artifacts, validation, limitations and manuscript preparation.

This is the project's single maintained documentation file. It consolidates the previous README, setup guide, manuscript guide, publication audit and issue-register documentation. Scientific data tables, audit evidence and automated tests remain separate because they are project artifacts, not competing documentation.

**Current status:** Checkpoint 1 was revised and completed on 28 September 2026 using local files only. Participant identity is now joined by source ID rather than row order. Independent local evidence recovered a compatible public-derivative cohort of 398 ABIDE-I ASD and 31 ADHD-200 ADHD participants (429 total), all with ordered CC200 parcel IDs 1–200 and passing signal QC. Five ABIDE files failed constant-signal QC, 30 historical locally extracted ADHD files were excluded because their 190-label atlas output had been padded to 200 columns, and two ADHD files had unverifiable provenance. The validated run is `output/runs/20260928T101357120582Z/`. Historical results outside that run remain nonpublishable and must not be mixed with regenerated analyses.

## Checkpoint 1 provenance recovery and measurement validation

Checkpoint 1 performs no downloads. `01_download_data.py` validates local phenotype-to-file identity and `02_prepare_features.py` reconstructs provenance from local source manifests, cached derivative headers, the installed Nilearn ABIDE fetcher definition, the cached ADHD C-PAC subject list, the preserved historical acquisition source, the local atlas and cached denoised images. Missing historical logs do not automatically exclude a derivative; inclusion requires independent evidence for a recognized route, compatible ordered ROI identities and passing signal QC.

The accepted routes are labeled `VERIFIED_PUBLIC_DERIVATIVE` or `VERIFIED_RECONSTRUCTED_LOCAL_DERIVATIVE`. Current data yielded 429 verified public derivatives and no reconstructed local derivative eligible for analysis. Excluded records use `UNVERIFIABLE_PROVENANCE`, `INCOMPATIBLE_ROI_REPRESENTATION` or `FAILED_SIGNAL_QC`.

The following run-specific outputs are the authoritative Checkpoint 1 evidence:

| Output | Purpose |
| --- | --- |
| `provenance_recovery_manifest.csv` | Per-participant source file, derivative route, checksum, preprocessing, atlas, ordered labels, evidence, status and inclusion |
| `roi_identity_mapping.csv` | Common ordered CC200 parcel identities 1–200; anatomical names are unavailable and are not invented |
| `roi_compatibility_report.csv` | Compatibility/status decision for every locally available participant |
| `participant_roi_qc.csv` | Time points, regions, nonfinite, constant and zero-signal checks |
| `provenance_evidence_report.md` | Human-readable reconstruction evidence and limitations |
| `excluded_participants.csv` | Every excluded locally available participant and reason |
| `final_eligible_cohort.csv` | The 429 included participants and traceable source metadata |
| `connectivity.npy` | Pearson correlations from the validated cohort |
| `connectivity_fisher_z.npy` | Fisher-transformed correlations from the same participant/feature order |

Checkpoint 1 derived 19,900 connections from 200 verified common parcels and produced no clipped Fisher pairs. It never replaces undefined correlations with zero. The five constant-signal ABIDE files are excluded before correlation calculation.

The public ABIDE and ADHD derivatives still have different source pipelines and preprocessing strategies. Diagnosis and dataset remain perfectly coupled. Checkpoint 1 establishes traceable identity and compatible measurements; it does not establish uniform preprocessing or diagnosis-specific biology.

Run a new immutable Checkpoint 1 with:

```bash
python main.py --checkpoint 1
```

Each run receives a new directory under `output/runs/`, containing effective configuration, software versions, source/input hashes, stage status and artifacts. Checkpoint 2 requires the exact completed directory:

```bash
python main.py --checkpoint 2 --run-dir output/runs/<run-id>
```

Do not edit a completed run or reuse its matrices after an input, configuration or source-code change. Start a new run instead.

## Checkpoint 2 scientific analysis — completed run

Checkpoint 2 completed against the unchanged Checkpoint 1 run `20260928T101357120582Z`. It regenerated statistics, held-out predictions, stability estimates, the permutation null, feature-evidence integration, figures, tables and the final report from the validated 429-participant matrices. It did not use historical statistics or predictions and did not download or remove participants.

The primary scientific outcome is a transparent evidence matrix for every connection. Classification is complementary exploratory evidence. Diagnosis remains perfectly coupled to dataset, so the findings describe an ABIDE-I ASD versus ADHD-200 ADHD between-dataset contrast and cannot establish diagnosis-specific biology.

### Statistical connectivity results

The primary inferential analysis used Fisher-z correlations, two-sided Welch tests, pointwise 95% mean-difference confidence intervals and Benjamini–Hochberg correction across all 19,900 connections.

| Result | Validated run |
| --- | ---: |
| Participants | 429: 398 ASD, 31 ADHD |
| Verified ROIs / connections | 200 / 19,900 |
| Nominal p < 0.05 | 4,944 |
| BH q < 0.05 | 1,396 |
| Undefined tests | 0 |

The 1,396 FDR results are evidence of differences in the available source-coupled groups. FDR controls multiplicity under its assumptions; it does not correct preprocessing/source differences or make an effect diagnosis-specific. Pearson means are retained for readable reporting, while effect sizes and inference use Fisher z.

### Primary and secondary prediction results

Five-fold shuffled `StratifiedKFold` assigned every eligible participant exactly one held-out prediction per model. Imputation, standardization, top-100 ANOVA selection and fitting occurred inside each training fold. No participant was subsampled. Module 07 read Module 04 predictions instead of refitting models.

| Model | Accuracy | Balanced accuracy | Sensitivity | Specificity | ROC-AUC |
| --- | ---: | ---: | ---: | ---: | ---: |
| Logistic regression — primary | 0.8904 | 0.7476 | 0.9146 | 0.5806 | 0.8595 |
| Linear SVM — secondary | 0.9138 | 0.6263 | 0.9623 | 0.2903 | 0.8625 |
| Random forest — secondary | 0.9324 | 0.5323 | 1.0000 | 0.0645 | 0.8253 |

Primary logistic-regression confusion counts were 364 true ASD, 18 true ADHD, 13 ADHD incorrectly predicted ASD and 34 ASD incorrectly predicted ADHD. Prediction coverage was 429/429. The large sensitivity/specificity imbalance shows why accuracy alone is misleading in this imbalanced cohort. These are internal participant-level cross-validation results, not independent-site or clinical validation.

### Stability, permutation and feature prioritization

All 100 configured training-set stability iterations completed. The feature evidence matrix combines full-cohort statistical evidence, primary-model fold selection, training-resample stability, direction consistency, measurement validity and descriptive site variation. Thresholds were fixed in `config.py`: q < 0.05, fold-selection frequency ≥ 0.80, stability frequency ≥ 0.80 and effect-direction consistency ≥ 0.80.

| Result | Value |
| --- | ---: |
| Features in complete evidence matrix | 19,900 |
| Candidate intersection features | 35 |
| Candidate features also meeting stability threshold | 22 |
| Requested/completed/failed permutations | 500 / 500 / 0 |
| Observed primary balanced accuracy | 0.747609 |
| Null mean / SD | 0.500523 / 0.028557 |
| Empirical p-value | 0.001996 |

The empirical p-value is `(0 + 1) / (500 + 1)`, the smallest attainable corrected value with 500 permutations. It shows that the recorded group-label prediction structure exceeded this implemented global-label null. The run explicitly sets `inferential_claim_supported=False`: global exchangeability across source-qualified sites is not established, and permutation significance does not remove dataset/diagnosis confounding.

The 35 prioritized connections meet the predefined statistical, predictive, direction-consistency and measurement criteria. Twenty-two also meet the resampling stability criterion. They are candidate discriminative connections for follow-up, not validated biomarkers. Parcel anatomical/network names were unavailable locally, so output retains verified CC200 parcel IDs and does not invent labels.

### Publication outputs and source mapping

The completed run stores eight main figures in 300-DPI PNG and vector SVG, six conceptual main tables (with companion site/sex tables), complete supplementary CSV copies, factual captions and a machine-readable results sheet.

| Manuscript evidence | Run output |
| --- | --- |
| Cohort, QC and Methods | `final_eligible_cohort.csv`, `participant_roi_qc.csv`, `provenance_recovery_manifest.csv`, `tables/table1_*` |
| Connectivity Results | `connection_statistics.csv`, `statistical_summary.csv`, `figures/figure2_*`, `tables/table2_*` |
| Candidate connections | `feature_evidence_matrix.csv`, `prioritized_connectivity_features.csv`, `figures/figure3_*`, `figures/figure4_*`, `tables/table3_*` |
| Exploratory prediction | `model_predictions.csv`, `model_assessment_summary.csv`, `validation_audit.csv`, `figures/figure5_*`, `figures/figure6_*`, `tables/table4_*` |
| Stability and null | `feature_stability.csv`, `permutation_scores.csv`, `figures/figure7_*`, `figures/figure8_*`, `tables/table5_*` |
| Confounding and limitations | `confounding_audit.csv`, `site_connectivity_summary.csv`, `tables/table6_*` |
| Consolidated factual result | `final_report.md`, `report_summary.json`, `manuscript_results_data.csv` |

The final paper must foreground cohort/measurement quality, connectivity effects and candidate convergence. It must state that source and diagnosis are coupled, preprocessing differs, parcel anatomical labels are unavailable, global permutation exchangeability is not established, and no clinical, causal, diagnosis-specific or independent-site conclusion is supported.

### Final output layout after cleanup

Obsolete pre-validation result files, the failed Checkpoint 1 run, the dated independent-audit folder, redundant source backups and generated Python/pytest caches were removed after the completed run passed validation. The final publication outputs are contained in:

`output/runs/20260928T101357120582Z/`

`output/source_before_revision_20260928_151233/01_download_data.py` is intentionally retained as the single historical provenance-evidence source referenced and hashed by Checkpoint 1. It documents the exact former ADHD public-derivative path and local zero-padding extraction procedure used to classify the cached files. Removing it would make the final provenance record unverifiable; it is supporting methodological evidence, not an alternative result set.

## Contents

1. [Purpose and scientific boundaries](#purpose-and-scientific-boundaries)
2. [End-to-end flow](#end-to-end-flow)
3. [Files, dependencies and setup](#files-dependencies-and-setup)
4. [Configuration and acquisition settings](#configuration-and-acquisition-settings)
5. [Inputs and data contracts](#inputs-and-data-contracts)
6. [Module-by-module explanation](#module-by-module-explanation)
7. [Output reference](#output-reference)
8. [Scientific concepts and interpretation](#scientific-concepts-and-interpretation)
9. [Current-run findings and blockers](#current-run-findings-and-blockers)
10. [Repair and verification requirements](#repair-and-verification-requirements)
11. [Tests and troubleshooting](#tests-and-troubleshooting)
12. [Writing the paper and IRIS submission](#writing-the-paper-and-iris-submission)
13. [Reproducibility and file retention](#reproducibility-and-file-retention)

## Purpose and scientific boundaries

The intended project is **A Reproducible Resting-State fMRI Framework for Comparative Functional Connectivity Analysis and Machine-Learning Classification of Autism Spectrum Disorder and ADHD**.

It investigates whether regional resting-state functional-connectivity patterns differ between ABIDE I participants with ASD and ADHD-200 participants with ADHD, which connections differ, whether multivariate features predict group membership, and how repeatable those patterns are. Statistical tests, effect sizes, multiple-testing correction, classification, resampling and confounding assessment provide complementary evidence.

The deliverables are a scientifically defensible paper, an IRIS presentation and a reusable research implementation. The intended scope uses real public fMRI only: no EEG, synthetic neuroimaging participants, convenience-sample replacement, arbitrary subject cap, random cohort reduction or class-size equalization. Cohort size must follow verified release availability, diagnosis, predefined eligibility/QC and successful processing. Fixed algorithm seeds are for reproducibility, not cohort subsampling.

The research questions are:

- Which connections differ, with what effect sizes, and which survive FDR correction?
- Can multivariate connectivity discriminate the analyzed groups under the predefined evaluation?
- Which selected connections recur, and how do they overlap with statistical differences?
- Does predictive performance exceed a justified permutation null?
- How do source, site, preprocessing, quality and demographics limit interpretation?

**Central limitation:** ASD comes from ABIDE and ADHD from ADHD-200. In the intended two-group design, diagnosis and dataset identity are perfectly coupled. These records alone cannot identify diagnosis-specific effects independently of dataset identity. Equivalent diagnosis-label and dataset-label classifiers are the same experiment, not independent evidence of confounding. High accuracy, FDR significance and permutation significance do not remove this limitation.

For a corrected run, describe the task as **ABIDE-I ASD versus ADHD-200 ADHD: an exploratory between-dataset contrast**. No clinical diagnostic validity, externally validated biomarker or independent biological specificity is implied. Negative or inconclusive findings are valid outcomes.

## End-to-end flow

```mermaid
flowchart TD
    A[Public releases and phenotype manifests] --> B[01 Acquire/cache data and construct participant manifest]
    B --> C[02 Load ROI signals and calculate connectivity]
    C --> D[03 Connection-level statistics and FDR]
    C --> E[04 Training-fold feature selection and classification]
    C --> F[05 Bootstrap selection stability and permutation testing]
    C --> G[07 Refit models and calculate assessment metrics]
    D --> H[06 Read saved artifacts and generate text/JSON report]
    E --> H
    F --> H
    G --> H
```

`main.py` executes **01 → 02 → 03 → 04 → 05 → 07 → 06** sequentially. Assessment runs before reporting so its outputs exist. The graph shows the conceptual evidence flow; Module 06 currently lists the ML file but reads assessment tables for model information. Module 07 refits models from the feature matrix rather than consuming Module 04 predictions.

The runner creates `input/` and `output/`, launches each module with the same interpreter, sets the working directory to the project root and stops if a subprocess returns nonzero. A zero exit code does not guarantee a complete cohort, valid study design or scientifically correct results. Successful stages can still silently omit records or generate incomplete evidence.

There is no complete dependency-aware checkpoint/resume system. Re-running scripts can overwrite fixed filenames, leaving stale artifacts from other stages. Preserve a run before regenerating it.

## Files, dependencies and setup

### Project layout

```text
project/
  documentation.md                 Single project documentation
  main.py                          Sequential orchestration
  config.py                        Declared settings, only partly consumed
  01_download_data.py               Acquisition, eligibility, manifests
  02_prepare_features.py            ROI signals to connectivity
  03_statistical_analysis.py        Welch tests, effects, FDR
  04_machine_learning.py            Site-based classifier evaluation
  05_stability_and_permutation.py   Selection frequencies and null scores
  07_model_assessment.py            Refit evaluation and metric summaries
  06_make_report.py                 Text and JSON results summaries
  download_adhd_web.py              Optional raw-release synchronization
  requirements.txt                 Scientific Python dependencies
  tests/                           Project-specific automated checks
  input/                           Manifests, cache and acquisition progress
  output/                          Analysis artifacts and audit evidence
```

Some current acquisition inputs also live outside the project in `D:/ADHD200_full_cohort/`. Thus copying this folder alone does not copy every input needed to reproduce the current run. The intended portable design requires project-managed paths or explicitly recorded external dependencies.

### Environment

Use Python 3.11 and a locally created virtual environment. Do not copy `.venv` between computers. The current `requirements.txt` specifies minimum versions, not an exact reproducible lock:

| Dependency | Purpose |
| --- | --- |
| NumPy, pandas | Matrices, CSV tables and participant metadata |
| SciPy, statsmodels | Statistical tests and BH FDR correction |
| scikit-learn | Selection, imputation, scaling, classifiers and validation |
| Nilearn, nibabel | Public-data fetching, neuroimaging files and atlas extraction |
| matplotlib, seaborn | Available plotting dependencies; the complete figure package is not implemented |
| joblib | Available scientific-computing support dependency |

Windows PowerShell:

```powershell
py -3.11 -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m pip install pytest
```

macOS/Linux:

```bash
python3.11 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m pip install pytest
```

Pytest is a development dependency currently absent from `requirements.txt`. AWS CLI is an external prerequisite for the current online ADHD S3 acquisition paths and optional synchronization helper; installing Python requirements does not install it.

### Execution

Run from the project root. Existing blockers must be repaired before generating manuscript findings; these commands describe operation, not readiness certification.

```bash
python main.py
```

Individual stages:

```bash
python 01_download_data.py
python 02_prepare_features.py
python 03_statistical_analysis.py
python 04_machine_learning.py
python 05_stability_and_permutation.py
python 07_model_assessment.py
python 06_make_report.py
```

Standalone stages require their prerequisite files. Some assume `output/` already exists; the runner creates it. Module 06 can generate a partial report if inputs are missing or unreadable, so report existence is not a completion check.

## Configuration and acquisition settings

`Config` declares these intended defaults:

| Setting | Declared value | Effective implementation note |
| --- | --- | --- |
| Primary model | Logistic regression | Implemented, but duplicated across evaluation modules |
| Primary metric | Balanced accuracy | Present in current tables; some console summaries still emphasize AUC |
| Positive / other class | ASD / ADHD | Actual comparison uses `diagnosis == "ASD"`; strict label validation is incomplete |
| Atlas / connectivity | CC200 / correlation | Name alone does not establish common regions |
| Random seed | 42 | Repeated directly in analysis modules |
| Selected features | 100 | Modules use `min(100, number_of_features)` |
| Stability repetitions | 100 | Function default is 100 |
| Permutations | 500 | Module 05 actually requests 100 |
| Input / output | `input` / `output` | Most analysis paths are hardcoded |

Changing `config.py` alone does not reliably change the whole analysis. Reconcile effective settings before freezing an experiment.

### ADHD environment variables

| Variable | Default | Function |
| --- | --- | --- |
| `ADHD200_OFFLINE_ONLY` | `1` | Uses accepted local ROI cache without fetching missing inputs |
| `ADHD200_RAWDATA_DIR` | `D:/ADHD200_full_cohort/RawDataBIDS` | Raw source path / helper destination |
| `ADHD200_MANIFEST_DIR` | `D:/ADHD200_full_cohort/manifests` | Phenotype and source manifests |
| `ADHD200_DENOISED_DIR` | `D:/ADHD200_full_cohort/denoised` | Downloaded denoised BOLD images |
| `ADHD200_ATLAS_DIR` | `D:/ADHD200_full_cohort/atlas` | Local atlas and archive |

To enable acquisition attempts in PowerShell, set `$env:ADHD200_OFFLINE_ONLY = "0"` before running Module 01. This enables attempts; it does not establish release completeness or fix current provenance/representation errors. Do not confuse offline cache completion with maximum eligible cohort acquisition.

## Inputs and data contracts

### Participant manifest

`<run>/participants.csv` is the identity-verified local-data handoff from Stage 01 to Stage 02. Core fields are `subject_id`, `diagnosis`, `dataset`, `roi_path`, `age`, `sex`, `site`, source manifest and ROI checksum; source-specific fields may also be present.

Each row must identify exactly one eligible participant and the correct imaging/ROI file. IDs must be stable, source-qualified where needed, and unique. Preserve source IDs and distinguish unavailable metadata from valid values. Normalize demographic encodings before interpreting distributions. Do not infer identity from row position or matching table lengths.

The intended diagnosis mappings are ABIDE code 1 = ASD and 2 = control; ADHD-200 codes 1/2/3 = ADHD and 0 = control. Ambiguous labels require explicit handling. Controls are not part of the intended primary ASD-versus-ADHD cohort.

### ROI matrices

A time-series matrix has shape **T × R**, with time points in rows and verified regions in columns. Every participant must use the same parcel identities and ordering. Validate orientation, minimum usable time points, finite values, nonconstant signals, missing parcels and acquisition/extraction provenance. An array's dimensions are not sufficient scientific validation.

ABIDE currently uses `input/ABIDE_I/ABIDE_pcp/cpac/filt_global/*.1D`. ADHD currently uses `input/ADHD_200/RawDataBIDS/processed_rois/<site>/<source_id>_roi_CC200.txt`. The requested canonical `input/roi_timeseries/` layout is not implemented across sources.

### Feature matrix alignment

`output/connectivity.npy` is **N × F**, with one participant per row and one connection per column. Row `i` corresponds to row `i` in `participants_processed.csv`; column `j` corresponds to row `j` in `feature_names.csv`. Sorting either CSV independently corrupts this relationship.

For R regions, `F = R(R−1)/2`. Exactly 200 verified regions yield 19,900 connections. Current names such as `ROI_0_ROI_1` use zero-based array indices, not independently verified anatomical labels. Do not invent anatomical/network names from these indices.

## Module-by-module explanation

### `01_download_data.py` — acquire and construct the cohort

**What and why:** acquire real public derivatives and attach diagnosis/site/demographic information so every downstream measurement has an auditable participant identity. Maximum eligible acquisition supports representativeness and prevents arbitrary selection of an easy subset.

**Inputs:** public fetcher/S3 paths, local phenotype manifests, existing ROI files, optional denoised images and a local atlas. The current code targets `s3://fcp-indi/data/Projects/ADHD200`; this documentation describes the code, not a fresh verification of repository availability.

**How ABIDE works:** Nilearn `fetch_abide_pcp` is called with `n_subjects=None`, `pipeline="cpac"`, band-pass filtering and global-signal regression enabled, `derivatives=["rois_cc200"]`, and `quality_checked=True`. It requests preprocessed data rather than implementing raw-fMRI preprocessing. A phenotype table is built, diagnosis eligibility is applied, paths are checked and duplicate subject IDs are removed.

**Current ABIDE defect:** when file counts agree, `make_abide_table()` assigns sorted cache filenames to phenotype rows by position. This breaks identities and must be replaced by an explicit verified join.

**How ADHD works:** discover phenotype CSVs, normalize diagnosis/IDs, deduplicate candidates by site/ID and examine local processed ROI files. Offline mode accepts the valid-looking local subset and records missing inputs. Online mode attempts a CPAC CC200 derivative, with a denoised-image/local-atlas extraction route where applicable. The CPAC path selects a specified nuisance-processing configuration; a matching atlas name does not prove equivalent preprocessing to ABIDE.

The local extraction branch uses `NiftiLabelsMasker` with the atlas, no added standardization and resampling to the data. It expands extracted labels into 200 columns; missing labels become zero columns. The cache validator checks a two-dimensional finite matrix with at least 20 time points and 200 columns, but not constant signals or original lineage. Cache hits record `validated_local_cache`, obscuring the original derivative route.

**Outputs:** participant manifest, acquisition ledger, progress JSON, cohort/site/exclusion/provenance tables and cached files. Existing cache use supports partial reuse but does not provide complete checksum verification, release-wide completeness checks or a robust retry/failure contract.

**Errors and limitations:** acquisition fails if no ADHD input succeeds, but a partial cached cohort can succeed. Eligibility primarily checks diagnosis, path existence and duplicates. Cohort flow is overwritten using retained rows, losing earlier denominators. Exclusion records do not comprehensively capture every failure. These must be repaired before writing the Methods cohort flow or Table 1.

### `02_prepare_features.py` — compute connectivity

**What and why:** represent every participant by the same set of regional associations, allowing feature-wise comparisons and multivariate prediction.

**Inputs:** the active immutable run's `participants.csv` and each checksum-recorded ROI file.

**How:** load NumPy `.npy`/`.npz` or numeric text `.1D`/`.txt`/`.csv`, convert to a numeric array, check dimensionality and finite entries, calculate `np.corrcoef(..., rowvar=False)`, and extract the upper triangle excluding the diagonal. Stack successful vectors and retain corresponding participant rows.

The NIfTI fallback flattens spatial voxels and samples up to 200 voxel signals; this is **not atlas-based CC200 extraction**. It is not used by the saved text-file cohort and must not be described as valid CC200 processing.

**Outputs:** `connectivity.npy`, `participants_processed.csv`, `feature_names.csv`, `feature_quality.csv`, `connectivity_summary.csv`.

**Important behavior:** constant columns produce undefined correlations that the code replaces with zero. That hides absent/invalid measurements. No complete cross-subject ROI identity/order verification exists. `feature_quality.csv` contains pooled feature mean, standard deviation, minimum and maximum; it is not subject-level imaging QC. Exceptions inside processing print a skip message, rather than a durable full exclusion ledger; some schema/path errors occur outside that handling. Inconsistent feature lengths can fail stacking.

**Manuscript role:** establish the common representation and number of participants/features. Do not claim uniform preprocessing, motion correction or verified parcel compatibility unless separately established.

### `03_statistical_analysis.py` — compare connection distributions

**What and why:** quantify connection-level group differences, their magnitude and evidence after accounting for many tests.

**Inputs:** connectivity matrix, processed participants and feature names.

**How:** split rows by `diagnosis == "ASD"`; all other rows enter the comparison group. For each connection, calculate group means, ASD-minus-ADHD difference, pooled-standard-deviation Cohen's d and a two-sided Welch unequal-variance t-test. Apply Benjamini–Hochberg correction over all feature p-values, replacing undefined p-values with 1 for correction. Mark q < 0.05 and sort by q-value and absolute effect.

**Outputs:** `connection_statistics.csv`, `statistical_summary.csv`, `connection_statistics_summary.csv`.

**Implemented scale:** raw Pearson correlations; no Fisher-z transform or age/sex/site/motion covariate adjustment is performed. Cohen's d uses pooled sample variance; zero pooled variance is currently returned as zero effect, which can conceal an undefined or degenerate comparison. Welch testing omits NaNs while descriptive calculations use different handling. Strict labels, sample counts and undefined-statistic flags need explicit checks.

The full table retains all tested features, but does not export every requested field: per-group counts/SDs and the calculated test statistic are absent. Separate FDR-significant and top-effect tables are not generated. Positive d means a larger value in the group labeled ASD, not a diagnosis-specific biological effect.

**Manuscript role:** full statistical supplement, effect-size table and connectivity-difference figure, after input validation. Zero FDR discoveries must remain a valid reportable result.

### `04_machine_learning.py` — exploratory prediction

**What and why:** ask whether combinations of connectivity measurements predict recorded group membership beyond inspecting connections one at a time.

**Inputs:** matrix and processed manifest. ASD is positive class 1; the other group is 0. Missing site labels become `UNKNOWN_SITE`.

**How:** `LeaveOneGroupOut` creates nominal site holdouts. One-class test sites are skipped. On each retained split, fit ANOVA `SelectKBest` on training rows only, keeping up to 100 features, and transform held-out rows. Fit each model on the selected training matrix:

| Model | Fitted steps and settings | Role |
| --- | --- | --- |
| Logistic regression | Median imputation, standard scaling, balanced class weights, max_iter 3000, seed 42, liblinear solver | Predefined primary model |
| Linear SVM | Median imputation, scaling, linear kernel, probability estimates, balanced weights, seed 42 | Secondary comparison |
| Random forest | Median imputation, 300 trees, balanced weights, seed 42, parallel jobs | Secondary comparison |

Selection is training-only but occurs outside the estimator pipeline and before imputation. Consequently, missing values can fail selection before the imputer is reached. No nested hyperparameter tuning is implemented; remaining estimator parameters use library defaults. Training-fold class feasibility needs checks in addition to test-fold feasibility.

**Output:** `machine_learning_results.csv`, containing task/model/site, training/test counts, accuracy, balanced accuracy, F1, ROC-AUC and primary metric. No participant predictions, selected-feature identities, fitted model package or comprehensive split audit are saved.

The module repeats evaluation using ABIDE-versus-ADHD-200 labels. In the intended cohort this exactly duplicates the diagnosis task. Do not count it as an independent experiment. The console's old result-path message is not the actual output destination.

**Manuscript role:** exploratory predictive evidence with explicit population and evaluation coverage, never training accuracy or external clinical validation.

### `05_stability_and_permutation.py` — repeatability and null comparison

**What and why:** determine whether feature selection recurs and whether predictive performance is unusual under a specified label-randomization procedure.

**Inputs:** matrix, processed manifest and feature names.

**Stability method:** seed 42; draw 100 bootstrap samples of N rows with replacement from the whole cohort; skip one-class samples; fit top-100 ANOVA selection; count selections per feature. Frequency divides by successful bootstrap runs, with a denominator fallback of 1 if none succeed. Sampling is an analytical resampling step, not reduction of the original cohort.

This measures whole-cohort selector repeatability. It does not fit repeated training-set predictive models, summarize coefficients/directions or calculate overlap with statistical discoveries. Frequency 1 does not establish a biomarker, particularly if all available features would be selected.

**Permutation method:** evaluate observed labels; shuffle labels globally 100 times with seed 42; refit feature selection, imputation, scaling and balanced LR with lbfgs for each eligible site split. Average site balanced accuracies. When no site is eligible, a two-fold stratified fallback is used. Failed fits may be skipped, NaN null scores removed and failure reasons not exported.

Empirical p-value is `(1 + number_of_null_scores_at_least_observed) / (1 + number_of_valid_null_scores)`. The code avoids a finite p-value for an undefined observed score. Its null interpretation still requires justified exchangeability, stable evaluation definitions and documented coverage: shuffling changes which sites have both classes, and the fallback changes evaluation design.

**Outputs:** `feature_stability.csv`, `permutation_null_scores.csv` (one score per line, no header) and `permutation_summary.csv`. The effective permutation count is 100, despite Config declaring 500. A completed/failed-permutation ledger and predictive stability summary are absent.

**Manuscript role:** internal repeatability and a justified chance-level comparison, not proof that predictive information is diagnostic rather than source-related.

### `07_model_assessment.py` — detailed metrics

**What and why:** present performance in interpretable counts and class-specific measures instead of one accuracy number.

**Inputs:** matrix and processed participants. It does not read Module 04 predictions because those are not exported.

**How:** independently repeat site holdouts, training-only top-100 selection and three model fits. Calculate confusion counts, class supports, accuracy, balanced accuracy, precision, recall/sensitivity, specificity, F1 and AUC where defined. Aggregate by task/model using equal-weight means of site scores and selected standard deviations.

**Outputs:** `model_assessment.csv` and `model_assessment_summary.csv`.

**Limitations:** LR uses its default solver rather than Module 04's liblinear, so the two evaluations are not identical. One-class test sites are skipped; participant coverage and errors are not exported. Precision/recall/F1 use zero-division fallback values; this is not a full missing/undefined-metric audit. Site-score standard deviations are not confidence intervals, and equal-site means differ from metrics pooled over participant predictions.

**Manuscript role:** Table 3 and class-specific error analysis after a single shared prediction/evaluation source is established.

### `06_make_report.py` — consolidate saved outputs

**What and why:** reduce manual copying by deriving a report from saved result tables.

**Inputs:** processed participants, connection statistics, assessment summary, stability table and permutation summary. The module also lists files present in `output/`.

**How:** read available CSVs, assemble selected counts and summaries, and write a human-readable text report plus structured JSON. Missing/unreadable CSVs return no data; some sections say unavailable while others remain empty. File presence and permissive reads do not verify a common run identity or completeness.

**Outputs:** `final_report.txt`, `report_summary.json`.

It does not implement the requested seven publication figures, five formatted tables, complete captions, manuscript results-data sheet or automatic scientific-integrity gates. The current report can repeat invalid upstream labels/counts. It is a generated artifact, not a substitute for this documentation or scientific review.

### Supporting files

`config.py` declares a dataclass of analysis/path defaults; most stages still duplicate values. `main.py` provides subprocess ordering, not scientific validation. `download_adhd_web.py` is optional and not called by the runner: it invokes unsigned AWS S3 synchronization of the RawDataBIDS prefix to the configured raw directory. A completed sync does not itself create compatible ROI derivatives, prove manifest eligibility or validate every release file.

## Output reference

### Identity and provenance outputs inside each immutable run

| Artifact | Content / consumer |
| --- | --- |
| `participants.csv` | Identity-verified locally available analysis candidates used by Module 02 |
| `participant_identity_audit.csv` | Every discovered source record, source-qualified identity and local-file eligibility result |
| `cohort_flow.csv` | Counts by source and eligibility reason |
| `site_summary.csv` | Included local-data counts by source-qualified site and diagnosis |
| `exclusion_log.csv` | Records not locally available or diagnostically eligible at Stage 01 |
| `provenance_recovery_manifest.csv` | Per-file checksum, reconstructed route, processing, atlas, evidence and final inclusion |
| `excluded_participants.csv` | Locally available files excluded by provenance, compatibility or signal QC |
| `final_eligible_cohort.csv` | Checkpoint 1 cohort admitted to connectivity analysis |

All generated audit tables and scientific results now remain inside their immutable directory under `output/runs/`. Stale generated manifests formerly stored at the `input/` root were removed; `input/` now contains source/cache material only.

### Analysis outputs under `output/`

| Artifact | Meaning |
| --- | --- |
| `connectivity.npy` | N × F numeric feature matrix |
| `participants_processed.csv` | Row-aligned successful participants |
| `feature_names.csv` | Column-aligned ROI-index pair names |
| `feature_quality.csv` | Per-feature pooled mean/std/min/max |
| `connectivity_summary.csv` | Dimensions, claimed atlas, measure and scale |
| `connection_statistics.csv` | All connection means, differences, d, p, q and significance |
| `statistical_summary.csv` | Feature and significance counts |
| `connection_statistics_summary.csv` | Counts and effect-size summaries |
| `machine_learning_results.csv` | Module 04 fold/model performance |
| `feature_stability.csv` | Selection counts and frequencies |
| `permutation_null_scores.csv` | Headerless valid null scores |
| `permutation_summary.csv` | Observed score, p, null mean/std and count |
| `model_assessment.csv` | Module 07 fold metrics and confusion counts |
| `model_assessment_summary.csv` | Equal-site aggregate metrics and fold counts |
| `final_report.txt` | Generated textual summary |
| `report_summary.json` | Generated structured summary |

These filenames describe actual implementation. Requested names such as `all_connectivity_statistics.csv`, `model_predictions.csv`, `validation_audit.csv` and `confounding_audit.csv` are not interchangeable aliases for existing files; the full required content is not yet implemented.

### Retained independent audit evidence

The following files in `output/publication_audit_2026-09-27/` are relevant project evidence and were generated independently of the pipeline:

| File | Purpose |
| --- | --- |
| [abide_identity_audit.csv](output/publication_audit_2026-09-27/abide_identity_audit.csv) | Manifest/file IDs and file-linked diagnosis/site checks |
| [adhd_roi_cache_audit.csv](output/publication_audit_2026-09-27/adhd_roi_cache_audit.csv) | Signal shape, constant columns, local source clues and ROI hashes |
| [adhd_candidate_coverage.csv](output/publication_audit_2026-09-27/adhd_candidate_coverage.csv) | Candidate/cache/missing counts by site |
| [site_evaluation_coverage.csv](output/publication_audit_2026-09-27/site_evaluation_coverage.csv) | Nominal site/class composition and evaluation eligibility |
| [evidence_hashes.csv](output/publication_audit_2026-09-27/evidence_hashes.csv) | Snapshot hashes of code and key input/result evidence |

They are not automatically regenerated by `main.py`, do not fix inputs and do not constitute the full requested scientific audit system. Their local paths and hashes refer to the inspected snapshot.

## Scientific concepts and interpretation

An **ROI** is a defined region summarized by a time series. The fMRI **BOLD** signal reflects blood-oxygenation changes associated with neural activity; it is not a direct measurement of neuronal firing. Resting-state analysis studies fluctuations without using a task contrast.

**Pearson correlation** measures linear association between two ROI signals. Functional connectivity here means that association, not proof of a direct anatomical or causal connection. Correlation is undefined for a constant signal. Replacing that undefined value with zero falsely represents it as observed lack of linear association.

**Fisher z** is `atanh(r)`, sometimes used for inference on correlations. If adopted, define clipping at the boundaries and preserve raw r for display. It is not currently used and should not be introduced after seeing results merely to improve significance.

An **effect size** measures magnitude and direction. **Welch's test** compares group means without assuming equal variances. **BH FDR** addresses multiplicity across a defined test family; it cannot correct wrong labels, confounding, biased acquisition or invalid measurements. Nominal p < 0.05 and FDR q < 0.05 are different evidence thresholds.

**Feature selection** reduces thousands of connections to a smaller model input. **Regularization** constrains fitted model complexity. **Leakage** occurs when held-out information influences training, selection or tuning. Fit every learned transformation within the training split. Good fold mechanics do not compensate for wrong participant metadata.

With ASD as the recorded positive class:

| Metric | Definition / meaning |
| --- | --- |
| Sensitivity / recall | TP / (TP + FN): fraction of positives detected |
| Specificity | TN / (TN + FP): fraction of negatives correctly classified |
| Balanced accuracy | (Sensitivity + specificity) / 2 |
| Accuracy | (TP + TN) / all tested participants |
| Precision | TP / (TP + FP): fraction of positive predictions correct |
| F1 | Harmonic mean of precision and recall |
| ROC-AUC | Ranking performance across thresholds; undefined with one observed class |

Balanced accuracy avoids letting the larger class dominate as strongly as ordinary accuracy. An undefined metric should be identified explicitly, not treated as a measured zero. One-class folds can still supply some descriptive counts, but cannot support every binary metric; the current code skips them entirely.

**Bootstrap stability** measures recurrence under resampling. **Permutation testing** compares the observed statistic with a justified label-randomization null and must repeat fitting/selection. Exchangeability means the proposed label rearrangements are appropriate under the null; source/site structure requires scrutiny. Neither method establishes external validity.

**Cross-validation**, **site robustness** and **external validation** are distinct. A fold score is not an independent participant. A standard deviation across sites is not a confidence interval. Diagnosis/source aliasing remains even with technically correct holdouts.

## Current-run findings and blockers

These findings describe the September 27 local audit. No new pipeline run or Python test execution was performed to consolidate documentation on September 28.

### ABIDE identity and diagnosis

All **403 retained ABIDE rows** point to a different subject's filename. Linking those filenames to source phenotype records identifies **188 ASD files and 215 control files**, despite all rows being labeled ASD. All 403 assigned site labels also disagree with the file-linked site. Demographic attribution is therefore unreliable.

Example: manifest ID `50003`, site `PITT`, is assigned `Caltech_0051461_rois_cc200.1D`, which belongs to subject `51461`, site `CALTECH`. Rebuild identity joins and all dependent analyses; changing the comparison title cannot repair this.

### ADHD provenance and quality

All **63 retained files** are labeled `validated_local_cache`, which describes acceptance of a cached file rather than its original processing route.

- 33 have hash-prefixed headers, no constant columns, membership in the cached CPAC subject list and no matching local denoised image found.
- 30 lack that header, have matching local denoised images, are absent from that CPAC list and contain ten all-zero columns.

This is consistent with mixed CPAC/local-extraction origins, but it does not prove original file provenance. Recover source identifiers/hashes and processing records; do not convert these clues into verified source labels.

The local atlas has **190 positive labels**. Missing IDs `2, 5, 11, 25, 34, 68, 82, 95, 126, 191` match the ten zero columns in those 30 files. Of 19,900 connections, **1,945 per affected subject** involve an absent/constant parcel. All 63 files have 200 finite columns and 77–261 time points; these superficial checks do not establish usable shared ROIs.

### Acquisition and evaluation coverage

| ADHD site | Locally discovered candidates | Accepted cache | Missing |
| --- | ---: | ---: | ---: |
| KKI | 22 | 22 | 0 |
| NYU | 123 | 4 | 119 |
| NeuroIMAGE | 25 | 7 | 18 |
| OHSU | 43 | 14 | 29 |
| Peking_1 | 48 | 16 | 32 |
| Total | 261 | 63 | 198 |

Only 24.1% of the locally discovered candidates were retained. This is not the verified full public-release denominator. Saved acquisition status describes an offline subset. No arbitrary download limit should be introduced; complete release discovery and eligible acquisition remain required.

The saved matrix has 466 rows labeled 403 ASD and 63 ADHD. Three of 22 nominal site labels contribute test folds:

| Nominal site | Tested | Recorded ASD | Recorded ADHD | LR balanced accuracy |
| --- | ---: | ---: | ---: | ---: |
| KKI | 34 | 12 | 22 | 0.821970 |
| NYU | 78 | 74 | 4 | 0.432432 |
| OHSU | 26 | 12 | 14 | 1.000000 |
| Total coverage | 138 | 98 | 40 | — |

Thus only **138/466 (29.6%)** receive held-out evaluation; the other 328 can contribute to training. Incorrect ABIDE sites invalidate even the nominal site-holdout interpretation.

### Historical numerical outputs: not paper findings

| Quantity | Saved/derived value |
| --- | ---: |
| Matrix dimensions | 466 × 19,900 |
| Nominal p < 0.05 connections | 12,511 |
| FDR q < 0.05 connections | 11,738 |
| LR mean site balanced accuracy | 0.751467 |
| LR site-score standard deviation | 0.290278 |
| Assessment mean ROC-AUC | 0.746485 |
| Valid null scores in summary | 100 |
| Empirical permutation p | 0.00990099 |
| Features selected at least once | 609 |
| Selection frequency at least 0.80 | 29 |

These values document a flawed run, not disorder-specific differences. Module 04 NYU LR AUC is 0.375 whereas assessment reports 0.368243, reflecting independently fitted implementations. Do not mix their tables as one identical model evaluation.

The truthful existing-run description is **recorded ABIDE-labeled group versus ADHD-200 cache group — invalid subject mapping, audit only**. The corrected future study remains an exploratory between-dataset contrast.

### Detailed results and what they mean

This section was expanded on 28 September 2026 from the existing output CSVs; it is not a new analysis run. The source tables remain the complete numerical record. Results below retain the **recorded labels**, which are known to be incorrect for the ABIDE inputs. They must not be presented as validated ASD-versus-ADHD findings.

#### Cohort and usable evidence

The software processed 466 rows and produced 19,900 connectivity columns. That demonstrates that feature construction completed, not that 466 correctly identified eligible participants were analyzed. The identity audit instead found 188 ASD and 215 control files within the 403 rows labeled ASD. ADHD processing covered 63 of 261 locally discovered candidates, with 198 missing; public-release completeness remains unverified. Thirty ADHD matrices contained padded constant signals.

**Meaning:** cohort selection, labels and the measurement representation are not yet scientifically valid. These problems affect every subsequent result. The immediate outcome is a reproducible record of implementation/data problems requiring correction, rather than an established disorder difference.

#### Connection-level statistics

Source: [connection_statistics.csv](output/connection_statistics.csv), [statistical_summary.csv](output/statistical_summary.csv) and [connection_statistics_summary.csv](output/connection_statistics_summary.csv).

| Result | Value | Meaning within the saved calculation |
| --- | ---: | --- |
| Connections tested | 19,900 | All unique pairs in the 200-column representation |
| Nominal p < 0.05 | 12,511 (62.87%) | Tests below the uncorrected threshold |
| BH q < 0.05 | 11,738 (58.98%) | Connections below the multiple-testing threshold |
| Not below the FDR threshold | 8,162 (41.02%) | No FDR discovery at the chosen threshold; not proof of equivalence |
| Maximum absolute Cohen's d | 2.249872 | Largest calculated standardized between-group difference |
| Mean absolute Cohen's d | 0.577518 | Average magnitude across connections, without preserving direction |

The first three rows in the saved q-value-sorted table are:

| Feature index pair | Recorded ASD mean r | Recorded ADHD mean r | Difference | Cohen's d | BH q |
| --- | ---: | ---: | ---: | ---: | ---: |
| `ROI_33_ROI_73` | 0.220514 | 0.002344 | 0.218170 | 0.971858 | 2.062567e-15 |
| `ROI_33_ROI_140` | 0.336131 | 0.085244 | 0.250887 | 1.163797 | 2.705945e-15 |
| `ROI_94_ROI_168` | 0.295645 | 0.068813 | 0.226832 | 1.027284 | 2.705945e-15 |

**Meaning:** the calculations find widespread differences between the arrays assigned to the two recorded groups. Positive differences mean higher mean correlation in the recorded ASD group. They do not demonstrate ASD-specific connectivity: the labels are wrong, some signals are padded and processing provenance is unresolved. FDR does not address those errors or source confounding. ROI numbers are zero-based column indices, not verified anatomical names; no regional biological interpretation is warranted from these identifiers alone.

#### Model comparison

Source: [model_assessment_summary.csv](output/model_assessment_summary.csv). Values below are **equal-weight means across three nominal site folds**, using only the `ASD_vs_ADHD` rows. The duplicate `ABIDE_vs_ADHD200` rows are not additional experiments. Percentage measures are rounded to two decimals; AUC is on its 0–1 scale.

| Model | Accuracy | Balanced accuracy | Sensitivity | Specificity | Precision | F1 | ROC-AUC |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Logistic regression — primary | 87.15% | 75.15% | 92.72% | 57.58% | 86.27% | 88.67% | 0.7465 |
| Linear SVM — secondary | 85.87% | 74.47% | 91.37% | 57.58% | 86.18% | 87.88% | 0.7490 |
| Random forest — secondary | 88.49% | 75.76% | 100.00% | 51.52% | 83.14% | 89.32% | 0.8409 |

The balanced-accuracy standard deviations across the three site scores are 29.03, 30.14 and 25.03 percentage points, respectively. These describe variation among the saved folds, not confidence intervals or evidence that one model is superior.

**Meaning:** performance depends strongly on which nominal site is tested. High sensitivity with substantially lower specificity indicates preferential success on the recorded positive class. Random forest's slightly higher mean balanced accuracy does not justify replacing the predefined primary model or claiming a significant advantage. Neither these estimates nor the 100% mean sensitivity establish clinical utility. They apply to the incorrectly mapped, partially evaluated run.

#### Primary-model errors and site variation

Source: [model_assessment.csv](output/model_assessment.csv), logistic-regression rows for the recorded diagnosis task.

| Nominal site | TP | TN | FP | FN | Accuracy | Sensitivity | Specificity | ROC-AUC |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| KKI | 11 | 16 | 6 | 1 | 79.41% | 91.67% | 72.73% | 0.8712 |
| NYU | 64 | 0 | 4 | 10 | 82.05% | 86.49% | 0.00% | 0.3682 |
| OHSU | 12 | 14 | 0 | 0 | 100.00% | 100.00% | 100.00% | 1.0000 |
| Sum of confusion counts | 87 | 30 | 10 | 11 | — | — | — | — |

At NYU, 82.05% accuracy coexists with **zero specificity**: all four recorded ADHD test participants were classified as the positive group. This illustrates why ordinary accuracy alone is misleading with unequal class support. Its balanced accuracy is only 43.24%. The perfect OHSU score concerns 26 records, with invalid ABIDE site attribution; it is not evidence of perfect disorder detection or independent-site generalization.

Adding the three disjoint test-fold confusion tables gives 117 correct classifications among 138 tested rows and 21 errors. Calculated from those aggregate counts, pooled accuracy is **84.78%**, sensitivity **88.78%**, specificity **75.00%** and balanced accuracy **81.89%**. These are separately derived descriptive metrics, not the exported equal-site means. Do not substitute the pooled 81.89% for the predefined/report-listed 75.15% without redefining and documenting the estimand. Participant-level prediction files are absent, so this reconstruction relies on exported confusion counts rather than an independent prediction audit.

Only 29.6% of the full matrix has these held-out evaluations. Scores do not characterize untested records, and incorrect site assignments prevent a valid site-robustness claim.

#### Feature-selection stability

Source: [feature_stability.csv](output/feature_stability.csv). The saved analysis used 100 whole-cohort ANOVA-selection bootstraps, selecting 100 connections per successful run.

| Result | Value |
| --- | ---: |
| Features selected at least once | 609 |
| Features with frequency at least 0.80 | 29 |
| Features selected in every run | 5 |

The five 100/100 features are `ROI_4_ROI_21`, `ROI_34_ROI_185`, `ROI_55_ROI_171`, `ROI_43_ROI_107` and `ROI_15_ROI_138`.

**Meaning:** these index pairs repeatedly ranked within the selector's top 100 when the same flawed cohort was resampled. The 0.80 cutoff is a descriptive summary here, not evidence of a prospectively validated biomarker threshold. Repeated selection can reflect systematic source/processing artifacts or mislabels. It is not stability of fitted logistic-regression coefficients, independent replication or a biological interpretation. Statistical/stability overlap and coefficient-direction evidence are not generated by the current pipeline and are not claimed here.

#### Permutation result

Source: [permutation_summary.csv](output/permutation_summary.csv) and [permutation_null_scores.csv](output/permutation_null_scores.csv).

| Result | Value |
| --- | ---: |
| Observed mean site balanced accuracy | 0.751467 |
| Mean valid null score | 0.494480 |
| Null-score standard deviation | 0.040538 |
| Valid null scores | 100 |
| Empirical p-value | 0.00990099 |

The saved p-value is `1/101`, implying that none of the 100 retained null scores reached the observed value under the implemented comparison. It is the smallest possible corrected empirical p-value with 100 valid permutations, not a zero probability and not the probability that the scientific hypothesis is false.

**Meaning:** the recorded-label score exceeded the scores generated by this particular shuffle-and-refit procedure. However, global shuffling changes eligible sites, the implementation can change validation design through its fallback, and failed scores are not fully audited. Alongside the incorrect inputs, these limitations prevent a defensible disorder-specific significance conclusion. Even a repaired valid permutation test would not separate diagnosis from source dataset in this design.

#### Overall outcome and scientific conclusion

The completed computation shows that the saved arrays and recorded labels yield large statistical differences, recurring selected features and apparently strong performance in some nominal folds. It also exposes severe class/site variation and incomplete acquisition/evaluation coverage. **The current evidence does not establish that ASD and ADHD have been reliably distinguished.** Technical input errors invalidate that interpretation before the unavoidable between-dataset confounding limitation is considered.

The defensible present conclusion is that the pipeline generated outputs but failed critical identity, representation, provenance and cohort-completeness checks. Repair those checks, rerun every dependent analysis and then determine whether any findings remain. Until then, use this section as the project's transparent computational outcome and limitations record, not as the paper's final scientific Results.

## Repair and verification requirements

The earlier register contained 71 historical issues. It was a baseline review, not proof that every item remained broken after later edits or that reported changes had passed acceptance tests. Its traceable issue index is consolidated at the end of this file; current implementation descriptions and dated audit findings above take precedence over historical titles.

| Priority / area | Required work | Acceptance evidence |
| --- | --- | --- |
| 1. Identity | Join phenotype and files by verified IDs, never row order | Every retained subject matches its source file; shuffled-order regression test |
| 2. Provenance and ROI | Preserve original derivative lineage; resolve missing parcels and shared atlas order | Per-file lineage/hashes, nonconstant signals and verified common feature identities |
| 3. Complete cohort | Discover selected public releases fully; finish acquisition without arbitrary caps | Candidate denominators, retries/failures, complete stage flow and meaningful incomplete-run status |
| 4. Features/statistics | Durable participant QC, strict labels/alignment, full statistical fields | Shape/mapping/label tests, defined missing-data behavior, FDR reference checks and complete exports |
| 5. Evaluation | One primary evaluator, OOF predictions, selected identities, split/coverage audits | No train/test overlap or participant duplication, training-only transformations, class-feasible metrics |
| 6. Confounding | Correct source-qualified site identities and demographic/provenance summaries | Contingencies and valid optional within-source controls with explicit limitations |
| 7. Stability/null | Training-set predictive stability, overlap, consistent null evaluator | Seeds/counts, coefficients where meaningful, justified permutations and failure ledger |
| 8. Reporting | Seven figures, five main tables, supplementary evidence and results-data sheet | Report/figure/table values reconcile with one final run |
| 9. Engineering | Effective central settings, environment lock, run identity and resumability | Actual test results, hashes, stage status and reproducible release archive |

Do not add ComBat, nested tuning, motion adjustment or independent-validation claims unless actually implemented, justified and tested. Fixed predefined model parameters may be reported honestly. Repairs to application code remain subject to the user's requested approval process; this consolidation does not implement them.

## Tests and troubleshooting

### Relevant tests retained

The seven test files directly exercise this project and are not unrelated temporary files:

| Test file | Main scope |
| --- | --- |
| `test_acquisition_contract.py` | Diagnosis normalization, candidate IDs, cache format, mocked acquisition and audit schema |
| `test_feature_contract.py` | Upper-triangle extraction, file loading and feature summaries |
| `test_statistical_contract.py` | Statistical result summaries |
| `test_pipeline_contract.py` | Declared primary settings, classifier/metric presence and phenotype metadata |
| `test_stability_contract.py` | Selection frequencies and numerical permutation behavior |
| `test_model_assessment_contract.py` | Metrics, evaluation output and summaries |
| `test_report_contract.py` | Structured report section contract |

Run `python -m pytest -q` from the root after installing pytest. The inspected suite contains 20 test functions. No claim that they passed is made here. Cached pytest node IDs are not pass evidence. Existing coverage is insufficient for the discovered identity/atlas problems; notably the cache-format test accepts a constant all-ones matrix, and no test establishes the ABIDE file/phenotype join.

Additional required checks include duplicate/manifest consistency, diagnosis mapping, ROI orientation/order/count, missing/constant signals, FDR reference calculations, leakage/split integrity, one-class handling, permutation arithmetic/design, output schemas and report-number reconciliation. Small numerical fixtures are software tests, not synthetic research participants.

### Common problems

| Symptom | Meaning / action |
| --- | --- |
| Successful run with only a few ADHD inputs | Check offline mode and full candidate ledger; success is not completeness |
| Missing AWS CLI | Online ADHD acquisition/helper needs an external CLI installation |
| Paths fail on another computer | Resolve external D: defaults and absolute paths in manifests |
| Undefined correlation or constant-input warnings | Inspect ROI signals; do not interpret padded/constant parcels as zero connectivity |
| Site folds skipped | Inspect class composition and resulting coverage; do not invent AUC for one-class tests |
| Different metrics across modules | Compare evaluator settings; assessment refits with a different LR solver |
| Config change has no effect | Check hardcoded module settings and document actual effective values |
| Report exists but sections are absent | Inspect source CSVs and stage status; report reads are permissive |
| New run mixes old tables | Preserve/freeze runs and regenerate all affected dependencies together |

## Writing the paper and IRIS submission

The study contribution should combine comparative neuroscience, reproducible methods and honest limits on diagnostic interpretation. A finding that source differences could explain apparent discrimination is scientifically meaningful when supported by valid evidence.

### Manuscript structure

| Section | Content and evidence |
| --- | --- |
| Abstract | Write last: verified cohort, principal findings, primary metric/uncertainty and source limitation |
| Introduction | Research motivation, connectivity concepts, ASD/ADHD question and alternative explanations; cite verified literature |
| Methods | Actual releases, eligibility, provenance, atlas, QC, statistics, models, validation, stability/null and software |
| Results | Cohort → QC/features → statistics → prediction/coverage → stability/overlap → null → confounding |
| Discussion | Interpretation proportional to evidence; acquisition, demographics, preprocessing and validation limitations |
| Conclusion | Supported findings, including negative results, and independent validation needs |
| Supplement | Full tests/statistics, predictions/splits, QC/exclusions, provenance, settings and reproducibility records |

This documentation is a local implementation description, not a literature review. Add verified dataset, atlas and methods references when drafting the paper; do not invent citations or infer uniform preprocessing from a shared derivative name.

### Required figures and tables

| Evidence package | Required source |
| --- | --- |
| Figure 1 / Table 1: cohort flow and demographics | Complete identity-correct candidate-to-processed ledger |
| Figure 2 / Table 2: connection differences and effects | Verified features, all statistics, effect direction and q-values |
| Figure 3: confusion matrix | Shared participant-level held-out predictions |
| Figure 4: ROC, where valid | Held-out scores with both classes and documented aggregation |
| Table 3: model performance | Primary/secondary status, counts, coverage and justified uncertainty |
| Figure 5 / Table 4: stable predictive features | Repeated training fits, mapping, frequencies and statistical overlap |
| Figure 6: observed versus permutation null | Consistent evaluator, observed score, null scores and failure accounting |
| Figure 7 / Table 5: dataset/site audit | Correct metadata, contingencies, provenance, QC and interpretation limits |

Export high-resolution PNG plus vector PDF/SVG where practical, source tables, captions and machine-readable results. The current implementation does not generate this full package. Do not substitute the invalid saved numbers into the manuscript.

### Text that can be used now

> A pre-publication audit identified incorrect ABIDE phenotype-to-file associations, incomplete ADHD acquisition and unresolved ROI provenance and quality. Scientific interpretation of the saved analysis was deferred pending correction and regeneration of dependent outputs.

### Results template for the corrected frozen run

> From [verified release-specific candidate counts], [N_ASD] ABIDE-I ASD and [N_ADHD] ADHD-200 ADHD participants met predefined eligibility and QC criteria. [R] verified common regions yielded [R(R−1)/2] connections. [K] connections met the predefined FDR threshold. Primary logistic-regression performance was [metric] under [evaluation design], covering [n/N] participants with [justified uncertainty or explanation of its absence]. These findings describe an exploratory between-dataset contrast; diagnosis-specific effects cannot be identified independently of source dataset.

Specify whether metrics pool participants or average site scores. Record deviations from the predefined plan. Avoid validated-biomarker, clinical-diagnostic, causal or external-generalization language unsupported by the design.

For IRIS, explain each transformation from public data to evidence, show reproducibility records, demonstrate why accuracy alone is insufficient and discuss plausible alternative explanations. Do not force positive findings.

## Reproducibility and file retention

Before an authoritative analysis, verify identities, complete acquisition, resolve common ROIs, predefine eligibility/QC/statistics/evaluation, centralize effective settings and run the necessary tests. Save code revision/hash, exact environment, input/manifest hashes, settings, seeds, stage outcomes and logs. Freeze these with a run ID and regenerate every dependent table and figure from that run. Changes to cohort, preprocessing, features or models require a new analysis and updated manuscript numbers.

Source archives should contain the Python files, dependencies, tests and this documentation. Exclude virtual environments, interpreter/test caches and raw imaging payloads; include only permitted derived evidence under applicable source terms. A source ZIP alone is not a self-contained data reproduction package when manifests reference external files.

### Consolidation and cleanup decisions

- `documentation.md` replaces the root README/setup guide, the separate manuscript/publication-audit guides, the historical issue-register Markdown/Word copies and their Word-build helper. Relevant findings, workflows, requirements and issue IDs are consolidated here.
- Generated test caches are disposable and removed. The seven project test sources are retained because they are part of validation, not unrelated test files.
- The five dated audit CSVs are retained because they support concrete cohort/feature/evaluation findings. Original scientific outputs and acquisition/provenance records are preserved.
- The old ADHD convenience cache is not used by the current 63-file manifest. It is legacy acquisition material, not evidence of full-cohort acquisition; it is not deleted in this documentation cleanup.
- Dataset-supplied README/license/provenance files inside caches and third-party environment documentation are not consolidated or removed. They belong to their sources and may carry necessary terms or metadata.

No application behavior, scientific result table or research input is changed by this documentation consolidation. Documentation links, retained evidence and file inventory are checked separately from scientific runtime validation.


## Historical issue index

These are the 71 issue IDs and titles from the 26 September baseline, retained for traceability after removing the separate register. They are not current status assertions. Some titles describe behavior subsequently changed (for example, AUC permutations, absent summary tables or unseeded SVM). The implemented behavior and verified remaining defects are documented above; issue closure requires specific acceptance evidence.

| Historical ID | Baseline issue title |
| --- | --- |
| D01-01 | ABIDE arrays are treated as file paths |
| D01-02 | Controls are incorrectly labeled ADHD |
| D01-03 | ADHD demographics are assigned by the wrong row order |
| D01-04 | Metadata extraction stops after finding age |
| D01-05 | Generated ADHD IDs discard stable source identity |
| D01-06 | An unusable cohort is exported as analysis-ready |
| D01-07 | The accepted source–diagnosis confounding lacks a proper audit and interpretation boundary |
| D01-08 | Cohort stages, exclusions and required acquisition audit tables are incomplete |
| D01-09 | Demographic encodings are inconsistent across datasets |
| D01-10 | Motion, acquisition and processing provenance are not exported |
| D01-11 | Full ADHD-200 cohort acquisition is not implemented |
| D01-12 | Progress can show stale success after a failed attempt |
| D01-13 | No release-wide candidate/artifact manifest establishes the cohort denominator |
| D01-14 | Retry, verification and incomplete-acquisition handling are not defined for full manifests |
| F02-01 | Downloaded formats do not match the loader |
| F02-02 | The common CC200 representation is not established |
| F02-03 | Comparable preprocessing and motion handling are not demonstrated |
| F02-04 | Nonfinite and constant-region signals are accepted |
| F02-05 | Orientation, region counts and timepoints are insufficiently checked |
| F02-06 | Schema and path errors bypass controlled handling |
| F02-07 | Processing failures can remove a class without a durable explanation |
| F02-08 | Feature names lack verified anatomical identities |
| F02-09 | Module description names obsolete output paths |
| F02-10 | Canonical subject-level ROI time-series storage is absent |
| F02-11 | Feature-quality and connectivity-summary tables are not generated |
| F02-12 | Connectivity scale and optional Fisher z are not represented explicitly |
| S03-01 | Analysis inputs and clinical labels are not validated |
| S03-02 | Missing observations are treated inconsistently across statistics |
| S03-03 | Zero pooled variance is reported as zero effect |
| S03-04 | Required exploratory interpretation and a predefined statistical plan are incomplete |
| S03-05 | Full statistical fields and four named result tables are missing |
| M04-01 | The primary validation design and site-fold feasibility are not established |
| M04-02 | Single-class sites disappear and empty outputs fail downstream |
| M04-03 | Feature selection runs before missing-value handling |
| M04-04 | SVM probability estimation has no controlled seed |
| M04-05 | Completion message names the wrong result path |
| M04-06 | Primary logistic regression and balanced accuracy are not declared consistently |
| M04-07 | Participant OOF predictions and training-selected feature identities are discarded |
| M04-08 | Dataset, site, demographics and feasible negative-control audits are not implemented |
| V05-01 | An undefined observed statistic can produce a falsely small permutation p-value |
| V05-02 | The permutation null is not justified for the sampling design |
| V05-03 | Skipped bootstraps remain in the stability denominator |
| V05-04 | Feature stability can be automatic or include undefined scores |
| V05-05 | Pooled selector resampling does not fulfill training-set stability assessment |
| V05-06 | Coefficient summaries, direction and statistical overlap are absent |
| V05-07 | Permutation testing evaluates AUC instead of the required balanced accuracy |
| V05-08 | Configured permutation execution and score/status exports are incomplete |
| A07-01 | Assessment retrains a second implementation of the same evaluation |
| A07-02 | Summary aggregation and evaluation coverage are not explicit |
| A07-03 | Class-specific performance and explicit undefined metrics are missing |
| A07-04 | Fold standard deviations are not a justified confidence interval |
| A07-05 | Participant errors and valid site/dataset breakdowns are not exported |
| A07-06 | Split and leakage audits are not persisted or checked |
| R06-01 | Existing empty or malformed CSVs crash the report |
| R06-02 | Missing analyses are silently omitted |
| R06-03 | The report omits assessment and stability results it invokes |
| R06-04 | Report path and version labels are stale |
| R06-05 | The seven-figure scientific evidence package is absent |
| R06-06 | Five main tables and full supplementary evidence are absent |
| R06-07 | Machine-readable results summary and manuscript data sheet are absent |
| C-01 | Declared analysis settings do not control the analyses |
| C-02 | Configured directories and standalone execution are inconsistent |
| C-03 | Cohort rules and scientific choices are not separated or frozen |
| RUN-01 | Stage outcomes and effective environment are not persisted |
| RUN-02 | Fixed filenames can mix partial or stale runs without identity checks |
| RUN-03 | Analysis stages have no checkpointed dependency-aware resume |
| E-01 | Dependencies have lower bounds but no tested reproducible set |
| E-02 | Setup guides select Python differently |
| E-03 | No project regression checks cover critical data contracts |
| E-04 | Module teaching sections and full concept guide are incomplete |
| E-05 | A clean reproducible source ZIP and release verification are not defined |
