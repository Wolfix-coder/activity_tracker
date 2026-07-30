import time

from datetime import datetime

from services.activity import get_activity_window
from config import PAUSE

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