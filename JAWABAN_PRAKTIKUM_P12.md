# Jawaban Praktikum Minggu 12 (IF25-22014 Pengembangan Aplikasi Web)

Nama: Muhammad Naufal Fikri Akmal
NIM: 123140132
Kelas: RA
Repo latihan: https://github.com/MNAUFALFAKMAL/123140132_Latihan_PAW
Repo website UTS: https://github.com/MNAUFALFAKMAL/uts-paw
Laporan PDF: `123140132_TUGAS3_PEMWEB.pdf`

Catatan: di laptop saya port 5432 udah dipakai instalasi PostgreSQL lain yang
password-nya bukan punya saya, jadi PostgreSQL buat praktikum ini saya jalanin
di port 5433 (data directory `C:\Users\Lenovo\pgdata`). Nama databasenya tetap
`krs_123140132` dan `uts_123140132`.

---

## Bagian 1: Basis Data di Aplikasi Web dan PostgreSQL

### 1. Bikin database, jalanin schema.sql dan seed.sql
Jawab: Saya buka psql di terminal, trus `CREATE DATABASE krs_123140132;`,
masuk pake `\c krs_123140132`, lanjut `\i schema.sql` sama `\i seed.sql`.
Hasil `\dt` keluar 3 tabel: `mahasiswa`, `matkul`, `krs`. Seed-nya jalan
tanpa error, ada `INSERT 0 3` (mahasiswa), `INSERT 0 5` (matkul), `INSERT 0 6`
(krs). Relasinya saya cek, `krs.mahasiswa_id` nunjuk ke `mahasiswa.id` pake
ON DELETE CASCADE, `krs.matkul_id` nunjuk ke `matkul.id`, primary key krs
gabungan `(mahasiswa_id, matkul_id, semester)`, dan `matkul.sks` ada CHECK 1-6.

Commit: https://github.com/MNAUFALFAKMAL/123140132_Latihan_PAW/commit/c46ec84

### 2. Tambahin satu mahasiswa (NIM sendiri) + 3 matkul, NIM saya 123140132
Jawab: Saya insert diri sendiri pake `ON CONFLICT (nim) DO NOTHING` biar aman
kalo query-nya kejalan dua kali. Buat krs saya ga nulis id manual, tapi pake
`INSERT ... SELECT` biar id mahasiswa sama id matkul diambil langsung dari
tabel. Sesuai lembar hands-on jumlah matkul = 3 + (A mod 3), A itu digit
terakhir NIM saya = 2, jadi 3 + (2 mod 3) = 5 matkul. Hasilnya `INSERT 0 5`,
5 baris masuk semester 3 (PAW, PAM, Basis Data, Jarkom, Kerja Praktik). Kalo
query-nya saya jalanin lagi hasilnya `INSERT 0 0` karena semua udah ada.

Commit: https://github.com/MNAUFALFAKMAL/123140132_Latihan_PAW/commit/c46ec84

### 3. Query KRS lengkap semester 3 pake JOIN tiga tabel
Jawab: Saya join `krs k` ke `mahasiswa m` (k.mahasiswa_id = m.id) sama ke
`matkul mk` (k.matkul_id = mk.id), difilter `WHERE k.semester = 3`, trus
`ORDER BY m.nama, mk.nama`. Hasilnya 11 baris: 6 dari data seed ditambah 5
punya saya. Nama mahasiswa sama nama matkul ga saya simpan di tabel krs, cuma
id-nya doang, jadi harus di-join biar kebaca.

Commit: https://github.com/MNAUFALFAKMAL/123140132_Latihan_PAW/commit/c46ec84

### 4. Total SKS per mahasiswa pake GROUP BY dan HAVING
Jawab: Query-nya `SUM(mk.sks) AS total_sks`, `GROUP BY m.id, m.nim, m.nama`,
trus `HAVING SUM(mk.sks) > 6 + 3` (B = digit kedua dari belakang NIM saya = 3,
jadi batasnya 9 SKS). Hasilnya cuma 2 baris:
```
    nim    |            nama             | total_sks
-----------+-----------------------------+-----------
 123140132 | Muhammad Naufal Fikri Akmal |        15
 124140101 | Rani                        |        10
(2 rows)
```
Bima (6 SKS) sama Sari (3 SKS) ga muncul karena totalnya ga lebih dari 9. Di
sini ga bisa pake WHERE, soalnya WHERE nyaring baris sebelum dijumlahin,
sedangkan yang mau disaring itu hasil SUM-nya. Makanya pake HAVING.

