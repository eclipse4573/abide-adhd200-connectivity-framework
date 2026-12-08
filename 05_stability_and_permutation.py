"""Stage 05: stability_stage. See documentation.md for inputs, methods and interpretation."""
from research_analysis import stability_stage
from run_support import stage_cli
if __name__ == '__main__':
    stage_cli('05', stability_stage, ('02','04'))

