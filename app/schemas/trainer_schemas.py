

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

