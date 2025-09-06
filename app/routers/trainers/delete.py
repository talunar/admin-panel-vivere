from fastapi import APIRouter, HTTPException, Depends, status
from sqlalchemy.orm import Session
from app.service import crud
from app.database.database import get_db

router = APIRouter()

@router.delete("/{trainer_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_trainer(trainer_id: int, db: Session = Depends(get_db)):
    db_trainer = crud.get_trainer(db, trainer_id=trainer_id)
    if not db_trainer:
        raise HTTPException(status_code=404, detail="Trainer not found")
    crud.delete_trainer(db=db, trainer_id=trainer_id)
    return {"message": "Trainer deleted successfully"}