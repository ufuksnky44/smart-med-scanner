from fastapi import FastAPI, Depends
from fastapi.middleware.cors import CORSMiddleware 
from sqlalchemy.orm import Session

from . import models, auth, history
from .database import engine, get_db

models.Base.metadata.create_all(bind=engine)

app = FastAPI(title="Smart Med Scanner API")

# Tarayıcılardan (Chrome/Edge) gelen istekleri kabul etme ayarı
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], 
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(history.router)

@app.get("/")
def read_root():
    return {"mesaj": "Yapay Zeka Sunucusu Aktif ve Calisiyor!"}

# YENİ: Yönetici paneli için istatistikleri sayan fonksiyon
@app.get("/admin/stats")
def get_admin_stats(db: Session = Depends(get_db)):
    total_users = db.query(models.User).count()
    total_searches = db.query(models.SearchHistory).count()
    
    return {
        "total_users": total_users,
        "total_searches": total_searches
    }