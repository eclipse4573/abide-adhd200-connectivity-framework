"""Stage 06: report_stage. See documentation.md for inputs, methods and interpretation."""
from publication_report import report_stage
from run_support import stage_cli
if __name__ == '__main__':
    stage_cli('06', report_stage, ('03','04','05','07','08'))

