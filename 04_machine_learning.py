"""Stage 04: ml_stage. See documentation.md for inputs, methods and interpretation."""
from research_analysis import ml_stage
from run_support import stage_cli
if __name__ == '__main__':
    stage_cli('04', ml_stage, ('02',))

