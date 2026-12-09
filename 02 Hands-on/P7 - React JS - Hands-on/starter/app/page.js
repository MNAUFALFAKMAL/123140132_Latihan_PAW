"use client";

import { useState, useEffect } from "react";
import KartuMatkul from "../components/KartuMatkul";

const API_BASE = "http://localhost:8000";

export default function Beranda() {
  const [matkul, setMatkul] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [pesan, setPesan] = useState("");

  // Form state
  const [formKode, setFormKode] = useState("");
  const [formNama, setFormNama] = useState("");
  const [formSks, setFormSks] = useState("");
  const [editKode, setEditKode] = useState(null);
  const [formErrors, setFormErrors] = useState({});

  // Fetch data from FastAPI
  const fetchMatkul = async () => {
    setLoading(true);
    setError("");
    try {
      const res = await fetch(`${API_BASE}/matkul`);
      if (!res.ok) throw new Error("Gagal memuat data");
      const data = await res.json();
      setMatkul(data);
    } catch (e) {
      setError(e.message);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchMatkul();
  }, []);

  const clearForm = () => {
    setFormKode("");
    setFormNama("");
    setFormSks("");
    setEditKode(null);
    setFormErrors({});
    setPesan("");
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setFormErrors({});
    setPesan("");

    const payload = {
      kode: formKode,
      nama: formNama,
      sks: parseInt(formSks),
    };

    try {
      const url = editKode
        ? `${API_BASE}/matkul/${editKode}`
        : `${API_BASE}/matkul`;
      const method = editKode ? "PUT" : "POST";

      const res = await fetch(url, {
        method,
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload),
      });

      if (res.status === 422) {
        const { detail } = await res.json();
        const errors = {};
        detail.forEach((d) => {
          const field = d.loc[d.loc.length - 1];
          errors[field] = d.msg;
        });
        setFormErrors(errors);
        return;
      }

      if (!res.ok) {
        const err = await res.json();
        throw new Error(err.detail || "Gagal menyimpan");
      }

      setPesan(editKode ? "Mata kuliah diperbarui." : "Mata kuliah ditambahkan.");
      clearForm();
      fetchMatkul();
    } catch (e) {
      setError(e.message);
    }
  };

  const handleEdit = (mk) => {
    setFormKode(mk.kode);
    setFormNama(mk.nama);
    setFormSks(mk.sks);
    setEditKode(mk.kode);
    setPesan("");
    setFormErrors({});
  };

  const handleDelete = async (kode) => {
    if (!confirm("Hapus mata kuliah ini?")) return;
    setPesan("");
    setError("");
    try {
      const res = await fetch(`${API_BASE}/matkul/${kode}`, { method: "DELETE" });
      if (!res.ok) {
        const err = await res.json();
        throw new Error(err.detail || "Gagal menghapus");
      }
      setPesan("Mata kuliah dihapus.");
      fetchMatkul();
    } catch (e) {
      setError(e.message);
    }
  };

  const handleChange = (field, value) => {
    if (field === "kode") setFormKode(value);
    if (field === "nama") setFormNama(value);
    if (field === "sks") setFormSks(value);
    // Clear error when user types
    if (formErrors[field]) {
      setFormErrors((prev) => ({ ...prev, [field]: "" }));
    }
  };

  return (
    <main>
      <h1>Mata Kuliah</h1>

      {/* Form Tambah/Ubah */}
      <section style={{ marginBottom: 24, padding: 16, border: "1px solid #ddd", borderRadius: 8 }}>
        <h2>{editKode ? "Ubah Mata Kuliah" : "Tambah Mata Kuliah"}</h2>
        <form onSubmit={handleSubmit}>
          <div style={{ marginBottom: 12 }}>
            <label htmlFor="kode" style={{ display: "block", marginBottom: 4 }}>
              Kode (format: IFXX-XXXXX)
            </label>
            <input
              id="kode"
              type="text"
              value={formKode}
              onChange={(e) => handleChange("kode", e.target.value)}
              disabled={!!editKode}
              style={{ width: "100%", padding: 8, boxSizing: "border-box" }}
            />
            {formErrors.kode && <p role="alert" style={{ color: "#8C1515", margin: "4px 0 0" }}>{formErrors.kode}</p>}
          </div>

          <div style={{ marginBottom: 12 }}>
            <label htmlFor="nama" style={{ display: "block", marginBottom: 4 }}>
              Nama (min. 3 huruf)
            </label>
            <input
              id="nama"
              type="text"
              value={formNama}
              onChange={(e) => handleChange("nama", e.target.value)}
              style={{ width: "100%", padding: 8, boxSizing: "border-box" }}
            />
            {formErrors.nama && <p role="alert" style={{ color: "#8C1515", margin: "4px 0 0" }}>{formErrors.nama}</p>}
          </div>

          <div style={{ marginBottom: 12 }}>
            <label htmlFor="sks" style={{ display: "block", marginBottom: 4 }}>
              SKS (1-6)
            </label>
            <input
              id="sks"
              type="number"
              min="1"
              max="6"
              value={formSks}
              onChange={(e) => handleChange("sks", e.target.value)}
              style={{ width: "100%", padding: 8, boxSizing: "border-box" }}
            />
            {formErrors.sks && <p role="alert" style={{ color: "#8C1515", margin: "4px 0 0" }}>{formErrors.sks}</p>}
          </div>

          <div style={{ display: "flex", gap: 8 }}>
            <button type="submit">{editKode ? "Simpan Perubahan" : "Tambah"}</button>
            {editKode && (
              <button type="button" onClick={clearForm}>Batal</button>
            )}
          </div>
        </form>
      </section>

      {/* Pesan sukses/error */}
      {pesan && <p role="status" style={{ color: "green" }}>{pesan}</p>}
      {error && <p role="alert" style={{ color: "#8C1515" }}>{error}</p>}

      {/* Daftar Mata Kuliah */}
      <section>
        <h2>Daftar Mata Kuliah</h2>
        {loading && <p>Memuat...</p>}
        {!loading && error && !matkul.length && <p role="alert">Gagal memuat data.</p>}
        {!loading && matkul.length === 0 && !error && <p>Tidak ada mata kuliah.</p>}
        <div>
          {matkul.map((mk) => (
            <div key={mk.kode} style={{ display: "flex", gap: 12, alignItems: "flex-start", marginBottom: 12 }}>
              <KartuMatkul kode={mk.kode} nama={mk.nama} sks={mk.sks} />
              <div style={{ display: "flex", flexDirection: "column", gap: 4, marginTop: 8 }}>
                <button onClick={() => handleEdit(mk)}>Ubah</button>
                <button onClick={() => handleDelete(mk.kode)} style={{ background: "#fee", borderColor: "#c00" }}>Hapus</button>
              </div>
            </div>
          ))}
        </div>
      </section>
    </main>
  );
}