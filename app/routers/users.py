from typing import List
from fastapi import APIRouter, HTTPException, status, Depends
from sqlalchemy.orm import Session
from app.schemas import user_shem
from app.service import crud
from app.database.database import get_db

router = APIRouter()


# Роут для создания нового пользователя
@router.post("/", response_model=user_shem.UserBase, status_code=status.HTTP_201_CREATED)
def create_user(user: user_shem.UserCreate, db: Session = Depends(get_db)):
    """
    Создание нового пользователя.
    """
    db_user = crud.get_user_by_email(db, email=str(user.email))
    if db_user:
        raise HTTPException(status_code=400, detail="Email already registered")

    return crud.create_user(db=db, user=user)


# Роут для получения списка всех пользователей
@router.get("/", response_model=List[user_shem.UserBase])
def read_users(db: Session = Depends(get_db)):
    """
    Получение списка всех пользователей.
    """
    return crud.get_users(db=db)


# Роут для получения пользователя по его ID
@router.get("/{user_id}", response_model=user_shem.UserBase)
def read_user(user_id: int, db: Session = Depends(get_db)):
    """
    Получение пользователя по его ID.
    """
    db_user = crud.get_user(db=db, user_id=user_id)
    if db_user is None:
        raise HTTPException(status_code=404, detail="User not found")
    return db_user


# Роут для обновления существующего пользователя
@router.put("/{user_id}", response_model=user_shem.UserBase)
def update_user(user_id: int, user_data: user_shem.UserUpdate, db: Session = Depends(get_db)):
    """
    Обновление существующего пользователя по ID.
    """
    db_user = crud.get_user(db, user_id=user_id)
    if not db_user:
        raise HTTPException(status_code=404, detail="User not found")

    updated_user = crud.update_user(db=db, db_user=db_user, user_data=user_data)
    return updated_user

#####
# Роут для удаления пользователя
@router.delete("/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_user(user_id: int, db: Session = Depends(get_db)):
    """
    Удаление пользователя по ID.
    """
    db_user = crud.get_user(db=db, user_id=user_id)
    if not db_user:
        raise HTTPException(status_code=404, detail="User not found")
    crud.delete_user(db=db, user_id=user_id)
    return {"message": "User deleted successfully"}

