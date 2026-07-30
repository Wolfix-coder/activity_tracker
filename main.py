import time
from datetime import datetime

from services.activity import get_activity_window, get_name_proc
from services.tracker import get_time_proc
from utils.logger import get_logger
from utils.storage import save_json
from config import PAUSE

logger = get_logger("MAIN")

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
