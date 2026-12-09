"""Tangkapan layar bukti data masih ada setelah server FastAPI di-restart."""

import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

KELUARAN = Path(__file__).resolve().parent
API = "http://127.0.0.1:8000"


def main():
    id_item = sys.argv[1]

    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(viewport={"width": 1280, "height": 900})
        page.goto(f"{API}/docs", wait_until="networkidle")
        page.wait_for_timeout(1200)

        blok = page.locator(
            "div.opblock",
            has=page.locator(".opblock-summary-path", has_text="/items/{item_id}"),
        )
        blok = blok.filter(has_text="get")
        blok = (
            page.locator("div.opblock-get")
            .filter(
                has=page.locator(".opblock-summary-path", has_text="/items/{item_id}")
            )
            .first
        )
        blok.locator(".opblock-summary").first.click()
        page.wait_for_timeout(600)
        blok.get_by_role("button", name="Try it out").first.click()
        page.wait_for_timeout(600)
        blok.locator("input").first.fill(str(id_item))
        blok.get_by_role("button", name="Execute").first.click()
        page.wait_for_timeout(1800)

        blok.scroll_into_view_if_needed()
        page.wait_for_timeout(400)
        blok.screenshot(path=str(KELUARAN / "12_swagger_setelah_restart.png"))
        print("  -> 12_swagger_setelah_restart.png")
        browser.close()


if __name__ == "__main__":
    main()
