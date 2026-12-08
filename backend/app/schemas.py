from pydantic import BaseModel
from datetime import datetime

# Mevcut kullanıcı şeması
class UserCreate(BaseModel):
    username: str
    password: str

# YENİ EKLENEN: Arama kaydetme şeması (Flutter'dan gelecek veri)
class SearchCreate(BaseModel):
    scanned_medicine_name: str
    ai_summary: str

# YENİ EKLENEN: Aramaları listeleme şeması (Flutter'a gidecek veri)
class SearchResponse(BaseModel):
    id: int
    scanned_medicine_name: str
    ai_summary: str
    timestamp: datetime

    class Config:
        from_attributes = True
