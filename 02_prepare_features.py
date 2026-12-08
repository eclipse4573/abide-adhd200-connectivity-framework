"""02: Validate ROI measurements and save Pearson/Fisher features and QC records."""
from local_validation import prepare_features
from run_support import stage_cli
if __name__ == '__main__':
    stage_cli('02', prepare_features, ('01',))
