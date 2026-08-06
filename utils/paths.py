from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

DATABASE_PATH = BASE_DIR / "database.sqlite"

LOGGER_DIR = BASE_DIR / "logs"
LOGGER_PATH = LOGGER_DIR / "bot.log"

CHECKPOINT_DIR = BASE_DIR / "temp"
CHECKPOINT_FILE = CHECKPOINT_DIR / "checkpoint.json"