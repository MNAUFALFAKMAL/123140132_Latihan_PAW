import os
from typing import Literal
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field, ValidationError
import httpx

load_dotenv()
MODE = os.environ.get("LLM_MODE", "tiruan")
LLM_BASE_URL = os.environ.get("LLM_BASE_URL", "http://localhost:11434/v1")
LLM_MODEL = os.environ.get("LLM_MODEL", "llama3.2")
LLM_API_KEY = os.environ.get("LLM_API_KEY", "")

app = FastAPI(title="API Ringkas")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:5173"],
    allow_methods=["*"],
    allow_headers=["*"],
)


# TODO 1: model TeksIn (teks 50 sampai 4000 + 100*A karakter) dan Ringkasan
# A = digit terakhir NIM 123140132 = 2
# 4000 + 100*2 = 4200
MAKS_TEKS = 4000 + 100 * 2  # 4200


class TeksIn(BaseModel):
    teks: str = Field(min_length=50, max_length=MAKS_TEKS)


# Kategori untuk ringkasan (Literal)
KategoriRingkasan = Literal["akademik", "organisasi", "olahraga", "seminar", "lainnya"]


class Ringkasan(BaseModel):
    poin: list[str] = Field(min_length=1, max_length=3)
    kategori: KategoriRingkasan


# Contoh Ringkasan untuk mode tiruan
CONTOH_RINGKASAN = Ringkasan(
    poin=[
        "Pengumuman tentang jadwal UTS Basis Data semester ganjil.",
        "Ujian dilaksanakan pada hari Rabu, 23 Oktober 2026 di ruang Labkom.",
        "Mahasiswa wajib membawa KTM dan alat tulis sendiri.",
    ],
    kategori="akademik",
)


@app.get("/")
def beranda():
    return {"pesan": "API Ringkas berjalan", "mode": MODE}


@app.post("/ringkas", response_model=Ringkasan)
async def ringkas(data: TeksIn):
    if MODE == "tiruan":
        # Mode tiruan: kembalikan contoh tanpa memanggil LLM
        return CONTOH_RINGKASAN

    # Mode sungguhan: panggil LLM via tanya_llm
    sistem = (
        "Anda adalah asisten yang merangkum pengumuman kampus menjadi 1-3 poin singkat "
        "dan menentukan kategorinya. Kategori harus salah satu dari: akademik, organisasi, "
        "olahraga, seminar, lainnya. Balas HANYA dengan JSON valid sesuai skema: "
        '{"poin": ["..."], "kategori": "..."}'
    )
    try:
        hasil = await tanya_llm(sistem, data.teks)
        return hasil
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=502, detail=f"Gagal memanggil layanan AI: {e}")


async def tanya_llm(sistem: str, isi: str) -> Ringkasan:
    """Panggil LLM dan validasi hasilnya jadi Ringkasan."""
    headers = {"Content-Type": "application/json"}
    if LLM_API_KEY:
        headers["Authorization"] = f"Bearer {LLM_API_KEY}"

    payload = {
        "model": LLM_MODEL,
        "messages": [
            {"role": "system", "content": sistem},
            {"role": "user", "content": isi},
        ],
        "temperature": 0.2,
        "response_format": {"type": "json_object"},
    }

    async with httpx.AsyncClient(timeout=30.0) as client:
        resp = await client.post(
            f"{LLM_BASE_URL}/chat/completions", headers=headers, json=payload
        )
        resp.raise_for_status()
        data = resp.json()

    konten = data["choices"][0]["message"]["content"]
    try:
        return Ringkasan.model_validate_json(konten)
    except ValidationError as e:
        raise HTTPException(status_code=502, detail=f"Respons LLM tidak valid: {e}")
