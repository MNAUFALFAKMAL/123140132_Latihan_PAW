from fastapi import Depends, FastAPI, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Matkul
from app.schemas import MatkulCreate, MatkulResponse

app = FastAPI(title="API KRS dengan PostgreSQL")

# CORS disamakan dengan P11, ditambah port 3003 kalau Next.js pindah port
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
    hasil = db.execute(select(Matkul).order_by(Matkul.kode))
    return hasil.scalars().all()


@app.post("/matkul", response_model=MatkulResponse, status_code=status.HTTP_201_CREATED)
def tambah_matkul(data: MatkulCreate, db: Session = Depends(get_db)):
    matkul = Matkul(**data.model_dump())
    db.add(matkul)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Kode mata kuliah {data.kode} sudah ada",
        )
    db.refresh(matkul)
    return matkul


@app.put("/matkul/{kode}", response_model=MatkulResponse)
def ubah_matkul(kode: str, data: MatkulCreate, db: Session = Depends(get_db)):
    matkul = db.execute(select(Matkul).where(Matkul.kode == kode)).scalar_one_or_none()
    if matkul is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Kode mata kuliah {kode} tidak ditemukan",
        )

    matkul.nama = data.nama
    matkul.sks = data.sks
    matkul.deskripsi = data.deskripsi
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Kode mata kuliah {data.kode} sudah ada",
        )
    db.refresh(matkul)
    return matkul


@app.delete("/matkul/{kode}", status_code=status.HTTP_204_NO_CONTENT)
def hapus_matkul(kode: str, db: Session = Depends(get_db)):
    matkul = db.execute(select(Matkul).where(Matkul.kode == kode)).scalar_one_or_none()
    if matkul is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Kode mata kuliah {kode} tidak ditemukan",
        )
    db.delete(matkul)
    db.commit()
    return None
