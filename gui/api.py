from fastapi import FastAPI

from gui.models import CategoryInput
from services.database import DBService

app = FastAPI()

database_service = DBService()

@app.get("/")
async def root():
    return {"status": "ok"}

@app.get("/categories")
async def get_categories():
    return await database_service.get_all_categories()

@app.post("/category/create_category")
async def create_category(category: CategoryInput):
    await database_service.upsert_category(
        category.app_name,
        category.display_name,
        category.category_type
    )
    return {"status": "ok"}

@app.get("/stats/top_apps")
async def get_tops_apps(date: str):
    return await database_service.get_top_5_app(date)

@app.get("/stats/time_by_category")
async def get_category_time(date: str):
    return await database_service.get_time_by_category(date)

@app.get("/stats/all_by_field")
async def get_by_field(table: str, column: str, field_value: str):
    return await database_service.get_all_by_field(table, column, field_value)

@app.get("/service/tracker_status")
async def get_tracker_status():
    status =  await database_service.get_setting("is_run")
    if status is not None:
        return bool(status["value"])
    else:
        return None

@app.get("/service/monitor_status")
async def get_monitor_status():
    status = await database_service.get_setting("monitor_heartbeat")
    if status is not None:
        return status["value"]
    else:
        return None

@app.post("/service/tracker_on")
async def set_tracker_on():
    await database_service.set_setting("is_run", True)
    return {"status": "ok"}

@app.post("/service/tracker_off")
async def set_tracker_off():
    await database_service.set_setting("is_run", False)
    return {"status": "ok"}