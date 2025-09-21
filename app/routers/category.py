from app.schemas import category_shem
from app import config
from app.service import category_service

from fastapi import APIRouter


category = APIRouter()

@category.get("/get_category", response_model=category_shem.Category)
def get_categories(limit = 25, offset=0):
    config.logging.debug(f"ok {limit}, {offset}" )
    category_service.get_categories(limit, offset)
    return


@category.post("/create_category", response_model=category_shem.Category)
def create_category(data: category_shem.Category):
    return

@category.patch("/update_category/{item_id}", response_model=category_shem.Category)
def update_category(item_id: int):
    return


@category.delete("/delete/")
def delete_category(item_id: list[int]):
    return


@category.get('/get_current/{item_id}', response_model=category_shem.Category)
def get_current(item_id: int):
    return

