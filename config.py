
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent

APP_NAME = "TRIPWIRE"
APP_VERSION = "0.1.0"

DATA_DIR = PROJECT_ROOT / "data"
DATABASE_PATH = DATA_DIR / "tripwire.db"
SCHEMA_PATH = PROJECT_ROOT / "database" / "schema.sql"
