import aiosqlite
from typing import Any, Dict, List

from utils.logger import get_logger
from utils.paths import DATABASE_PATH
from utils.validators import _validate_table_column

logger = get_logger(__name__)

class DBCreate:
    @staticmethod
    async def create_db() -> bool:
        try:
            async with aiosqlite.connect(DATABASE_PATH) as db:
                await db.execute("PRAGMA journal_mode=WAL;")

                await db.execute(
                    """
                    CREATE TABLE IF NOT EXISTS sessions (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        date TEXT NOT NULL,            -- '2026-07-28'
                        app_name TEXT NOT NULL,        -- 'chrome.exe'
                        start_time TEXT NOT NULL,      -- '2026-07-28T09:15:32'
                        end_time TEXT NOT NULL,        -- '2026-07-28T09:18:47'
                        duration_seconds INTEGER NOT NULL CHECK (duration_seconds >= 0)
                    );
                    """
                )

                await db.execute(
                    """
                    CREATE TABLE IF NOT EXISTS categories (
                        app_name TEXT PRIMARY KEY,     -- 'chrome.exe'
                        display_name TEXT,             -- 'Google Chrome'
                        category_type TEXT
                    );
                    """
                )

                await db.execute(
                    """
                    CREATE TABLE IF NOT EXISTS settings(
                        key TEXT PRIMARY KEY,
                        value BOOLEN
                    );
                    """
                )

                await db.execute(
                    "CREATE INDEX IF NOT EXISTS idx_sessions_date ON sessions(date);"
                )
                await db.execute(
                    "CREATE INDEX IF NOT EXISTS idx_sessions_app ON sessions(app_name);"
                )

                await db.commit()
                return True
        except aiosqlite.Error as e:
            logger.critical(f"Помилка при створенні бази даних: {e}")
            raise

class DBService:
    def __init__(self):
        self.db_path = DATABASE_PATH

    async def _get_db_connection(self):
        try:
            db = await aiosqlite.connect(self.db_path)
            db.row_factory = aiosqlite.Row # Для повернення інформації у вигляді (id = '1234', name = 'John', ...)
            return db
        except Exception as e:
            logger.error(f"Помилка підключення до БД: {e}")
            raise

    async def get_all_by_field(self, table: str, column: str, field_value: Any) -> List[Dict]:
        """
        Отримання всіх записів по фільтру (field_value)

        Args:
            table: str - назва таблиці (наприклад 'sessions')
            column: str - назва колонки (наприклад 'date')
            field_value - значення фільтру за яким будуть відображатися знайдені рядки (наприклад '2026-07-30')

        Return:
            List[Dict] - список усіх знайдених збігів, або [] якщо нічого не знайдено
        """
        db = None

        try:
            db = await self._get_db_connection()
            _validate_table_column(table, column) # Валідація table and column
            async with db.execute(f"SELECT * FROM {table} WHERE {column} = ?", (field_value,)) as cursor:
                rows = await cursor.fetchall()
                return [dict(row) for row in rows]

        except aiosqlite.Error as e:
            logger.error(f"Помилка отримання данних з бд (get_all_by_field()): {e}")
            raise
        except ValueError as e:
            logger.error(f"Помилка валідації: {e}")
            raise
        finally:
            if db:
                await db.close()

    async def get_top_5_app(self, date: str) -> List:
        """Отримання інформації про топ 5 найактивніших додатків за датою"""
        db = None
        try:
            db = await self._get_db_connection()

            async with db.execute(
                """
                SELECT app_name, SUM(duration_seconds) as total_seconds
                FROM sessions
                WHERE date = ?
                GROUP BY app_name
                ORDER BY total_seconds DESC
                LIMIT 5
                """, (date,)
            ) as cursor:
                rows = await cursor.fetchall()
                return [dict(row) for row in rows]
        except aiosqlite.DatabaseError as e:
            logger.error(f"Помилка при роботі з базою даних (get_top_5): {e}")
            raise
        finally:
            if db:
                await db.close()

    async def insert_session(self, date: str, app_name: str, start_time: str, end_time: str, duration_seconds: int) -> bool:
        """Записує в БД одну сиру сесію"""
        db = None
        try:
            db = await self._get_db_connection()

            await db.execute(
                "INSERT INTO sessions (date, app_name, start_time, end_time, duration_seconds) VALUES (?, ?, ?, ?, ?)",
                (date, app_name, start_time, end_time, duration_seconds)
                )
            await db.commit()
            return True
        except aiosqlite.Error as e:
            logger.error(f"Помилка запису даних в БД: {e}")
            raise
        finally:
            if db:
                await db.close()

    async def get_time_by_category(self, date: str):
        db = None
        try:
            db = await self._get_db_connection()

            async with db.execute(
                """
                SELECT c.category_type, SUM(s.duration_seconds) as total_seconds
                FROM sessions s
                LEFT JOIN categories c ON s.app_name = c.app_name
                WHERE s.date = ?
                GROUP BY c.category_type;
                """, (date,)
            ) as cursor:
                rows = await cursor.fetchall()
                return [dict(row) for row in rows]
        except aiosqlite.Error as e:
            logger.error(f"Помилка отримання часу по категоріях з БД: {e}")
            raise
        finally:
            if db:
                await db.close()
    
    async def upsert_category(self, app_name: str, display_name: str, category_type: str) -> None:
        db = None
        try:
            db = await self._get_db_connection()

            await db.execute(
                """
                INSERT INTO categories (app_name, display_name, category_type)
                VALUES (?,?,?)
                ON CONFLICT(app_name) DO UPDATE SET
                    display_name = excluded.display_name,
                    category_type = excluded.category_type;
                """, (app_name, display_name, category_type,)
            )
            await db.commit()
        except aiosqlite.Error as e:
            logger.error(f"Помилка під час встановлення категорії для додатку в БД: {e}")
            raise
        finally:
            if db:
                await db.close()
            
    async def get_all_categories(self):
        db = None
        try:
            db = await self._get_db_connection()

            async with db.execute(
                """
                SELECT app_name, display_name, category_type
                FROM categories
                """
            ) as cursor:
                rows = await cursor.fetchall()
                return [dict(row) for row in rows]
        except aiosqlite.Error as e:
            logger.error(f"Помилка отримання списку категорій з БД: {e}")
            raise
        finally:
            if db:
                await db.close()

    async def set_setting(self, key: str, value: bool):
        db = None
        try:
            db = await self._get_db_connection()

            await db.execute(
                """
                INSERT INTO settings (key, value)
                VALUES (?,?)
                ON CONFLICT(key) DO UPDATE SET
                    value = excluded.value
                """, (key, value,)
            )
            await db.commit()
        except aiosqlite.Error as e:
            logger.error(f"Помилка запису settings data в БД: {e}")
            raise
        finally:
            if db:
                await db.close()

    async def get_setting(self, key: str):
        db = None
        try:
            db = await self._get_db_connection()
            async with db.execute(
                """
                    SELECT settings.key, settings.value
                    FROM settings
                    WHERE settings.key = ?;
                """, (key,)
            ) as cursor:
                value = await cursor.fetchone()
            
                if value:
                    return dict(value)
                else:
                    return None
            
        except aiosqlite.Error as e:
            logger.error(f"Помилка читання settings data з БД: {e}")
            raise
        finally:
            if db:
                await db.close()

