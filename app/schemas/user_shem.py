from pydantic import BaseModel, EmailStr
from typing import List, Optional
from datetime import date


# описываем, как будут выглядить данные
class UserParamsBase(BaseModel):
    weight: Optional[float] = None
    height: Optional[int] = None
    age: Optional[int] = None


# базовая схема по юзеру, без параметров
class UserBase(BaseModel):
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    birthdate: Optional[date] = None
    email: EmailStr

    class Config:
        orm_mode = True  # В старых версиях FastAPI.
        from_attributes = True  # В новых версиях FastAPI, более предпочтительно.


# создаем юзера
class UserCreate(UserBase):
    pass


# меняем данные по юзеру
class UserUpdate(BaseModel):
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    birthdate: Optional[date] = None
    email: EmailStr


# задаем параметры
class UserParamsCreate(UserParamsBase):
    pass


# # базовая схема тренера
# class TrainerBase(BaseModel):
#     first_name: str
#     last_name: str
#     email: EmailStr

# # заводим тренера
# class TrainerCreate(TrainerBase):
#     pass
#
# # для апдейта тренера пользователю
# class TrainerUpdate(BaseModel):
#     first_name: Optional[str] = None
#     last_name: Optional[str] = None
#     email: Optional[EmailStr] = None
#
# # выыводим данные юзера и какой ему тренер назначен (если он есть)
# class User(UserBase):
#     id: int
#     trainer_id: Optional[int] = None
#
#     class Config:
#         from_attributes = True
#
# # выыводим данные тренера и юзера
# class Trainer(TrainerBase):
#     id: int
#     users: List["User"] = []
#
#     class Config:
#         from_attributes = True

