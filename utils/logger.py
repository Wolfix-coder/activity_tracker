import logging
from logging.handlers import RotatingFileHandler

from utils.paths import LOGGER_DIR, LOGGER_PATH

def get_logger(name: str) -> logging.Logger:
    logger = logging.getLogger(name)
    logger.setLevel(logging.INFO)       # Змінити для дебагу

    formatter = logging.Formatter("%(asctime)s - %(levelname)s - %(message)s")

    LOGGER_DIR.mkdir(parents=True, exist_ok=True)

    file_log = RotatingFileHandler(LOGGER_PATH, maxBytes=1048576, backupCount=4, encoding="UTF-8") # Зберігає файли по 1 Мб 4 рази
    file_log.setFormatter(formatter)

    console_log = logging.StreamHandler()
    console_log.setFormatter(formatter)

    logger.addHandler(file_log)
    logger.addHandler(console_log)

    return logger