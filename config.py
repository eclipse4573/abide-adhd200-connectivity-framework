"""Effective predefined settings. Local data only; no participant-count limits.

Every path resolves in one order: environment variable first, then a
project-relative default. Set any variable before this module is imported,
because the defaults below are evaluated once at import time.

No participant data is distributed with this repository. ABIDE I and ADHD-200
must be obtained from their own sources under their own terms. The defaults
expect ABIDE derivatives under <project>/input/ and the ADHD-200 source
material under <project>/external/ADHD200/ (override with ADHD200_ROOT).

Analysis constants below the path block are unchanged and must stay fixed for
a frozen run; changing one requires a new run, not an edit to a completed one.
"""
from dataclasses import dataclass
from pathlib import Path
import importlib.util
import os


ROOT = Path(__file__).resolve().parent


def _path(variable, default):
    """Environment override if set, otherwise the project-relative default."""
    value = os.environ.get(variable)
    return str(Path(value).expanduser()) if value else str(Path(default))


def _nilearn_abide_source():
    """Path to the installed Nilearn ABIDE fetcher, used as provenance evidence.

    Located through the import system rather than a hardcoded site-packages
    path, so it resolves on any platform and virtual-environment layout. It
    identifies the same file as before on an environment where Nilearn is
    installed, so recorded evidence hashes are unaffected.
    """
    override = os.environ.get('NILEARN_ABIDE_SOURCE')
    if override:
        return str(Path(override).expanduser())
    try:
        spec = importlib.util.find_spec('nilearn.datasets.func')
    except (ImportError, ValueError):
        spec = None
    origin = getattr(spec, 'origin', None) if spec else None
    if origin:
        return str(Path(origin))
    return 'nilearn.datasets.func (Nilearn is not installed in this environment)'


def _historical_acquisition_source():
    """Preserved historical acquisition source retained as provenance evidence.

    Prefers the committed copy under provenance/. Falls back to the original
    location inside a completed run directory so existing local runs keep
    working. If neither exists the committed location is returned, so the
    missing-evidence error names where the file is meant to live.
    """
    override = os.environ.get('HISTORICAL_ACQUISITION_SOURCE')
    if override:
        return str(Path(override).expanduser())
    committed = ROOT / 'provenance' / '01_download_data_historical.py'
    legacy = ROOT / 'output' / 'source_before_revision_20260928_151233' / '01_download_data.py'
    if not committed.is_file() and legacy.is_file():
        return str(legacy)
    return str(committed)


ADHD200_ROOT = Path(_path('ADHD200_ROOT', ROOT / 'external' / 'ADHD200'))


@dataclass(frozen=True)
class Config:
    # Paths. Overridable by environment variable; no absolute machine paths.
    DATA_DIR: str = _path('PROJECT_DATA_DIR', ROOT / 'input')
    RESULT_DIR: str = _path('PROJECT_RESULT_DIR', ROOT / 'output')
    ABIDE_PHENOTYPE: str = _path(
        'ABIDE_PHENOTYPE', ROOT / 'input/ABIDE_I/ABIDE_pcp/Phenotypic_V1_0b_preprocessed1.csv')
    ABIDE_ROI_DIR: str = _path(
        'ABIDE_ROI_DIR', ROOT / 'input/ABIDE_I/ABIDE_pcp/cpac/filt_global')
    ADHD_ROI_DIR: str = _path(
        'ADHD200_ROI_DIR', ROOT / 'input/ADHD_200/RawDataBIDS/processed_rois')
    ADHD_MANIFEST_DIR: str = _path(
        'ADHD200_MANIFEST_DIR', ADHD200_ROOT / 'manifests')
    ADHD_CPAC_SUBJECT_LIST: str = _path(
        'ADHD200_CPAC_SUBJECT_LIST', ADHD200_ROOT / 'manifests' / 'CPAC_subject_list_adhd200_benchmark.yml')
    ADHD_LOCAL_ATLAS: str = _path(
        'ADHD200_ATLAS', ADHD200_ROOT / 'atlas' / 'ADHD200_parcellate_200.nii.gz')
    ADHD_DENOISED_DIR: str = _path(
        'ADHD200_DENOISED_DIR', ADHD200_ROOT / 'denoised')
    # Provenance evidence: located, not hardcoded. See the helpers above.
    NILEARN_ABIDE_SOURCE: str = _nilearn_abide_source()
    HISTORICAL_ACQUISITION_SOURCE: str = _historical_acquisition_source()
    # Measurement representation.
    ATLAS: str = 'CC200'
    COMMON_ROI_LABELS: tuple = tuple(range(1, 201))
    MIN_TIMEPOINTS: int = 20
    CONSTANT_TOLERANCE: float = 1e-12
    FISHER_EPSILON: float = 1e-7
    # Inference.
    FDR_ALPHA: float = 0.05
    CI_LEVEL: float = 0.95
    # Models and validation.
    PRIMARY_MODEL: str = 'Logistic Regression'
    PRIMARY_METRIC: str = 'balanced_accuracy'
    SECONDARY_MODELS: tuple = ('Linear SVM', 'Random Forest')
    CV_FOLDS: int = 5
    RANDOM_STATE: int = 42
    TOP_K_FEATURES: int = 100
    LR_C: float = 1.0
    LR_MAX_ITER: int = 3000
    RF_TREES: int = 300
    N_STABILITY_RUNS: int = 100
    N_PERMUTATIONS: int = 500
    # Descriptive thresholds fixed before analysis, not clinical decision cutoffs.
    STABILITY_THRESHOLD: float = 0.80
    FOLD_SELECTION_THRESHOLD: float = 0.80
    DIRECTION_THRESHOLD: float = 0.80
    # Reporting.
    FIGURE_DPI: int = 300
    TOP_DISPLAY_FEATURES: int = 20
