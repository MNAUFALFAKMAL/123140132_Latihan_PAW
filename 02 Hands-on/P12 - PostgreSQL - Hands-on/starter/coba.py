from app.database import SessionLocal
from app.models import Matkul


def main():
    db = SessionLocal()
    try:
        # Filter mata kuliah dengan SKS = 3, urutkan berdasarkan nama ascending
        matkuls = (
            db.query(Matkul).filter(Matkul.sks == 3).order_by(Matkul.nama.asc()).all()
        )

        print("Mata kuliah dengan SKS 3 (urut nama):")
        print("-" * 50)
        if not matkuls:
            print("(tidak ada data)")
        for mk in matkuls:
            print(f"ID: {mk.id} | Kode: {mk.kode} | Nama: {mk.nama} | SKS: {mk.sks}")
        print("-" * 50)
        print(f"Total: {len(matkuls)} mata kuliah")
    finally:
        db.close()


if __name__ == "__main__":
    main()
