import asyncio
from asyncio import CancelledError

from workers.tracker_worker import Tracker
from services.database import DBCreate
from utils.logger import get_logger
from utils.paths import CHECKPOINT_DIR

logger = get_logger("MAIN")

database_create = DBCreate()
tracker_service = Tracker()

class TrackerRunner:
    async def init_services(self):
            """Ініціалізація всіх сервісів."""
            try:
                if await database_create.create_db() == True:
                    logger.info("Таблиці бази даних успішно створені")
                else:
                    logger.exception(f"Помилка при створені створені БД")
            except Exception as e:
                logger.exception(f"Помилка ініціалізації сервісів: {e}")
                raise

    async def start(self):
        try:
            await self.init_services()
            CHECKPOINT_DIR.mkdir(parents=True, exist_ok=True)

            await tracker_service.activity_tracker()
        except CancelledError:
            await tracker_service.stop_tracker()

if __name__ == "__main__":
    logger.info("Скрипт запущений")
    runner = TrackerRunner()
    asyncio.run(runner.start())
