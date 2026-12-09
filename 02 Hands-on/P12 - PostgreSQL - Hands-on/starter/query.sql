-- query.sql
-- NIM: 123140062
-- Database: krs_123140062

-- =============================================
-- TUGAS 1: Membuat database dan menjalankan schema.sql, seed.sql
-- =============================================
-- CREATE DATABASE krs_123140062;
-- \c krs_123140062
-- \i schema.sql
-- \i seed.sql

-- =============================================
-- TUGAS 2: Menambahkan mahasiswa dan mengambil mata kuliah
-- =============================================

-- 1. Tambahkan mahasiswa Nabila Ramadhani Mujahidin (NIM: 123140062)
INSERT INTO mahasiswa (nim, nama) VALUES
('123140062', 'Nabila Ramadhani Mujahidin')
ON CONFLICT (nim) DO NOTHING;

-- 2. Ambil 3 + (A mod 3) mata kuliah untuk semester 3
-- NIM: 123140062 -> A = 2 (digit terakhir), A mod 3 = 2
-- Jadi ambil 3 + 2 = 5 mata kuliah
INSERT INTO krs (mahasiswa_id, matkul_id, semester)
SELECT m.id, mk.id, 3
FROM mahasiswa m
CROSS JOIN matkul mk
WHERE m.nim = '123140062'
  AND mk.kode IN (
    'IF25-22014',  -- Pengembangan Aplikasi Web
    'IF25-22017',  -- Pengembangan Aplikasi Mobile
    'IF25-21012',  -- Basis Data
    'IF25-21020',  -- Jaringan Komputer
    'IF25-21099'   -- Kerja Praktik
  )
ON CONFLICT DO NOTHING;

-- =============================================
-- TUGAS 3: Query KRS semester 3 dengan JOIN tiga tabel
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
-- TUGAS 4: Total SKS per mahasiswa dengan GROUP BY dan HAVING
-- =============================================

-- NIM: 123140062 -> B = 6 (digit kedua dari belakang), batas = 6 + B = 12
SELECT
  m.nim,
  m.nama,
  SUM(mk.sks) AS total_sks
FROM krs k
JOIN mahasiswa m ON k.mahasiswa_id = m.id
JOIN matkul mk ON k.matkul_id = mk.id
GROUP BY m.id, m.nim, m.nama
HAVING SUM(mk.sks) > 6 + 6  -- 6 + B = 12
ORDER BY total_sks DESC;

-- =============================================
-- TAMBAHAN: Soal 1.2 - Tampilkan matkul ber-SKS 3 urut nama, lalu UPDATE
-- =============================================

-- SELECT sebelum UPDATE
SELECT kode, nama, sks
FROM matkul
WHERE sks = 3
ORDER BY nama;

-- UPDATE SKS satu mata kuliah pilihan (contoh: IF25-22014 jadi 4)
UPDATE matkul
SET sks = 4
WHERE kode = 'IF25-22014';

-- SELECT sesudah UPDATE
SELECT kode, nama, sks
FROM matkul
WHERE sks = 3
ORDER BY nama;