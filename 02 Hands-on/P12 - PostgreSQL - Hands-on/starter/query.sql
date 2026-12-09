-- query.sql
-- Nama  : Muhammad Naufal Fikri Akmal
-- NIM   : 123140132
-- Kelas : RA
-- Database: krs_123140132
-- Nilai A (digit terakhir NIM)      : 2
-- Nilai B (digit kedua dari belakang): 3

-- =============================================
-- TUGAS 1: Membuat database, menjalankan schema.sql dan seed.sql
-- =============================================
-- Jalankan dari folder starter/ (psql):
--   CREATE DATABASE krs_123140132;
--   \c krs_123140132
--   \i schema.sql
--   \i seed.sql
--
-- Cek tabel dan relasi yang terbentuk:
--   \dt
--   \d mahasiswa
--   \d matkul
--   \d krs

-- =============================================
-- TUGAS 2: Menambahkan mahasiswa dan mengambil mata kuliah
-- =============================================

-- 2a. Tambahkan diri sendiri ke tabel mahasiswa
INSERT INTO mahasiswa (nim, nama) VALUES
  ('123140132', 'Muhammad Naufal Fikri Akmal')
ON CONFLICT (nim) DO NOTHING;

-- 2b. Ambil mata kuliah ke krs semester 3
-- Jumlah mata kuliah = 3 + (A mod 3). A = 2, jadi 3 + 2 = 5 mata kuliah.
-- INSERT ... SELECT dipakai supaya id mahasiswa dan id matkul diambil
-- dari tabel, bukan diketik manual, dan ON CONFLICT DO NOTHING
-- supaya query aman dijalankan berulang tanpa duplikasi.
INSERT INTO krs (mahasiswa_id, matkul_id, semester)
SELECT m.id, mk.id, 3
FROM mahasiswa m
CROSS JOIN matkul mk
WHERE m.nim = '123140132'
  AND mk.kode IN (
    'IF25-22014',  -- Pengembangan Aplikasi Web
    'IF25-22017',  -- Pengembangan Aplikasi Mobile
    'IF25-21012',  -- Basis Data
    'IF25-21020',  -- Jaringan Komputer
    'IF25-21099'   -- Kerja Praktik
  )
ON CONFLICT DO NOTHING;

-- Cek isi krs milik sendiri
SELECT mk.kode, mk.nama, mk.sks, k.semester
FROM krs k
JOIN mahasiswa m ON k.mahasiswa_id = m.id
JOIN matkul mk ON k.matkul_id = mk.id
WHERE m.nim = '123140132'
ORDER BY mk.kode;

-- =============================================
-- TUGAS 3 (Soal 2.1): KRS lengkap semester 3 dengan JOIN tiga tabel
-- =============================================

SELECT
  m.nim,
  m.nama AS nama_mahasiswa,
  mk.kode,
  mk.nama AS nama_matkul,
  mk.sks,
  k.semester
FROM krs k
JOIN mahasiswa m ON k.mahasiswa_id = m.id
JOIN matkul mk ON k.matkul_id = mk.id
WHERE k.semester = 3
ORDER BY m.nama, mk.nama;

-- =============================================
-- TUGAS 4 (Soal 2.2): Total SKS per mahasiswa, hanya yang di atas 6 + B
-- B = 3, jadi batasnya 6 + 3 = 9 SKS
-- =============================================

SELECT
  m.nim,
  m.nama,
  SUM(mk.sks) AS total_sks
FROM krs k
JOIN mahasiswa m ON k.mahasiswa_id = m.id
JOIN matkul mk ON k.matkul_id = mk.id
GROUP BY m.id, m.nim, m.nama
HAVING SUM(mk.sks) > 6 + 3
ORDER BY total_sks DESC;

-- =============================================
-- SOAL 1.2 (hands-on): SELECT, UPDATE, SELECT lagi
-- =============================================

-- Sebelum UPDATE: mata kuliah ber-SKS 3 urut nama
SELECT kode, nama, sks
FROM matkul
WHERE sks = 3
ORDER BY nama;

-- Ubah SKS satu mata kuliah pilihan
UPDATE matkul
SET sks = 4
WHERE kode = 'IF25-22014';

-- Sesudah UPDATE: IF25-22014 hilang dari daftar SKS 3
SELECT kode, nama, sks
FROM matkul
WHERE sks = 3
ORDER BY nama;
