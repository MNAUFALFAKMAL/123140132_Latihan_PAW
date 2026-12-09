"""Versi percobaan soal 2.4: db.commit() sengaja dihilangkan.

Tujuannya untuk membuktikan bahwa tanpa commit, perubahan hanya ada di
session SQLAlchemy dan tidak pernah ditulis permanen ke PostgreSQL.
"""

from app.database import SessionLocal
from app.models import Matkul

KODE = "IF25-21034"
NAMA = "Uji Tanpa Commit"
SKS = 3


def main():
    db = SessionLocal()
    try:
        matkul = Matkul(kode=KODE, nama=NAMA, sks=SKS)
        db.add(matkul)

        # db.commit()  <-- dihilangkan untuk percobaan

        print("db.add() sudah dipanggil, db.commit() tidak dipanggil.")
        print("Data masih menunggu di session, belum masuk ke tabel.")
    finally:
        db.close()
        print("Session ditutup. Perubahan yang belum di-commit dibatalkan (rollback).")


if __name__ == "__main__":
    main()
