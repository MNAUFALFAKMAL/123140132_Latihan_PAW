"""Menyusun PDF laporan 123140132_TUGAS3_PEMWEB.pdf dari tangkapan layar asli."""

from pathlib import Path

from fpdf import FPDF

BASE = Path(__file__).resolve().parent
KELUARAN = BASE.parent.parent / "123140132_TUGAS3_PEMWEB.pdf"

BIRU = (23, 87, 159)
GELAP = (31, 41, 55)
ABU = (107, 114, 128)


class Laporan(FPDF):
    def header(self):
        if self.page_no() == 1:
            return
        self.set_font("Helvetica", "", 8)
        self.set_text_color(*ABU)
        self.cell(
            0,
            5,
            "123140132 - Tugas 3 Pemrograman Aplikasi Web - Website UTS dengan PostgreSQL",
            align="R",
        )
        self.ln(6)
        self.set_draw_color(230, 232, 236)
        self.line(self.l_margin, self.get_y(), self.w - self.r_margin, self.get_y())
        self.ln(4)

    def footer(self):
        if self.page_no() == 1:
            return
        self.set_y(-15)
        self.set_font("Helvetica", "", 8)
        self.set_text_color(*ABU)
        self.cell(0, 5, f"Halaman {self.page_no()}", align="C")


def judul(pdf, teks, ukuran=15):
    if pdf.get_y() > 195:
        pdf.add_page()
    pdf.ln(2)
    pdf.set_font("Helvetica", "B", ukuran)
    pdf.set_text_color(*BIRU)
    pdf.multi_cell(pdf.epw, 7, teks)
    pdf.set_text_color(*GELAP)
    pdf.ln(1.5)


def paragraf(pdf, teks, ukuran=10):
    pdf.set_font("Helvetica", "", ukuran)
    pdf.set_text_color(*GELAP)
    pdf.multi_cell(pdf.epw, 5.4, teks)
    pdf.ln(1.5)


def butir(pdf, teks, ukuran=10):
    pdf.set_font("Helvetica", "", ukuran)
    pdf.set_text_color(*GELAP)
    pdf.set_x(pdf.l_margin + 3)
    pdf.multi_cell(pdf.epw - 3, 5.2, f"- {teks}")


def kode(pdf, teks, ukuran=8):
    import math

    pdf.set_font("Courier", "", ukuran)
    tinggi = 4.4
    baris = teks.rstrip("\n").split("\n")
    jumlah_baris = sum(
        max(1, math.ceil(pdf.get_string_width(b) / pdf.epw)) for b in baris
    )
    # Kalau blok tidak muat di sisa halaman, pindah halaman dulu supaya
    # tidak menyisakan beberapa baris sendirian di halaman berikutnya.
    if pdf.get_y() + jumlah_baris * tinggi > pdf.h - pdf.b_margin:
        pdf.add_page()

    pdf.set_fill_color(245, 246, 248)
    pdf.set_text_color(*GELAP)
    for b in baris:
        pdf.cell(pdf.epw, tinggi, b, fill=True, new_x="LMARGIN", new_y="NEXT")
    pdf.ln(2)
    pdf.set_font("Helvetica", "", 10)


def rasio_gambar(nama):
    from PIL import Image

    with Image.open(BASE / f"{nama}.png") as im:
        return im.height / im.width


def gambar(pdf, nama, keterangan, lebar=170):
    berkas = BASE / f"{nama}.png"
    if not berkas.exists():
        paragraf(pdf, f"[tangkapan {nama} belum tersedia]")
        return

    rasio = rasio_gambar(nama)
    # Sisakan ruang untuk keterangan gambar di bawahnya
    tersedia = pdf.h - pdf.b_margin - pdf.get_y() - 16
    if tersedia < 60:
        pdf.add_page()
        tersedia = pdf.h - pdf.b_margin - pdf.get_y() - 16

    lebar_pakai = min(lebar, pdf.epw, tersedia / rasio)
    pdf.image(str(berkas), w=lebar_pakai)
    if lebar_pakai < lebar - 1:
        pdf.set_x(pdf.l_margin + (pdf.epw - lebar_pakai) / 2)
    pdf.set_font("Helvetica", "I", 8)
    pdf.set_text_color(*ABU)
    pdf.multi_cell(pdf.epw, 4.2, keterangan)
    pdf.set_text_color(*GELAP)
    pdf.ln(3)