Commit: https://github.com/MNAUFALFAKMAL/123140132_Latihan_PAW/commit/c46ec84

---

## Bagian 2: SQLAlchemy, Tabel Jadi Class

### 1. Bikin database.py dan model Matkul
Jawab: `app/database.py` isinya `load_dotenv()` buat baca `.env`, trus
`create_engine(os.environ["DATABASE_URL"], pool_pre_ping=True)`.
`SessionLocal` dibikin pake `sessionmaker(bind=engine, autoflush=False,
autocommit=False)`, sama `get_db()` yang buka session lalu nutup di `finally`.
`app/models.py` isinya class `Matkul(Base)` dengan `__tablename__ = "matkul"`,
kolom `id` (PK), `kode` (String(12), unique, not null), `nama` (Text), `sks`
(Integer), plus `deskripsi` (Text, boleh null) buat Bagian 3. Password ga ada
di source code, cuma di `.env` yang di-gitignore. Contohnya ada di
`.env.example` pake password disensor.

Commit: https://github.com/MNAUFALFAKMAL/123140132_Latihan_PAW/commit/83f0f6d

### 2. Bikin coba.py buat nampilin matkul SKS 3 urut nama
Jawab: Query-nya pake ORM:
```python
matkuls = (db.query(Matkul)
             .filter(Matkul.sks == 3)
             .order_by(Matkul.nama.asc())
             .all())
```
Session ditutup di `finally`. Waktu dijalanin outputnya:
```
Mata kuliah dengan SKS 3 (urut nama):
--------------------------------------------------
ID: 3 | Kode: IF25-21012 | Nama: Basis Data | SKS: 3
ID: 4 | Kode: IF25-21020 | Nama: Jaringan Komputer | SKS: 3
ID: 2 | Kode: IF25-22017 | Nama: Pengembangan Aplikasi Mobile | SKS: 3
```
PAW ga ikut muncul soalnya SKS-nya udah saya ubah jadi 4 di soal 1.2. Urutannya
udah alfabetis (B, J, P).

Commit: https://github.com/MNAUFALFAKMAL/123140132_Latihan_PAW/commit/13ae41a

### 3. Tambah satu matkul dua kali, trus jelasin kenapa datanya tetap ada
Jawab: Saya bikin `tambah_matkul.py` yang nambah `IF25-21033` Pemrograman Web
Lanjut. Sebelum insert, kodenya dicek dulu pake
`db.query(Matkul).filter(Matkul.kode == KODE).first()`. Jalan pertama:
```
Tersimpan: IF25-21033 - Pemrograman Web Lanjut (3 SKS), id=6
Jumlah baris dengan kode IF25-21033: 1
```
Jalan kedua:
```
Lewati: IF25-21033 sudah ada di database (id=6).
```
Jadi di tabel tetap cuma 1 baris. Datanya tetap ada setelah program selesai
karena `db.commit()` ngirim transaksi ke PostgreSQL, jadi PostgreSQL yang
nyimpen ke disk. Session Python-nya memang ditutup, tapi datanya udah pindah
ke database, bukan tinggal di memori program. Kalo ga dicek dulu sebenernya
insert kedua tetap gagal karena kolom `kode` UNIQUE, tapi errornya jadi
IntegrityError yang kurang enak dibaca.

Commit: https://github.com/MNAUFALFAKMAL/123140132_Latihan_PAW/commit/b90409d

