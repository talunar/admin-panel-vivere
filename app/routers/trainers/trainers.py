from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session
from app.schemas import user_shem
from app.service import crud
from app.database.database import get_db

router = APIRouter(prefix="/admin/trainers", tags=["admin trainers"])

@router.post("/", response_model=schemas.User)
def add_trainer_to_user(user_id: int, trainer_id: int, db: Session = Depends(get_db)):
    db_user = crud.add_trainer_to_user(db, user_id, trainer_id)
    if not db_user:
        raise HTTPException(status_code=404, detail="User or Trainer not found")
    return db_user