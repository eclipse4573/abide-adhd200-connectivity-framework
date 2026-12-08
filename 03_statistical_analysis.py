"""Stage 03: statistics_stage. See documentation.md for inputs, methods and interpretation."""
from research_analysis import statistics_stage
from run_support import stage_cli
if __name__ == '__main__':
    stage_cli('03', statistics_stage, ('02',))

