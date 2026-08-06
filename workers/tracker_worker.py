import asyncio
from datetime import datetime

from services.activity import get_activity_window, get_name_proc
from services.tracker import get_time_proc
from services.database import DBService
from utils.logger import get_logger
from utils.storage import dump_json
from utils.paths import CHECKPOINT_FILE
from config import Config

logger = get_logger(__name__)

database_service = DBService()

class Tracker:
    async def stop_tracker(self):
        if self.win_name:
            time_finish_proc = datetime.now().replace(microsecond=0)
            date = self.time_start_proc.strftime("%Y.%m.%d")

            duration = datetime.now().replace(microsecond=0) - self.time_start_proc
            duration = int(duration.total_seconds())

            await database_service.insert_session(date, self.win_name, self.time_start_proc, time_finish_proc, duration)
            
            logger.info(f"Процес {self.win_name} був запущений протягом {duration} секунд.")
            logger.info("Примусове завершення роботи скрипту.")
        else:
            logger.info("Трекер зкпинено.")

    async def activity_tracker(self):
        try:
            self.win_name = None

            while True:
                self.time_start_proc = datetime.now().replace(microsecond=0)

                win_pid = get_activity_window()
                if not win_pid:
                    self.win_name = None
                    await asyncio.sleep(Config.TRACKER_PAUSE)
                    continue

                self.win_name = get_name_proc(win_pid)

                checkpoint_data = {"app_name": self.win_name, "start_time": self.time_start_proc.isoformat()}
                dump_json(CHECKPOINT_FILE, checkpoint_data)

                self.time_start_proc, time_finish_proc, duration = await get_time_proc(self.time_start_proc, win_pid)
                date = self.time_start_proc.strftime("%Y.%m.%d")

                await database_service.insert_session(date, self.win_name, self.time_start_proc, time_finish_proc, duration)
                logger.info(f"Процес {self.win_name} був запущений протягом {duration} секунд.")
        except Exception as e:
            logger.error(f"Помилка в роботі головної гілки скрипту: {e}")