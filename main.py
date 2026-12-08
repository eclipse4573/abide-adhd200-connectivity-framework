"""Run two checkpoints in isolated output directories; stop on any failed stage."""
import argparse
from pathlib import Path
import subprocess
import sys
from config import Config, ROOT
from run_support import create_run, verify_run

STAGES = ['01_download_data.py', '02_prepare_features.py', '03_statistical_analysis.py',
          '04_machine_learning.py', '05_stability_and_permutation.py', '07_model_assessment.py',
          '08_feature_prioritization.py', '06_make_report.py']

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--checkpoint', choices=['1','2','all'], default='all')
    parser.add_argument('--run-dir', type=Path)
    args = parser.parse_args()
    cfg = Config()
    if args.checkpoint == '2':
        if args.run_dir is None:
            parser.error('Checkpoint 2 requires --run-dir from a completed checkpoint 1.')
        run = args.run_dir.resolve()
        verify_run(run, cfg, ('01','02'))
        stages = STAGES[2:]
    else:
        if args.run_dir:
            parser.error('Checkpoint 1 starts a new immutable run; omit --run-dir.')
        run = create_run(cfg)
        stages = STAGES[:2] if args.checkpoint == '1' else STAGES
    print(f'Run directory: {run}', flush=True)
    for stage in stages:
        result = subprocess.run([sys.executable, str(ROOT/stage), '--run-dir', str(run)], cwd=ROOT)
        if result.returncode:
            raise SystemExit(result.returncode)
    print('Requested checkpoint(s) complete:', run)

if __name__ == '__main__':
    main()
