import psutil
import win32gui, win32process

from utils.logger import get_logger

logger = get_logger(__name__)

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