import logging
from logging.handlers import RotatingFileHandler

from utils.paths import HISTORY_DIR, LOGGER_FILE

def get_logger(name: str) -> logging.Logger:
    logger = logging.getLogger(name)
    logger.setLevel(logging.INFO)       # Змінити для дебагу

    formatter = logging.Formatter("%(asctime)s - %(levelname)s - %(message)s")

    HISTORY_DIR.mkdir(parents=True, exist_ok=True)

    file_log = RotatingFileHandler(LOGGER_FILE, maxBytes=1048576, backupCount=4, encoding="UTF-8") # Зберігає файли по 1 Мб 4 рази
    file_log.setFormatter(formatter)

    console_log = logging.StreamHandler()
    console_log.setFormatter(formatter)

    logger.addHandler(file_log)
    logger.addHandler(console_log)

    return logger