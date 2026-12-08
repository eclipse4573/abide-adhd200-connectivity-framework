"""01: Verify local source identities; no downloads or modification of input caches."""
from local_validation import validate_identities
from run_support import stage_cli
if __name__ == '__main__':
    stage_cli('01', validate_identities)