def bagian_gambar(pdf, teks_judul, nama, keterangan, lebar=165):
    """Judul bagian dan gambar harus berada di halaman yang sama."""
    # Sisakan minimal 75 mm supaya gambar tidak jadi sangat kecil
    if pdf.h - pdf.b_margin - pdf.get_y() < 95:
        pdf.add_page()
    judul(pdf, teks_judul)
    gambar(pdf, nama, keterangan, lebar)


def tabel_data(pdf, kepala, baris, lebar_kolom, ukuran=9):
    pdf.set_font("Helvetica", "B", ukuran)
    pdf.set_fill_color(*BIRU)
    pdf.set_text_color(255, 255, 255)
    for teks, lebar in zip(kepala, lebar_kolom):
        pdf.cell(lebar, 6.5, f" {teks}", border=1, fill=True)
    pdf.ln()
    pdf.set_text_color(*GELAP)
    pdf.set_font("Helvetica", "", ukuran)
    for i, isi in enumerate(baris):
        if pdf.get_y() > 250:
            pdf.add_page()
        pdf.set_fill_color(248, 249, 251) if i % 2 == 0 else pdf.set_fill_color(
            255, 255, 255
        )
        for teks, lebar in zip(isi, lebar_kolom):
            pdf.cell(lebar, 6, f" {teks}", border=1, fill=True)
        pdf.ln()
    pdf.ln(3)


def halaman_judul(pdf):
    pdf.add_page()
    pdf.ln(18)
    pdf.set_font("Helvetica", "B", 11)
    pdf.set_text_color(*BIRU)
    pdf.cell(0, 6, "LAPORAN TUGAS 3", align="C")
    pdf.ln(7)
    pdf.set_font("Helvetica", "B", 19)
    pdf.cell(0, 10, "Website UTS dengan PostgreSQL", align="C")
    pdf.ln(9)
    pdf.set_font("Helvetica", "", 11)
    pdf.set_text_color(*GELAP)
    pdf.cell(0, 6, "IF25-22014 Pengembangan Aplikasi Web", align="C")
    pdf.ln(6)
    pdf.cell(0, 6, "Tema: Agenda Kegiatan Kampus ITERA", align="C")
    pdf.ln(18)

    pdf.set_font("Helvetica", "", 11)
    for label, isi in [
        ("Nama", "Muhammad Naufal Fikri Akmal"),
        ("NIM", "123140132"),
        ("Kelas", "RA"),
        ("Program Studi", "Teknik Informatika, Institut Teknologi Sumatera"),
        ("Repo latihan", "https://github.com/MNAUFALFAKMAL/123140132_Latihan_PAW"),
        ("Repo website UTS", "https://github.com/MNAUFALFAKMAL/uts-paw"),
        ("Basis data", "uts_123140132 (PostgreSQL)"),
    ]:
        pdf.set_font("Helvetica", "B", 11)
        pdf.cell(45, 7, f"{label}")
        pdf.set_font("Helvetica", "", 10)
        pdf.multi_cell(pdf.epw - 45, 7, f": {isi}")
    pdf.ln(6)
    pdf.set_font("Helvetica", "I", 9)
    pdf.set_text_color(*ABU)
    pdf.multi_cell(
        pdf.epw,
        5,
        "Seluruh tangkapan layar pada laporan ini diambil dari aplikasi yang benar-benar "
        "berjalan di komputer saya (FastAPI + PostgreSQL + Vite), bukan gambar ilustrasi.",
    )


