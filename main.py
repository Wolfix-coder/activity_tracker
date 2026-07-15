import time
import json
import logging
from logging.handlers import RotatingFileHandler
from pathlib import Path
import psutil
import win32gui, win32process
from datetime import datetime

PAUSE = 2

BASE_DIR = Path(__file__).resolve().parent
HISTORY_DIR = BASE_DIR / "history"
HISTORY_DIR.mkdir(parents=True, exist_ok=True)
HISTORY_FILE = HISTORY_DIR / "history.json"
LOGGER_FILE = HISTORY_DIR / "logger.log"

def get_logger(name: str) -> logging.Logger:
    logger = logging.getLogger(name)
    logger.setLevel(logging.INFO)       # Змінити для дебагу

    formatter = logging.Formatter("%(asctime)s - %(levelname)s - %(message)s")

    file_log = RotatingFileHandler(LOGGER_FILE, maxBytes=1048576, backupCount=4, encoding="UTF-8") # Зберігає файли по 1 Мб 4 рази
    file_log.setFormatter(formatter)

    console_log = logging.StreamHandler()
    console_log.setFormatter(formatter)

    logger.addHandler(file_log)
    logger.addHandler(console_log)

    return logger

logger = get_logger("MAIN")     # Логер -------------------------------------

def get_activity_window() -> int:
    """Отримання pid'у активного вікна"""
    window_HWND = win32gui.GetForegroundWindow()

    if not window_HWND:
        logger.warning(f"HWND не знайдено: {window_HWND}")
        return None

    window_pid = win32process.GetWindowThreadProcessId(window_HWND)
    return window_pid[1]

def get_name_proc(pid: int) -> str:
    """Отримання імені процесу по його pid"""
    for proc in psutil.process_iter(['pid', 'name']):
        try:
            if proc.info["pid"] == pid:
                return proc.info["name"]
        except (psutil.AccessDenied, psutil.NoSuchProcess):     # Якщо цикл натакається на системний процес який потребує додаткових прав просто пропускаємо данний процес
            logger.warning(f"Системний процес: {proc}")
            continue
    else:   # Виконується якщо цикл не знайшов потрібного процесу
        logger.warning(f"Не було знайдено потрібний процес. pid = {pid}")
        return "Unknown"

def get_time_proc(time_start_proc: datetime, win_pid: int) -> int:
    """Отримання часу активності процесу
    
    Returns:
        time_proc: int - час активності вікна в секундах
    """
    while True:
        win_pid_now = get_activity_window()

        if win_pid_now != win_pid:
            time_finish_proc = datetime.now().replace(microsecond=0)

            time_proc = time_finish_proc - time_start_proc
            time_proc = int(time_proc.total_seconds())
            return time_proc

        time.sleep(PAUSE)

def load_json():
    try:
        with open(HISTORY_FILE, "r", encoding="UTF-8") as f:
            data = json.load(f)
            return data
    except (FileNotFoundError, json.JSONDecodeError):
        data = {}
        return data
    
def dump_json(data: dict):
    with open(HISTORY_FILE, "w", encoding="UTF-8") as f:
        json.dump(data, f, indent=4, ensure_ascii=False)

def save_json(name: str, seconds: int):
    data = load_json()

    if name in data:
        new_time = seconds + data[name]
        data[name] = new_time
    else:
        data[name] = seconds

    dump_json(data)


def main():
    try:
        win_name = None

        while True:
            time_start_proc = datetime.now().replace(microsecond=0)

            win_pid = get_activity_window()
            if not win_pid:
                win_name = None
                time.sleep(PAUSE)
                continue

            win_name = get_name_proc(win_pid)

            time_proc = get_time_proc(time_start_proc, win_pid)
            save_json(win_name, time_proc) 
            logger.info(f"Процес {win_name} був запущений протягом {time_proc} секунд.")
    except KeyboardInterrupt:
        if win_name:
            time_proc = datetime.now().replace(microsecond=0) - time_start_proc
            time_proc= int(time_proc.total_seconds())

            save_json(win_name, time_proc)
        logger.info(f"Процес {win_name} був запущений протягом {time_proc} секунд.")
        logger.info("Примусове завершення роботи скрипту.")
    except Exception as e:
        logger.error(f"Помилка в роботі головної гілки скрипту: {e}")

if __name__ == "__main__":
    logger.info("Скрипт запущений")
    main()
