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
    async def start(self):
        try:
            CHECKPOINT_DIR.mkdir(parents=True, exist_ok=True)
            
            await tracker_service.activity_tracker()
        except CancelledError:
            await tracker_service.stop_tracker()

if __name__ == "__main__":
    logger.info("Скрипт трекеру активності запущений.")
    runner = TrackerRunner()
    asyncio.run(runner.start())