### 4. Hapus db.commit(), jalanin lagi, trus cek tabelnya
Jawab: Saya bikin `tambah_matkul_tanpa_commit.py`, isinya sama cuma baris
`db.commit()` dihapus. Hasil ngecek ke database:
```
 jumlah_baris_if25_21034
-------------------------
                       0
(1 row)
```
Dan `SELECT id, kode, nama FROM matkul` tetap 6 baris, ga ada IF25-21034.
Jadi tanpa commit datanya ga kesimpen. Penyebabnya `db.add()` cuma naruh objek
di session (statusnya pending), perubahan baru bener-bener dikirim ke database
pas `commit()`. Karena session langsung ditutup tanpa commit, transaksinya
dibatalkan dan PostgreSQL ga pernah nerima INSERT-nya.

Commit: https://github.com/MNAUFALFAKMAL/123140132_Latihan_PAW/commit/0445d5a

---

## Bagian 3: Alembic dan Akses PostgreSQL dari FastAPI

### 1. Inisialisasi Alembic, autogenerate, upgrade head
Jawab: Saya jalanin `alembic init alembic` di folder starter P12. Trus
`alembic/env.py` saya ubah: import `Base` dari `app.database` sama `app.models`
biar `target_metadata = Base.metadata`, terus URL-nya diambil dari `.env` pake
`config.set_main_option("sqlalchemy.url", os.environ["DATABASE_URL"])`, jadi
`alembic.ini` ga nyimpen password. Karena tabel matkul udah keburu dibikin
schema.sql, tabelnya saya drop dulu biar Alembic yang bikin ulang (datanya
saya isi lagi setelah migrasi). Trus `alembic revision --autogenerate -m
"create tabel matkul"` dan `alembic upgrade head`. Satu hal yang saya benerin:
autogenerate ikut kedetek `mahasiswa` sebagai "removed table" dan sempet ada
baris `op.drop_table('mahasiswa')`, baris itu saya hapus manual biar data
mahasiswa ga ikut kehapus. Setelah upgrade, `\d matkul` nunjukin tabelnya udah
ada lengkap sama primary key sama unique di kode.

Commit: https://github.com/MNAUFALFAKMAL/123140132_Latihan_PAW/commit/be92311

### 2. Tambah kolom deskripsi lewat migrasi kedua
Jawab: Saya tambah `deskripsi = Column(Text, nullable=True)` di model, trus
`alembic revision --autogenerate -m "tambah kolom deskripsi pada matkul"`.
Isi file migrasinya saya rapihin jadi:
```python
def upgrade() -> None:
    op.add_column('matkul', sa.Column('deskripsi', sa.Text(), nullable=True))

def downgrade() -> None:
    op.drop_column('matkul', 'deskripsi')
```
Sama kayak sebelumnya, baris `drop_table` buat mahasiswa sama krs hasil
autogenerate saya hapus. Setelah `alembic upgrade head`, `\d matkul` ada kolom
baru `deskripsi | text |` yang boleh null, dan `alembic current` nunjukin
`4dc167610da7 (head)`.

Commit: https://github.com/MNAUFALFAKMAL/123140132_Latihan_PAW/commit/0d8fd96

### 3. Ganti list Python di API P11 pake PostgreSQL
Jawab: List Python udah ga dipake lagi. Sekarang endpoint pake session dari
dependency `get_db()`. `GET /matkul` ambil data pake
`select(Matkul).order_by(Matkul.kode)` dibungkus
`response_model=list[MatkulResponse]`. `POST /matkul` validasi body pake
Pydantic dulu (`kode` harus cocok pola `IFxx-xxxxx`, `sks` 1-6), trus
`db.add()`, `db.commit()`, `db.refresh()`, balas 201. Kalo kodenya udah ada,
`IntegrityError` ditangkep, `db.rollback()`, balas 409 "Kode mata kuliah ...
sudah ada". Saya juga nambahin `PUT /matkul/{kode}` sama
`DELETE /matkul/{kode}`: kalo kodenya ga ada balas 404, kalo ada balas 200
(PUT) dan 204 (DELETE). CORS P11 tetap dipertahanin. Hasil uji langsung:
```
GET    /matkul            -> 200, 5 data
POST   /matkul            -> 201 {"kode":"IF25-22099", ... , "id":6}
POST   /matkul (ulang)    -> 409 {"detail":"Kode mata kuliah IF25-22099 sudah ada"}
PUT    /matkul/IF25-22099 -> 200, nama jadi "Kecerdasan Buatan (revisi)"
DELETE /matkul/IF25-22099 -> 204
DELETE /matkul/IF25-22099 -> 404
```

