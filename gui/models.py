from pydantic import BaseModel

class CategoryInput(BaseModel):
    app_name: str
    display_name: str
    category_type: str

