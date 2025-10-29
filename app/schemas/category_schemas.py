from datetime import datetime
from pydantic import BaseModel, Field, ConfigDict
from typing import Optional, List


class CategoryBase(BaseModel):
    title: str = Field(min_length=3, max_length=50)
    is_main_screen: Optional[bool] = False


class CategoryCreate(CategoryBase):
    pass


class CategoryUpdate(CategoryBase):
    title: Optional[str] = Field(None, min_length=3, max_length=50)
    is_main_screen: Optional[bool] = None


class CategoryOut(CategoryBase):
    id: int
    cdate: datetime
    mdate: Optional[datetime] = None
    ddate: Optional[datetime] = None
    cuser: int
    muser: Optional[int] = None
    duser: Optional[int] = None

    model_config = ConfigDict(from_attributes=True)
