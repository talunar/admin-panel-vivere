from datetime import date, datetime
from pydantic import BaseModel, ConfigDict, EmailStr, computed_field
from typing import Optional


# Схема параметров пользователя. Вынесено отдельно из UserBase
class UserParamsBase(BaseModel):
    weight: Optional[float] = None
    height: Optional[int] = None

# Схема пользователя
class UserBase(BaseModel):
    first_name: str
    last_name: str
    birthdate: date
    email: EmailStr
    user_params: Optional[UserParamsBase] = None


class UserParamsCreate(UserParamsBase):
    pass


class UserCreate(UserBase):
    user_params: Optional[UserParamsCreate] = None


class UserUpdate(BaseModel):
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    birthdate: Optional[date] = None
    email: Optional[EmailStr] = None
    user_params: Optional[UserParamsBase] = None


# Нужно для ответа клиенту, определяет, какие данные отдает api по параметрам
class UserParams(UserParamsBase):
    id: int
    user_id: int

    model_config = ConfigDict(from_attributes=True)


# Нужно для ответа клиенту, определяет, какие данные отдает api
class User(UserBase):
    id: int
    first_name: str
    last_name: str
    birthdate: date
    email: EmailStr
    is_activate: bool
    cdate: Optional[datetime] = None
    mdate: Optional[datetime] = None
    user_params: Optional[UserParams] = None

    @computed_field
    def age(self) -> Optional[int]:
        if self.birthdate:
            today = date.today()
            return today.year - self.birthdate.year - \
                   ((today.month, today.day) < (self.birthdate.month, self.birthdate.day))
        return None

    model_config = ConfigDict(from_attributes=True)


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

