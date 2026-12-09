from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session

from app.database import Base, engine, get_db
from app.models import Matkul
from app.schemas import MatkulCreate, MatkulResponse

Base.metadata.create_all(bind=engine)

app = FastAPI(title="API KRS dengan PostgreSQL")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:3003"],
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
def beranda():
    return {"pesan": "API KRS dengan PostgreSQL berjalan"}


@app.get("/matkul", response_model=list[MatkulResponse])
def daftar_matkul(db: Session = Depends(get_db)):
    matkuls = db.query(Matkul).all()
    return matkuls


@app.post("/matkul", response_model=MatkulResponse, status_code=status.HTTP_201_CREATED)
def tambah_matkul(matkul_data: MatkulCreate, db: Session = Depends(get_db)):
    existing = db.query(Matkul).filter(Matkul.kode == matkul_data.kode).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Kode mata kuliah sudah digunakan",
        )
    matkul = Matkul(**matkul_data.model_dump())
    db.add(matkul)
    db.commit()
    db.refresh(matkul)
    return matkul
