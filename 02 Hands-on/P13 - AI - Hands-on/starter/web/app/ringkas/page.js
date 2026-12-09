"use client";

import { useState, useRef, useCallback } from "react";

const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8001";

export default function Ringkas() {
  const [teks, setTeks] = useState("");
  const [memuat, setMemuat] = useState(false);
  const [hasil, setHasil] = useState(null);
  const [galat, setGalat] = useState("");
  const [waktuMulai, setWaktuMulai] = useState(null);
  const [perkiraanSelesai, setPerkiraanSelesai] = useState(null);
  const abortRef = useRef(null);
  const intervalRef = useRef(null);

  const hitungPerkiraan = useCallback((panjang) => {
    // Perkiraan kasar: ~500ms + 1ms per karakter
    return Math.max(1, Math.ceil((500 + panjang * 0.001) / 1000));
  }, []);

  const mulaiTimer = useCallback(() => {
    const mulai = Date.now();
    setWaktuMulai(mulai);
    const estimasi = hitungPerkiraan(teks.length);
    setPerkiraanSelesai(mulai + estimasi * 1000);

    intervalRef.current = setInterval(() => {
      const sekarang = Date.now();
      const tersisa = Math.max(0, Math.ceil((perkiraanSelesai - sekarang) / 1000));
      setPerkiraanSelesai(sekarang + tersisa * 1000);
    }, 1000);
  }, [teks.length, hitungPerkiraan, perkiraanSelesai]);

  const hentikanTimer = useCallback(() => {
    if (intervalRef.current) {
      clearInterval(intervalRef.current);
      intervalRef.current = null;
    }
  }, []);

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!teks.trim() || memuat) return;

    setMemuat(true);
    setGalat("");
    setHasil(null);
    mulaiTimer();

    abortRef.current = new AbortController();
    const signal = abortRef.current.signal;

    try {
      const res = await fetch(`${API_URL}/ringkas`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ teks: teks.trim() }),
        signal,
      });

      hentikanTimer();

      if (!res.ok) {
        const err = await res.json().catch(() => ({}));
        if (res.status === 502) {
          throw new Error("Layanan AI sedang tidak tersedia (502). Coba lagi nanti.");
        }
        if (res.status === 422) {
          const detail = err.detail?.[0]?.msg || "Teks tidak valid";
          throw new Error(`Validasi gagal: ${detail}`);
        }
        throw new Error(err.detail || `Error ${res.status}`);
      }

      const data = await res.json();
      setHasil(data);
    } catch (e) {
      if (e.name === "AbortError") {
        setGalat("Permintaan dibatalkan.");
      } else {
        setGalat(e.message);
      }
    } finally {
      setMemuat(false);
      hentikanTimer();
      setWaktuMulai(null);
      setPerkiraanSelesai(null);
      abortRef.current = null;
    }
  };

  const handleBatal = () => {
    if (abortRef.current) {
      abortRef.current.abort();
    }
  };

  const handleEditPoin = (idx, e) => {
    if (!hasil) return;
    const baru = [...hasil.poin];
    baru[idx] = e.target.value;
    setHasil({ ...hasil, poin: baru });
  };

  const handleEditKategori = (e) => {
    if (!hasil) return;
    setHasil({ ...hasil, kategori: e.target.value });
  };

  return (
    <main>
      <h1>Ringkas Pengumuman</h1>
      <p style={{ color: "#666", marginBottom: "1.5rem" }}>
        Masukkan teks pengumuman (50–4200 karakter), lalu klik <strong>Ringkas</strong>.
        Hasil akan berlabel <em>Dibuat AI</em> dan bisa diedit.
      </p>

      <form onSubmit={handleSubmit}>
        <textarea
          value={teks}
          onChange={(e) => setTeks(e.target.value)}
          placeholder="Tempel teks pengumuman di sini…"
          rows={8}
          style={{
            width: "100%",
            padding: "0.75rem",
            fontSize: "1rem",
            fontFamily: "inherit",
            border: "1px solid #ccc",
            borderRadius: "6px",
            boxSizing: "border-box",
            marginBottom: "1rem",
            resize: "vertical",
          }}
          disabled={memuat}
          aria-label="Teks pengumuman"
        />
        <div style={{ fontSize: "0.85rem", color: "#666", marginBottom: "0.5rem" }}>
          Panjang: {teks.length} / 4200 karakter
        </div>

        <div style={{ display: "flex", gap: "0.5rem", flexWrap: "wrap", alignItems: "center" }}>
          <button
            type="submit"
            disabled={memuat || teks.trim().length < 50}
            style={{
              padding: "0.6rem 1.2rem",
              fontSize: "1rem",
              background: memuat || teks.trim().length < 50 ? "#999" : "#0066cc",
              color: "white",
              border: "none",
              borderRadius: "6px",
              cursor: memuat || teks.trim().length < 50 ? "not-allowed" : "pointer",
            }}
          >
            {memuat ? "Memuat…" : "Ringkas"}
          </button>

          <button
            type="button"
            onClick={handleBatal}
            disabled={!memuat}
            style={{
              padding: "0.6rem 1.2rem",
              fontSize: "1rem",
              background: memuat ? "#cc3333" : "#999",
              color: "white",
              border: "none",
              borderRadius: "6px",
              cursor: memuat ? "pointer" : "not-allowed",
            }}
          >
            Batal
          </button>

          {memuat && waktuMulai && (
            <span style={{ fontSize: "0.9rem", color: "#666" }}>
              ⏱️ Perkiraan selesai: ~{Math.max(0, Math.ceil((perkiraanSelesai - Date.now()) / 1000))} detik
            </span>
          )}
        </div>
      </form>

      {galat && (
        <div
          style={{
            marginTop: "1rem",
            padding: "0.75rem 1rem",
            background: "#fee",
            border: "1px solid #fcc",
            borderRadius: "6px",
            color: "#c00",
          }}
          role="alert"
        >
          {galat}
        </div>
      )}

      {hasil && (
        <section style={{ marginTop: "2rem", paddingTop: "1rem", borderTop: "1px solid #eee" }}>
          <h2 style={{ display: "flex", alignItems: "center", gap: "0.5rem", fontSize: "1.2rem" }}>
            Hasil
            <span
              style={{
                fontSize: "0.75rem",
                background: "#eef",
                color: "#0066cc",
                padding: "0.15rem 0.5rem",
                borderRadius: "999px",
                fontWeight: "normal",
              }}
            >
              Dibuat AI
            </span>
          </h2>

          <ul style={{ paddingLeft: "1.2rem", margin: "0.5rem 0" }}>
            {hasil.poin.map((poin, i) => (
              <li key={i} style={{ marginBottom: "0.4rem" }}>
                <input
                  type="text"
                  value={poin}
                  onChange={(e) => handleEditPoin(i, e)}
                  style={{
                    width: "100%",
                    padding: "0.4rem 0.6rem",
                    fontSize: "1rem",
                    border: "1px solid #ccc",
                    borderRadius: "4px",
                    boxSizing: "border-box",
                  }}
                />
              </li>
            ))}
          </ul>

          <div style={{ marginTop: "0.5rem" }}>
            <label style={{ display: "block", fontSize: "0.9rem", marginBottom: "0.25rem" }}>
              Kategori:
            </label>
            <select
              value={hasil.kategori}
              onChange={handleEditKategori}
              style={{
                padding: "0.4rem 0.6rem",
                fontSize: "1rem",
                border: "1px solid #ccc",
                borderRadius: "4px",
                background: "white",
              }}
            >
              <option value="akademik">Akademik</option>
              <option value="organisasi">Organisasi</option>
              <option value="olahraga">Olahraga</option>
              <option value="seminar">Seminar</option>
              <option value="lainnya">Lainnya</option>
            </select>
          </div>
        </section>
      )}
    </main>
  );
}