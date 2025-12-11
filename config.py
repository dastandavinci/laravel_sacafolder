from pathlib import Path
from datetime import datetime

PROJECT_ROOT = Path.cwd()

def MIGRATION_TIMESTAMP():
    return datetime.utcnow().strftime("%Y_%m_%d_%H%M%S")