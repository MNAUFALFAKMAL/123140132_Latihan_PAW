"""Menambahkan satu mata kuliah baru lewat SQLAlchemy.

Dijalankan berulang kali tidak akan membuat data dobel, karena kode
mata kuliah dicek dulu sebelum INSERT.
"""

from app.database import SessionLocal
from app.models import Matkul

KODE = "IF25-21033"
NAMA = "Pemrograman Web Lanjut"
SKS = 3


def main():
    db = SessionLocal()
    try:
        sudah_ada = db.query(Matkul).filter(Matkul.kode == KODE).first()
        if sudah_ada:
            print(f"Lewati: {KODE} sudah ada di database (id={sudah_ada.id}).")
            return

        matkul = Matkul(kode=KODE, nama=NAMA, sks=SKS)
        db.add(matkul)
        db.commit()
        db.refresh(matkul)
        print(
            f"Tersimpan: {matkul.kode} - {matkul.nama} ({matkul.sks} SKS), id={matkul.id}"
        )

        jumlah = db.query(Matkul).filter(Matkul.kode == KODE).count()
        print(f"Jumlah baris dengan kode {KODE}: {jumlah}")
    except Exception as galat:
        db.rollback()
        print(f"Gagal menyimpan: {galat}")
    finally:
        db.close()


if __name__ == "__main__":
    main()
