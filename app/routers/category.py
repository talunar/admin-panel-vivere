import logging
from fastapi import APIRouter, HTTPException, Depends, status
from sqlalchemy.orm import Session
from typing import List
from app.schemas import category_schemas
from app.service import category_crud
from app.database.database import get_db


logger = logging.getLogger(__name__)

category = APIRouter()

# Зависимость для получения ID пользователя (заглушка)
# В реальном приложении здесь был бы код аутентификации
def get_current_user_id() -> int:
    return 1  # ID пользователя-администратора для тестирования


@category.get("/", response_model=List[category_schemas.CategoryOut], summary="Получить список активных категорий")
def get_categories(limit: int = 25, offset: int = 0, db: Session = Depends(get_db)):

    categories = category_crud.get_active_categories(db, skip=offset, limit=limit)
    return categories


@category.post("/", response_model=category_schemas.CategoryOut, status_code=status.HTTP_201_CREATED,
               summary="Создать новую категорию")
def create_category(category_data: category_schemas.CategoryCreate, db: Session = Depends(get_db),
                    current_user_id: int = Depends(get_current_user_id)):

    try:
        db_category = category_crud.create_category(
            db=db,
            category_data=category_data,
            user_id=current_user_id
        )
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )

    if db_category is None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Категория с таким названием уже существует."
        )
    return db_category


@category.get("/{category_id}", response_model=category_schemas.CategoryOut, summary="Получить категорию по ID")
def get_current(category_id: int, db: Session = Depends(get_db)):

    db_category = category_crud.get_category(db, category_id)
    if db_category is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Категория не найдена.")
    return db_category


@category.patch("/{category_id}", response_model=category_schemas.CategoryOut, summary="Обновить категорию")
def update_category(category_id: int, category_data: category_schemas.CategoryUpdate, db: Session = Depends(get_db),
                    current_user_id: int = Depends(get_current_user_id)):

    updated_category = category_crud.update_category(
        db,
        category_id,
        category_data,
        user_id=current_user_id
    )

    if updated_category is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Категория не найдена.")

    return updated_category


@category.delete("/{category_id}", status_code=status.HTTP_204_NO_CONTENT,
                 summary="Деактивировать категорию")
def delete_category(category_id: int, db: Session = Depends(get_db),
                    current_user_id: int = Depends(get_current_user_id)):

    is_deleted = category_crud.delete_category(db, category_id, current_user_id)
    if not is_deleted:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Категория не найдена.")
    return


@category.patch("/activate/{category_id}", response_model=category_schemas.CategoryOut,
                summary="Реактивировать категорию")
def activate_category_route(category_id: int, db: Session = Depends(get_db),
                            current_user_id: int = Depends(get_current_user_id)):

    updated_category = category_crud.activate_category(db, category_id, current_user_id)

    if updated_category is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Категория не найдена или уже активна.")

    return updated_category