from datetime import datetime
from pydantic import BaseModel, Field


class Category(BaseModel):
    id: int = None
    title: str = Field(min_length=3, max_length=25)
    is_main_screen: bool = False
    cdate: datetime = None
    mdate: datetime = None
    ddate: datetime = None
    cuser: int
    muser: int = None
    duser: int = None

