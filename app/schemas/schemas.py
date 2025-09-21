from datetime import date, datetime
from pydantic import BaseModel, ConfigDict, EmailStr, computed_field, field_validator
from typing import Optional


# Схема параметров пользователя. Вынесено отдельно из UserBase
class UserParamsBase(BaseModel):
    weight: Optional[float] = None
    height: Optional[int] = None

    @field_validator('weight')
    def validate_weight(cls, v):
        if v is not None and v <= 0:
            raise ValueError('Вес не может быть отрицательным числом')
        return v

    @field_validator('height')
    def validate_height(cls, v):
        if v is not None and v <= 0:
            raise ValueError('Рост не может быть отрицательным числом')
        return v

# Схема пользователя
class UserBase(BaseModel):
    first_name: str
    last_name: str
    birthdate: date
    email: EmailStr
    gender: Optional[str] = None
    user_params: Optional[UserParamsBase] = None

    @field_validator('first_name', 'last_name')
    def validate_name_not_empty(cls, v):
        if not v or not v.strip():
            raise ValueError('Имя и фамилия не могут быть пустыми')
        return v

    @field_validator('birthdate')
    def validate_birthdate_not_in_future(cls, v):
        if v >= date.today():
            raise ValueError('Укажите корректную дату рождения')
        return v

    @field_validator('gender')
    def validate_gender(cls, v):
        if v is not None and v.lower() not in ['male', 'female','муж', 'жен']:
            raise ValueError('Некорректное значение. Укажите, пожалуйста:  male, female, муж, жен')
        return v

class UserCreate(UserBase):
    user_params: Optional[UserParamsBase] = None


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
    cdate: Optional[datetime] = None
    mdate: Optional[datetime] = None
    user_params: Optional[UserParams] = None

    @computed_field
    @property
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

