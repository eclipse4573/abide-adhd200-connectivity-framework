"""Stage 07: assessment_from_predictions. See documentation.md for inputs, methods and interpretation."""
from research_analysis import assessment_from_predictions
from run_support import stage_cli
if __name__ == '__main__':
    stage_cli('07', assessment_from_predictions, ('02','04','05'))

