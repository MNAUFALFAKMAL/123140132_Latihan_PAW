"""Mengambil tangkapan layar asli untuk laporan PDF.

Dijalankan setelah backend FastAPI hidup di http://127.0.0.1:8000
dan frontend Vite hidup di http://localhost:5173.
"""

import json
import sys
import time
from pathlib import Path

from playwright.sync_api import sync_playwright

KELUARAN = Path(__file__).resolve().parent
API = "http://127.0.0.1:8000"
WEB = "http://localhost:5173"


def tunggu_tenang(page, jeda=0.6):
    page.wait_for_timeout(int(jeda * 1000))


def ambil_operasi(page, path, method):
    """Kembalikan locator opblock Swagger untuk path+method tertentu."""
    blok = page.locator(
        "div.opblock", has=page.locator(".opblock-summary-path", has_text=path)
    )
    for i in range(blok.count()):
        kandidat = blok.nth(i)
        kelas = kandidat.get_attribute("class") or ""
        if f"opblock-{method}" in kelas:
            return kandidat
    raise RuntimeError(f"Operasi {method.upper()} {path} tidak ditemukan di Swagger")


def siapkan(page, blok):
    """Buka operasi dan klik Try it out supaya input parameter muncul."""
    if not blok.locator(".opblock-body").is_visible():
        blok.locator(".opblock-summary").first.click()
        tunggu_tenang(page)

    tombol_try = blok.get_by_role("button", name="Try it out")
    if tombol_try.count() > 0 and tombol_try.first.is_visible():
        tombol_try.first.click()
        tunggu_tenang(page)


def eksekusi(page, blok, body=None):
    if body is not None:
        area = blok.locator("textarea")
        area.first.fill(json.dumps(body, indent=2))
        tunggu_tenang(page, 0.3)

    blok.get_by_role("button", name="Execute").first.click()
    tunggu_tenang(page, 1.5)


def jalankan_operasi(page, blok, body=None):
    siapkan(page, blok)
    eksekusi(page, blok, body)


def simpan(blok, nama):
    blok.scroll_into_view_if_needed()
    tunggu_tenang(blok.page, 0.4)
    blok.screenshot(path=str(KELUARAN / f"{nama}.png"))
    print(f"  -> {nama}.png")


def main():
    dengan_web = "--tanpa-web" not in sys.argv

    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(viewport={"width": 1280, "height": 900})
        page.goto(f"{API}/docs", wait_until="networkidle")
        tunggu_tenang(page, 1.2)

        page.screenshot(path=str(KELUARAN / "01_swagger_docs.png"), full_page=False)
        print("  -> 01_swagger_docs.png")

        # GET /items sebelum ada perubahan
        blok_get = ambil_operasi(page, "/items", "get")
        jalankan_operasi(page, blok_get)
        simpan(blok_get, "02_get_items")

        # POST /items
        blok_post = ambil_operasi(page, "/items", "post")
        jalankan_operasi(
            page,
            blok_post,
            {
                "judul": "Seminar Data Science HMIF",
                "kategori_id": 1,
                "tanggal": "2026-12-15",
                "lokasi": "Gedung A ITERA",
                "penyelenggara": "HMIF ITERA",
            },
        )
        simpan(blok_post, "03_post_items")

        # Ambil id terbaru untuk PUT dan DELETE
        id_item = page.evaluate(
            """async () => {
                const r = await fetch('http://127.0.0.1:8000/items');
                const d = await r.json();
                return d.length ? d[d.length - 1].id : null;
            }"""
        )
        if id_item is None:
            raise RuntimeError("Tidak ada item untuk diuji PUT/DELETE")
        print(f"  id item uji: {id_item}")

        # GET /items sesudah POST (memastikan data masuk)
        jalankan_operasi(page, blok_get)
        simpan(blok_get, "04_get_items_setelah_post")

        # PUT /items/{id}
        blok_put = ambil_operasi(page, "/items/{item_id}", "put")
        siapkan(page, blok_put)
        blok_put.locator("input").first.fill(str(id_item))
        eksekusi(
            page,
            blok_put,
            {
                "judul": "Seminar Data Science HMIF (revisi)",
                "kategori_id": 1,
                "tanggal": "2026-12-16",
                "lokasi": "Gedung B ITERA",
                "penyelenggara": "HMIF ITERA",
            },
        )
        simpan(blok_put, "05_put_items")

        # DELETE /items/{id}
        blok_del = ambil_operasi(page, "/items/{item_id}", "delete")
        siapkan(page, blok_del)
        blok_del.locator("input").first.fill(str(id_item))
        eksekusi(page, blok_del)
        simpan(blok_del, "06_delete_items")

        # 404: DELETE id yang sudah tidak ada
        blok_del.locator("input").first.fill(str(id_item))
        eksekusi(page, blok_del)
        simpan(blok_del, "07_delete_404")

        if dengan_web:
            web = browser.new_page(viewport={"width": 1280, "height": 900})
            for rute, nama in [
                ("/", "08_web_beranda"),
                ("/koleksi", "09_web_koleksi"),
                ("/tambah", "10_web_tambah"),
                ("/statistik", "11_web_statistik"),
            ]:
                web.goto(f"{WEB}{rute}", wait_until="networkidle")
                tunggu_tenang(web, 0.8)
                web.screenshot(path=str(KELUARAN / f"{nama}.png"))
                print(f"  -> {nama}.png")

        browser.close()

    print("Selesai.")


if __name__ == "__main__":
    time.sleep(0.1)
    main()
