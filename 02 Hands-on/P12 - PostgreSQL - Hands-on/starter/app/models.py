from sqlalchemy import Column, Integer, String, Text
from app.database import Base


class Matkul(Base):
    __tablename__ = "matkul"

    id = Column(Integer, primary_key=True)
    kode = Column(String(12), unique=True, nullable=False)
    nama = Column(Text, nullable=False)
    sks = Column(Integer, nullable=False)
    deskripsi = Column(Text, nullable=True)

    def __repr__(self):
        return f"<Matkul(kode='{self.kode}', nama='{self.nama}', sks={self.sks})>"