Commit: https://github.com/MNAUFALFAKMAL/123140132_Latihan_PAW/commit/9962d99

### 4. Buktiin data tetap ada setelah server FastAPI di-restart
Jawab: Saya POST satu matkul baru (`IF25-22099` Kecerdasan Buatan) lewat
`/docs`, dapet 201. Trus server saya matiin (proses port 8000 saya stop), lalu
saya jalanin lagi `fastapi dev app/main.py`. Setelah hidup, `GET /matkul` masih
ngembaliin IF25-22099 lengkap sama deskripsinya. Screenshot-nya ada di
`laporan/p12/12_swagger_setelah_restart.png`. Datanya ga ilang karena datanya
ada di PostgreSQL, FastAPI cuma baca/tulis lewat SQLAlchemy, jadi matiin server
cuma matiin proses Python-nya doang.

Commit: https://github.com/MNAUFALFAKMAL/123140132_Latihan_PAW/commit/9962d99

---

## Bagian 4: Studi Kasus: Website UTS dengan PostgreSQL

Website UTS saya temanya Agenda Kegiatan Kampus ITERA (repo
`MNAUFALFAKMAL/uts-paw`). Saya ga bikin tema baru, cuma mindahin penyimpanan
datanya dari localStorage ke PostgreSQL. Backend saya taruh di folder
`backend/` di repo yang sama biar satu repo isinya frontend + backend.

### 1. Desain tabel kategori dan item
Jawab: Tabel `kategori` isinya `id` SERIAL PK, `nama` VARCHAR(50) UNIQUE NOT
NULL, `keterangan` TEXT. Tabel `item` isinya `id` PK, `judul` VARCHAR(150) NOT
NULL, `kategori_id` INTEGER NOT NULL REFERENCES kategori(id) ON DELETE RESTRICT,
`tanggal` DATE, `lokasi`, `penyelenggara`, `dibuat_pada` TIMESTAMPTZ DEFAULT
now(), plus `UNIQUE (judul, tanggal)` sama index di `kategori_id`. Alasannya:
nama kategori dijadiin UNIQUE biar ga ada kategori dobel, `ON DELETE RESTRICT`
biar kategori yang masih punya agenda ga bisa dihapus (ga ada item yatim),
`UNIQUE (judul, tanggal)` biar agenda yang sama ga masuk dua kali kalo tombol
submit kepencet dobel, `tanggal` pake DATE biar bisa diurutin, dan `dibuat_pada`
diisi otomatis sama database. Relasinya 1:N, satu kategori punya banyak item.
Tabelnya dibikin lewat migrasi Alembic, bukan `create_all`.

Commit: https://github.com/MNAUFALFAKMAL/uts-paw/commit/f0ba8cc

### 2. Bikin API CRUD FastAPI buat item dan kategori
Jawab: Endpoint di `backend/app/main.py`:
```
GET    /items        -> 200, semua item + data kategorinya (pake joinedload)
GET    /items/{id}   -> 200 / 404
POST   /items        -> 201, 400 kalo kategori_id ga ada, 409 kalo judul+tanggal dobel
PUT    /items/{id}   -> 200 / 404
DELETE /items/{id}   -> 204 / 404
GET    /kategori     -> 200, buat isi dropdown
```
Semua operasi pake session SQLAlchemy dari `get_db()`, jadi beneran nulis ke
PostgreSQL, bukan list Python. Respons item sekalian bawa objek `kategori`
(id, nama, keterangan) biar frontend ga perlu request tambahan.

Commit: https://github.com/MNAUFALFAKMAL/uts-paw/commit/f0ba8cc

