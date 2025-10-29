from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session
from app.schemas import user_shem
from app.service import crud
from app.database.database import get_db

router = APIRouter()


@router.put("/{trainer_id}", response_model=schemas.Trainer)
def update_trainer(trainer_id: int, trainer_data: schemas.TrainerUpdate, db: Session = Depends(get_db)):
    db_trainer = crud.get_trainer(db, trainer_id=trainer_id)
    if not db_trainer:
        raise HTTPException(status_code=404, detail="Trainer not found")

    updated_trainer = crud.update_trainer(db=db, db_trainer=db_trainer, trainer_data=trainer_data)
    return updated_trainer