def isi(pdf):
    # 1. Deskripsi proyek
    judul(pdf, "1. Deskripsi Proyek")
    paragraf(
        pdf,
        "Website UTS saya bertema Agenda Kegiatan Kampus ITERA. Isinya daftar agenda "
        "seperti seminar, lomba, kegiatan organisasi, sampai jadwal UTS. Sebelumnya data "
        "agenda disimpan di localStorage lewat hook useLocalStorage, jadi data hanya ada di "
        "browser saya sendiri. Pada tugas ini penyimpanannya saya pindahkan ke PostgreSQL, "
        "lalu website mengambil dan mengubah data lewat fetch() ke API FastAPI.",
    )
    butir(pdf, "Frontend: React 19 + Vite + react-router-dom (folder app/).")
    butir(
        pdf,
        "Backend: FastAPI + SQLAlchemy 2.0 + Alembic + psycopg 3 (folder backend/).",
    )
    butir(pdf, "Basis data: PostgreSQL, database uts_123140132.")
    paragraf(pdf, "")

    # 2. Struktur database
    judul(pdf, "2. Diagram Relasi Tabel")
    gambar(
        pdf,
        "erd_kategori_item",
        "Gambar 1. ERD tabel kategori dan item sesuai implementasi.",
    )

    judul(pdf, "3. Penjelasan Struktur Database")
    paragraf(
        pdf, "Tabel kategori menyimpan jenis agenda. Tabel item menyimpan agendanya."
    )
    tabel_data(
        pdf,
        ["Kolom", "Tipe", "Constraint"],
        [
            ["id", "SERIAL", "PRIMARY KEY"],
            ["nama", "VARCHAR(50)", "UNIQUE, NOT NULL"],
            ["keterangan", "TEXT", "boleh NULL"],
        ],
        [40, 40, 90],
    )
    tabel_data(
        pdf,
        ["Kolom", "Tipe", "Constraint"],
        [
            ["id", "SERIAL", "PRIMARY KEY"],
            ["judul", "VARCHAR(150)", "NOT NULL"],
            ["kategori_id", "INTEGER", "FK ke kategori.id, ON DELETE RESTRICT"],
            ["tanggal", "DATE", "NOT NULL"],
            ["lokasi", "VARCHAR(150)", "NOT NULL"],
            ["penyelenggara", "VARCHAR(150)", "NOT NULL"],
            ["dibuat_pada", "TIMESTAMPTZ", "DEFAULT now()"],
        ],
        [40, 40, 90],
    )
    paragraf(
        pdf,
        "Relasinya satu kategori punya banyak item (1:N). Saya tambah UNIQUE (judul, tanggal) "
        "supaya agenda yang sama tidak masuk dua kali, dan ON DELETE RESTRICT supaya kategori "
        "yang masih dipakai tidak bisa dihapus. Perubahan struktur tabel dikelola lewat migrasi Alembic.",
    )

    # 4. Endpoint
    judul(pdf, "4. Endpoint API")
    tabel_data(
        pdf,
        ["Method", "Path", "Keterangan"],
        [
            ["GET", "/items", "Semua item beserta kategorinya"],
            ["GET", "/items/{id}", "Satu item, 404 kalau tidak ada"],
            ["POST", "/items", "Tambah item, 201 kalau berhasil"],
            ["PUT", "/items/{id}", "Ubah item, 404 kalau tidak ada"],
            ["DELETE", "/items/{id}", "Hapus item, 204 kalau berhasil"],
            ["GET", "/kategori", "Daftar kategori untuk dropdown"],
        ],
        [22, 45, 103],
    )

    pdf.add_page()
    bagian_gambar(
        pdf,
        "5. Tangkapan Layar Swagger /docs",
        "01_swagger_docs",
        "Gambar 2. Halaman /docs berisi seluruh endpoint yang saya buat.",
    )

    bagian_gambar(
        pdf,
        "6. Bukti GET /items",
        "02_get_items",
        "Gambar 3. GET /items mengembalikan data agenda dari PostgreSQL (status 200).",
    )

    bagian_gambar(
        pdf,
        "7. Bukti POST /items",
        "03_post_items",
        "Gambar 4. POST /items menambah agenda baru dan dibalas status 201.",
    )
    gambar(
        pdf,
        "04_get_items_setelah_post",
        "Gambar 5. GET /items sesudah POST, agenda baru sudah ikut tampil.",
    )

    bagian_gambar(
        pdf,
        "8. Bukti PUT /items/{id}",
        "05_put_items",
        "Gambar 6. PUT mengubah judul, tanggal, dan lokasi agenda (status 200).",
    )

    bagian_gambar(
        pdf,
        "9. Bukti DELETE /items/{id} dan Error 404",
        "06_delete_items",
        "Gambar 7. DELETE menghapus item dan dibalas status 204.",
    )
    gambar(
        pdf,
        "07_delete_404",
        "Gambar 8. DELETE ulang dengan id yang sama dibalas 404 karena item sudah tidak ada.",
    )


def bukti_database(pdf, keluaran_psql):
    pdf.add_page()
    judul(pdf, "10. Bukti Data Tersimpan di PostgreSQL")
    paragraf(
        pdf,
        "Saya cek langsung ke PostgreSQL lewat psql. Keluaran di bawah ini hasil salin apa adanya "
        "dari terminal, bukan diedit.",
    )
    kode(pdf, keluaran_psql)
    paragraf(pdf, "")
    paragraf(
        pdf,
        "Baris pada tabel item di atas adalah data yang tadi saya kirim lewat POST/PUT dari Swagger, "
        "jadi memang tersimpan di database, bukan di memori aplikasi.",
    )


