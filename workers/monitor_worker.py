import sys
import asyncio
import ctypes
import subprocess
from subprocess import SubprocessError
from asyncio import CancelledError
from datetime import datetime

from services.database import DBService
from utils.logger import get_logger
from utils.paths import CHECKPOINT_FILE
from utils.storage import load_json
from config import Config

logger =  get_logger(__name__)

class Monitor:
    def __init__(self) -> None:
        self.tracker_process = None
        self.process_status = None
        self.database_service = DBService()

    async def start_tracker(self):
        try:
            self.tracker_process = subprocess.Popen([sys.executable, "main.py"])
            await self.database_service.set_setting("is_run", True)

        except SubprocessError as e:
            logger.critical(f"Помилка при запуску subprocess main.py: {e}")
            raise
        except Exception as e:
            logger.critical(f"Сталася неочікувана помилка: {e}")
            raise

    async def save_session(self):
        if self.process_status is not None:
            await self.database_service.set_setting("is_run", False)

        session_data = load_json(CHECKPOINT_FILE)

        time_start_proc = datetime.strptime(session_data["start_time"], "%Y-%m-%d %H:%M:%S")
        time_finish_proc = datetime.now().replace(microsecond=0)
        date = time_start_proc.strftime("%Y.%m.%d")
        

        duration = datetime.now().replace(microsecond=0) - time_start_proc
        duration = int(duration.total_seconds())

        await self.database_service.insert_session(date, session_data["app_name"], time_start_proc, time_finish_proc, duration)
            
        logger.info(f"Процес {session_data['app_name']} був запущений протягом {duration} секунд.")
        logger.info("Примусове завершення роботи скрипту трекера активності.")

        if self.process_status is None:
            self.tracker_process.terminate()
            logger.info("Трекер зупинено.")

    async def is_tracker_alive(self):
        try:
            if not self.tracker_process:
                    await self.start_tracker()

            while True:
                self.process_status = self.tracker_process.poll()
                db_status = await self.database_service.get_setting("is_run")

                # Перевірка заповненого поля роботи трекера
                if db_status:
                    pass
                else:
                    await self.save_session()

                # Перевірка активності процесу трекера
                if self.process_status is None:
                    pass
                else:
                    await self.save_session()

                    message_status = ctypes.windll.user32.MessageBoxW(0, "Увага! Трекер був вимкнений. Спробувати увімкнути його ще раз ?", "Попередження", 0x30 | 0x4 ) # Синхронний метод @WARNING
                    
                    if message_status == 6:
                        await self.start_tracker()
                    if message_status == 7:
                        logger.warning("Трекер активності примусово зупинений.")
                
                await asyncio.sleep(Config.MONITOR_PAUSE)

        except CancelledError:
            await self.save_session()
        except KeyboardInterrupt:
            await self.save_session()
        except Exception as e:
            logger.critical(f"Сталася неочікувана помилка: {e}")
            raise

