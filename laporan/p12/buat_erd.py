"""Membuat gambar ERD tabel kategori dan item untuk laporan PDF."""

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

KATEGORI = [
    ("id", "SERIAL", "PK"),
    ("nama", "VARCHAR(50)", "UNIQUE NOT NULL"),
    ("keterangan", "TEXT", "NULL"),
]

ITEM = [
    ("id", "SERIAL", "PK"),
    ("judul", "VARCHAR(150)", "NOT NULL"),
    ("kategori_id", "INTEGER", "FK -> kategori.id"),
    ("tanggal", "DATE", "NOT NULL"),
    ("lokasi", "VARCHAR(150)", "NOT NULL"),
    ("penyelenggara", "VARCHAR(150)", "NOT NULL"),
    ("dibuat_pada", "TIMESTAMPTZ", "DEFAULT now()"),
]


def gambar_tabel(ax, x, y, lebar, judul, baris):
    tinggi_baris = 0.34
    tinggi_judul = 0.42
    tinggi = tinggi_judul + tinggi_baris * len(baris)

    ax.add_patch(
        FancyBboxPatch(
            (x, y - tinggi),
            lebar,
            tinggi,
            boxstyle="round,pad=0.02,rounding_size=0.06",
            linewidth=1.4,
            edgecolor="#1f2937",
            facecolor="#ffffff",
            zorder=2,
        )
    )
    ax.add_patch(
        FancyBboxPatch(
            (x, y - tinggi_judul),
            lebar,
            tinggi_judul,
            boxstyle="round,pad=0.02,rounding_size=0.06",
            linewidth=0,
            facecolor="#17579F",
            zorder=3,
        )
    )
    ax.text(
        x + lebar / 2,
        y - tinggi_judul / 2,
        judul,
        ha="center",
        va="center",
        color="white",
        fontsize=12,
        fontweight="bold",
        zorder=4,
    )

    for i, (nama, tipe, aturan) in enumerate(baris):
        yy = y - tinggi_judul - tinggi_baris * (i + 0.5)
        tebal = (
            "bold" if aturan.startswith("PK") or aturan.startswith("FK") else "normal"
        )
        ax.text(
            x + 0.12,
            yy,
            nama,
            ha="left",
            va="center",
            fontsize=9,
            fontweight=tebal,
            zorder=4,
        )
        ax.text(
            x + 1.55,
            yy,
            tipe,
            ha="left",
            va="center",
            fontsize=9,
            color="#374151",
            zorder=4,
        )
        ax.text(
            x + 2.85,
            yy,
            aturan,
            ha="left",
            va="center",
            fontsize=8,
            color="#6b7280",
            zorder=4,
        )
        if i < len(baris) - 1:
            ax.plot(
                [x + 0.08, x + lebar - 0.08],
                [yy - tinggi_baris / 2, yy - tinggi_baris / 2],
                color="#e5e7eb",
                linewidth=0.8,
                zorder=3,
            )

    return y - tinggi


def main():
    fig, ax = plt.subplots(figsize=(9.5, 4.6))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 5.4)
    ax.axis("off")

    ax.text(
        5,
        5.15,
        "ERD: kategori (1) -- (N) item",
        ha="center",
        fontsize=13,
        fontweight="bold",
    )

    bawah_kiri = gambar_tabel(ax, 0.4, 4.55, 4.1, "kategori", KATEGORI)
    gambar_tabel(ax, 5.4, 4.55, 4.2, "item", ITEM)

    # garis relasi dari kategori.id ke item.kategori_id
    y_kategori_id = 4.55 - 0.42 - 0.34 * 0.5
    y_item_fk = 4.55 - 0.42 - 0.34 * 2.5

    ax.plot([4.5, 4.95], [y_kategori_id, y_kategori_id], color="#17579F", linewidth=1.6)
    ax.plot([4.95, 4.95], [y_kategori_id, y_item_fk], color="#17579F", linewidth=1.6)
    ax.plot([4.95, 5.4], [y_item_fk, y_item_fk], color="#17579F", linewidth=1.6)
    ax.text(
        4.75,
        y_kategori_id + 0.12,
        "1",
        fontsize=10,
        color="#17579F",
        fontweight="bold",
        ha="center",
    )
    ax.text(
        5.2,
        y_item_fk + 0.12,
        "N",
        fontsize=10,
        color="#17579F",
        fontweight="bold",
        ha="center",
    )

    ax.text(
        5,
        0.22,
        "item.kategori_id REFERENCES kategori.id ON DELETE RESTRICT\n"
        "UNIQUE (judul, tanggal) mencegah agenda dobel",
        ha="center",
        fontsize=8.5,
        color="#4b5563",
    )
    ax.text(2.45, bawah_kiri - 0.35, "", fontsize=1)

    fig.tight_layout()
    fig.savefig("laporan/p12/erd_kategori_item.png", dpi=200, bbox_inches="tight")
    print("ERD dibuat: laporan/p12/erd_kategori_item.png")


if __name__ == "__main__":
    main()
