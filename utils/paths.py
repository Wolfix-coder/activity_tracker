from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

HISTORY_DIR = BASE_DIR / "history"
HISTORY_FILE = HISTORY_DIR / "history.json"
LOGGER_FILE = HISTORY_DIR / "logger.log"