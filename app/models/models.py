import datetime
from sqlalchemy import Column, Integer, String, Float, DateTime,ForeignKey, Boolean
from sqlalchemy.orm import relationship
from app.database.database import Base

# модель юзеров
class User(Base):
    __tablename__ = "user"
    id = Column(Integer, primary_key=True, index=True)
    first_name = Column(String)
    last_name = Column(String)
    birthdate = Column(DateTime)
    email = Column(String, unique=True, index=True)
    is_activate = Column(Boolean, default=True)
    cdate = Column (DateTime, default=datetime.datetime.now())
    mdate = Column (DateTime)
    # `uselist=False` указывает на связь "один к одному" (один пользователь имеет только один набор параметров)
    user_param = relationship("UserParams", back_populates="user", uselist=False)

class UserParams(Base):
    __tablename__ = "user_param"
    id = Column(Integer, primary_key=True, index=True)
    weight = Column(Float)
    height = Column(Integer)
    age = Column(Integer)
    # Добавляем ForeignKey для связи с таблицей users
    user_id = Column(Integer, ForeignKey("user.id"))

    user = relationship("User", back_populates="user_param")


class Category(Base):
    __tablename__ = "category"

    id = Column(Integer, primary_key=True)
    title = Column(String, unique=True, index=True)
    is_main_screen = Column(Boolean, default=False)
    cdate = Column(DateTime, default=datetime.datetime.now(), doc="create date")
    mdate = Column(DateTime, doc="update date")
    ddate = Column(DateTime, doc="delete date")
    cuser = Column(Integer, ForeignKey("user.id"), doc="create user")
    muser = Column(Integer, ForeignKey("user.id"), doc="update user")
    duser = Column(Integer, ForeignKey("user.id"), doc="delete user")

# модель тренеров
#class Trainer(Base):
    # __tablename__ = "trainers"
    # id = Column(Integer, primary_key=True, index=True)
    # first_name = Column(String)
    # last_name = Column(String)
    # email = Column(String, unique=True, index=True)

   # users = relationship("User", back_populates="trainer")