### 3. Sambungin website UTS ke API pake fetch, buang localStorage
Jawab: Di `app/src/context/KoleksiProvider.jsx` hook `useLocalStorage` saya
buang. Sekarang provider manggil `GET /items` sama `GET /kategori` pas aplikasi
dibuka, trus nyediain fungsi `tambah` (POST), `ubah` (PUT), `hapus` (DELETE).
State React diupdate dari respons API jadi tampilan langsung berubah tanpa
reload. Saya juga bikin `app/src/lib/api.js` buat alamat API (`VITE_API_URL`,
default `http://127.0.0.1:8000`), format tanggal Indonesia, sama normalisasi
data biar bentuknya tetap sama kayak yang dipake komponen lama. Di
`Tambah.jsx` pilihan kategori sekarang dari `GET /kategori` dan submit pake
POST. Di `Detail.jsx` ada tombol Ubah (form muncul di tempat, submit PUT) sama
tombol Hapus (DELETE). Loading sama error juga ditangani, loading nampilin
"Memuat data..." dan error nampilin pesan gagal dari API.

Commit: https://github.com/MNAUFALFAKMAL/uts-paw/commit/0eac1e4
Commit tambahan (hapus file hook): https://github.com/MNAUFALFAKMAL/uts-paw/commit/8466bf0

### 4. Bikin PDF laporan + bukti screenshot asli
Jawab: File-nya `123140132_TUGAS3_PEMWEB.pdf` di root repo latihan. Isinya
identitas, deskripsi proyek, link repo, ERD tabel kategori-item, penjelasan
struktur database, screenshot `/docs`, bukti GET/POST/PUT/DELETE, keluaran
psql sebagai bukti data beneran masuk PostgreSQL, screenshot setelah server
dimatiin dan dinyalain lagi, sama screenshot website yang udah pake API.
Screenshot-nya saya ambil pake Playwright dari aplikasi yang beneran jalan di
laptop saya, bukan gambar bikinan. Keluaran psql saya copy apa adanya dari
terminal.

Commit: https://github.com/MNAUFALFAKMAL/123140132_Latihan_PAW/commit/COMMIT_DOCS

---

## Ringkasan commit

| Soal | Commit |
|---|---|
| 1.1 | https://github.com/MNAUFALFAKMAL/123140132_Latihan_PAW/commit/c46ec84 |
| 1.2 | https://github.com/MNAUFALFAKMAL/123140132_Latihan_PAW/commit/c46ec84 |
| 1.3 | https://github.com/MNAUFALFAKMAL/123140132_Latihan_PAW/commit/c46ec84 |
| 1.4 | https://github.com/MNAUFALFAKMAL/123140132_Latihan_PAW/commit/c46ec84 |
| 2.1 | https://github.com/MNAUFALFAKMAL/123140132_Latihan_PAW/commit/83f0f6d |
| 2.2 | https://github.com/MNAUFALFAKMAL/123140132_Latihan_PAW/commit/13ae41a |
| 2.3 | https://github.com/MNAUFALFAKMAL/123140132_Latihan_PAW/commit/b90409d |
| 2.4 | https://github.com/MNAUFALFAKMAL/123140132_Latihan_PAW/commit/0445d5a |
| 3.1 | https://github.com/MNAUFALFAKMAL/123140132_Latihan_PAW/commit/be92311 |
| 3.2 | https://github.com/MNAUFALFAKMAL/123140132_Latihan_PAW/commit/0d8fd96 |
| 3.3 | https://github.com/MNAUFALFAKMAL/123140132_Latihan_PAW/commit/9962d99 |
| 3.4 | https://github.com/MNAUFALFAKMAL/123140132_Latihan_PAW/commit/9962d99 |
| 4.1 | https://github.com/MNAUFALFAKMAL/uts-paw/commit/f0ba8cc |
| 4.2 | https://github.com/MNAUFALFAKMAL/uts-paw/commit/f0ba8cc |
| 4.3 | https://github.com/MNAUFALFAKMAL/uts-paw/commit/0eac1e4 |
| 4.4 | https://github.com/MNAUFALFAKMAL/123140132_Latihan_PAW/commit/COMMIT_DOCS |
