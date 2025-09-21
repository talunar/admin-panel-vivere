from sqlalchemy.orm import Session, joinedload
from app.models import models
from app.schemas import user_shem
import datetime

def get_user(db: Session, user_id: int):
    return db.query(models.User).filter(models.User.id == user_id).first()

def get_user_by_email(db: Session, email: str):
    return db.query(models.User).filter(models.User.email == email).first()

def get_users(db: Session, skip: int = 0, limit: int = 100):
    return db.query(models.User).offset(skip).limit(limit).all()

def create_user(db: Session, user: user_shem.UserCreate):
    # Извлекаем user_params из Pydantic-схемы
    user_data = user.model_dump(exclude_unset=True)
    user_params_data = user_data.pop("user_params", None)

    # Создаём объект пользователя без параметров
    db_user = models.User(**user_data)
    db.add(db_user)
    db.commit()
    db.refresh(db_user)

    # Если параметры были переданы, создаём их и связываем с пользователем
    if user_params_data:
        db_user_params = models.UserParams(**user_params_data, user_id=db_user.id)
        db.add(db_user_params)
        db.commit()
        db.refresh(db_user_params)

    return db_user

def update_user(db: Session, db_user: models.User, user_data: user_shem.UserUpdate):
    for field, value in user_data.model_dump(exclude_unset=True).items():
        # Преобразование birthdate из date в datetime перед присвоением
        if field == "birthdate" and value:
            setattr(db_user, field, datetime.datetime.combine(value, datetime.time()))
        else:
            setattr(db_user, field, value)
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user

def delete_user(db: Session, user_id: int):
    db_user = db.query(models.User).filter(models.User.id == user_id).first()
    if db_user:
        db.delete(db_user)
        db.commit()
        return True
    return False

