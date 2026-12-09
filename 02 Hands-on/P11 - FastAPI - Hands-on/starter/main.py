from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

app = FastAPI(title="API KRS")

# CORS untuk Next.js P7 (soal 1.4 / tingkat 3)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:3003"],
    allow_methods=["*"],
    allow_headers=["*"],
)

DATA: list[dict] = [
    {"kode": "IF25-22014", "nama": "Pengembangan Aplikasi Web", "sks": 3},
    {"kode": "IF25-22017", "nama": "Pengembangan Aplikasi Mobile", "sks": 3},
    {"kode": "IF25-21012", "nama": "Basis Data", "sks": 3},
    {"kode": "IF25-21099", "nama": "Kerja Praktik", "sks": 2},
]

# NIM: 123140132 -> A = 2, batas default = 5 + A = 7
BATAS_SKS_DEFAULT = 7


@app.get("/")
def beranda():
    return {"pesan": "API KRS berjalan"}


# TODO 1: GET /matkul dengan query sks (opsional) dan batas (bawaan 5 + A)
@app.get("/matkul")
def daftar_matkul(sks: int | None = None, batas: int = BATAS_SKS_DEFAULT):
    hasil = [m for m in DATA if sks is None or m["sks"] == sks]
    return hasil[:batas]


# TODO 2: GET /matkul/{kode}, 404 bila tidak ada
@app.get("/matkul/{kode}")
def detail_matkul(kode: str):
    for m in DATA:
        if m["kode"] == kode:
            return m
    raise HTTPException(status_code=404, detail="Mata kuliah tidak ditemukan")


# Endpoint tambahan: GET /halo/{nama}
@app.get("/halo/{nama}")
def halo(nama: str):
    return {"pesan": f"Halo, {nama}"}


# TODO 3: model MatkulIn dan POST /matkul (201, 409 bila kode sudah ada)
class MatkulIn(BaseModel):
    kode: str = Field(pattern=r"^IF\d{2}-\d{5}$")
    nama: str = Field(min_length=3)
    sks: int = Field(ge=1, le=6)


class MatkulOut(MatkulIn):
    id: int


@app.post("/matkul", response_model=MatkulOut, status_code=201)
def tambah_matkul(m: MatkulIn):
    for existing in DATA:
        if existing["kode"] == m.kode:
            raise HTTPException(
                status_code=409, detail="Kode mata kuliah sudah digunakan"
            )
    baru = {"id": len(DATA) + 1, **m.model_dump()}
    DATA.append(baru)
    return baru


# TODO 4: PUT /matkul/{kode} dan DELETE /matkul/{kode} (204)
@app.put("/matkul/{kode}")
def ubah_matkul(kode: str, m: MatkulIn):
    for i, existing in enumerate(DATA):
        if existing["kode"] == kode:
            if m.kode != kode:
                for other in DATA:
                    if other["kode"] == m.kode:
                        raise HTTPException(
                            status_code=409, detail="Kode mata kuliah sudah digunakan"
                        )
            DATA[i] = {"id": existing["id"], **m.model_dump()}
            return DATA[i]
    raise HTTPException(status_code=404, detail="Mata kuliah tidak ditemukan")


@app.delete("/matkul/{kode}", status_code=204)
def hapus_matkul(kode: str):
    for i, existing in enumerate(DATA):
        if existing["kode"] == kode:
            DATA.pop(i)
            return
    raise HTTPException(status_code=404, detail="Mata kuliah tidak ditemukan")


# TODO tingkat 3: CORSMiddleware untuk http://localhost:3000