def bukti_restart(pdf, nama_gambar, keterangan, keluaran_psql=None):
    pdf.add_page()
    judul(pdf, "11. Bukti Data Masih Ada Setelah Server Dimatikan")
    paragraf(
        pdf,
        "Langkah uji: server FastAPI saya matikan (Ctrl+C), lalu saya jalankan lagi dengan "
        "fastapi dev app/main.py. Setelah hidup, GET /items saya buka lagi dan datanya masih sama. "
        "Ini wajar karena datanya ada di PostgreSQL, bukan di variabel Python.",
    )
    if keluaran_psql:
        paragraf(
            pdf,
            "Sesudah server dinyalakan ulang, saya cek lagi isi tabelnya langsung lewat psql. "
            "Baris id 13 yang saya kirim sebelum restart masih ada:",
        )
        kode(pdf, keluaran_psql)
    if nama_gambar:
        gambar(pdf, nama_gambar, keterangan)


def integrasi(pdf):
    pdf.add_page()
    judul(pdf, "12. Website UTS Memakai fetch ke API")
    paragraf(
        pdf,
        "Di frontend, localStorage sudah tidak dipakai lagi untuk data agenda. Provider React "
        "memanggil GET /items dan GET /kategori saat halaman dibuka, lalu tombol tambah memakai "
        "POST, tombol Ubah memakai PUT, dan tombol Hapus memakai DELETE. Sesudah setiap operasi, "
        "state di React diperbarui dari respons API sehingga tampilan langsung ikut berubah.",
    )
    gambar(
        pdf,
        "08_web_beranda",
        "Gambar 9. Beranda menghitung jumlah agenda dari data API.",
    )
    gambar(
        pdf,
        "09_web_koleksi",
        "Gambar 10. Halaman koleksi, data diambil dari PostgreSQL.",
    )
    gambar(
        pdf,
        "10_web_tambah",
        "Gambar 11. Form tambah agenda, kategori diambil dari GET /kategori.",
    )
    gambar(pdf, "11_web_statistik", "Gambar 12. Statistik dihitung dari data API.")


def penutup(pdf):
    judul(pdf, "13. Penjelasan Implementasi Singkat")
    for teks in [
        "Model SQLAlchemy Kategori dan Item ada di backend/app/models.py, koneksi dan session ada di "
        "backend/app/database.py dengan DATABASE_URL dari file .env.",
        "Validasi input memakai Pydantic di backend/app/schemas.py, misalnya judul minimal 3 karakter "
        "dan kategori_id wajib bilangan bulat.",
        "Endpoint CRUD ada di backend/app/main.py. Kategori yang tidak ada dibalas 400, item yang tidak "
        "ada dibalas 404, dan pelanggaran UNIQUE dibalas 409.",
        "Migrasi Alembic ada di backend/alembic/versions. Perintah yang dipakai: alembic revision "
        "--autogenerate lalu alembic upgrade head.",
        "CORS hanya mengizinkan alamat frontend yang benar-benar dipakai (localhost:5173 dan "
        "localhost:3000).",
        "Password database hanya ada di backend/.env dan tidak ikut di-commit. Yang di-commit hanya "
        "backend/.env.example.",
    ]:
        butir(pdf, teks)


def main():
    pdf = Laporan(format="A4")
    pdf.set_auto_page_break(auto=True, margin=18)
    pdf.set_margins(16, 16, 16)

    halaman_judul(pdf)
    pdf.add_page()
    isi(pdf)

    keluaran = BASE / "keluaran_psql.txt"
    teks = (
        keluaran.read_text(encoding="utf-8")
        if keluaran.exists()
        else "(belum ada keluaran psql)"
    )
    bukti_database(pdf, teks)

    keluaran_restart = BASE / "keluaran_restart.txt"
    teks_restart = (
        keluaran_restart.read_text(encoding="utf-8")
        if keluaran_restart.exists()
        else None
    )
    bukti_restart(
        pdf,
        "12_swagger_setelah_restart",
        "Gambar 13. GET /items sesudah server dinyalakan ulang, data lama masih ada.",
        teks_restart,
    )

    integrasi(pdf)
    penutup(pdf)

    pdf.output(str(KELUARAN))
    print(f"PDF dibuat: {KELUARAN} ({KELUARAN.stat().st_size / 1024:.0f} KB)")


if __name__ == "__main__":
    main()
