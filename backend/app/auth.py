from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from passlib.context import CryptContext
import jwt
from datetime import datetime, timedelta
from . import models, schemas, database
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

# Gizli Anahtar ve Token Ayarları (Gerçek projelerde bu gizli anahtar .env dosyasında saklanır)
SECRET_KEY = "benim_cok_gizli_anahtarim_123"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60 # Token 1 saat geçerli olsun

router = APIRouter(prefix="/auth", tags=["Kullanici Islemleri"])
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# (Bu kısım zaten var olan kayıt fonksiyonumuz)
@router.post("/register")
def register_user(user: schemas.UserCreate, db: Session = Depends(database.get_db)):
    db_user = db.query(models.User).filter(models.User.username == user.username).first()
    if db_user:
        raise HTTPException(status_code=400, detail="Bu kullanici adi zaten alinmis.")
    
    hashed_password = pwd_context.hash(user.password)
    new_user = models.User(username=user.username, password_hash=hashed_password)
    
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    
    return {"mesaj": "Kullanici basariyla olusturuldu", "kullanici_adi": new_user.username}

# YENİ EKLENEN KISIM: Giriş Yapma (Login) ve Token Üretme
@router.post("/login")
def login(user: schemas.UserCreate, db: Session = Depends(database.get_db)):
    # 1. Kullanıcıyı veri tabanında bul
    db_user = db.query(models.User).filter(models.User.username == user.username).first()
    
    # 2. Kullanıcı yoksa veya şifre yanlışsa hata ver
    if not db_user or not pwd_context.verify(user.password, db_user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Kullanici adi veya sifre hatali",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    # 3. Şifre doğruysa JWT Token oluştur
    expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode = {"sub": db_user.username, "role": db_user.role, "exp": expire}
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    
    return {"access_token": encoded_jwt, "token_type": "bearer"}

# Swagger UI'da otomatik kilit (Authorize) butonu çıkmasını sağlar
security = HTTPBearer()

# KAPIDA BEKLEYEN GÜVENLİK GÖREVLİSİ FONKSİYONU
def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security), db: Session = Depends(database.get_db)):
    try:
        # Token'ı çöz ve içindeki kullanıcı adını (sub) al
        payload = jwt.decode(credentials.credentials, SECRET_KEY, algorithms=[ALGORITHM])
        username: str = payload.get("sub")
        if username is None:
            raise HTTPException(status_code=401, detail="Kimlik doğrulanamadı")
    except:
        raise HTTPException(status_code=401, detail="Geçersiz veya süresi dolmuş token")
    
    # Kullanıcıyı veri tabanında bul
    user = db.query(models.User).filter(models.User.username == username).first()
    if user is None:
        raise HTTPException(status_code=401, detail="Kullanici bulunamadi")
    
    return user

# SADECE TOKEN'I OLANLARIN GİREBİLECEĞİ KORUMALI UÇ NOKTA
@router.get("/me")
def get_my_profile(current_user: models.User = Depends(get_current_user)):
    return {
        "mesaj": "Gizli bilgilere erisim basarili!",
        "kullanici_adi": current_user.username,
        "yetki_seviyesi": current_user.role
    }