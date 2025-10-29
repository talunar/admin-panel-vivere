# from sqlalchemy.orm import Session
# from app.models.models import Trainer
# from app.schemas import schemas
#
#
# def get_trainer(db: Session, trainer_id: int):
#     return db.query(Trainer).filter(Trainer.id == trainer_id).first()
#
#
# def get_trainers(db: Session, skip: int = 0, limit: int = 100):
#     return db.query(Trainer).offset(skip).limit(limit).all()
#
#
# def create_trainer(db: Session, trainer: schemas.TrainerCreate):
#     db_trainer = Trainer(**trainer.model_dump())
#     db.add(db_trainer)
#     db.commit()
#     db.refresh(db_trainer)
#     return db_trainer
#
#
# def update_trainer(db: Session, db_trainer: Trainer, trainer_data: schemas.TrainerUpdate):
#     for field, value in trainer_data.model_dump(exclude_unset=True).items():
#         setattr(db_trainer, field, value)
#     db.add(db_trainer)
#     db.commit()
#     db.refresh(db_trainer)
#     return db_trainer
#
#
# def delete_trainer(db: Session, trainer_id: int):
#     db_trainer = db.query(Trainer).filter(Trainer.id == trainer_id).first()
#     if db_trainer:
#         db.delete(db_trainer)
#         db.commit()
#     return db_trainer
#
#
# def add_trainer_to_user(db: Session, user_id: int, trainer_id: int):
#     db_user = get_user(db, user_id)
#     if not db_user:
#         return None
#     db_user.trainer_id = trainer_id
#     db.add(db_user)
#     db.commit()
#     db.refresh(db_user)
#     return db_user
