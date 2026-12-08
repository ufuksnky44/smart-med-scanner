from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from typing import List
from . import models, schemas, database
from .auth import get_current_user
from .ai_engine import generate_medicine_summary # YENİ EKLENDİ

router = APIRouter(prefix="/history", tags=["Arama Gecmisi"])

@router.post("/", response_model=schemas.SearchResponse)
def add_search_history(
    search: schemas.SearchCreate, 
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(get_current_user)
):
    # YENİ: Kullanıcıdan gelen "ai_summary" boşsa, yapay zeka modelimizi çalıştır
    summary = search.ai_summary
    if not summary or summary.strip() == "":
        summary = generate_medicine_summary(search.scanned_medicine_name)

    new_search = models.SearchHistory(
        user_id=current_user.id,
        scanned_medicine_name=search.scanned_medicine_name,
        ai_summary=summary # Yapay zeka çıktısını kaydet
    )
    db.add(new_search)
    db.commit()
    db.refresh(new_search)
    return new_search

@router.get("/", response_model=List[schemas.SearchResponse])
def get_my_history(
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(get_current_user)
):
    history = db.query(models.SearchHistory).filter(models.SearchHistory.user_id == current_user.id).all()
    return history