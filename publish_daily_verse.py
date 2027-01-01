#!/usr/bin/env python3
"""Fetch the site's own daily-verse PNG and publish it to the MARANATHA GOSPEL Facebook Page."""
import asyncio
import os
import re
import sys
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

import requests
from playwright.async_api import async_playwright

SITE_URL = "https://maranatha1.base44.app"
TZ = ZoneInfo("Africa/Porto-Novo")
GRAPH_VERSION = os.getenv("FB_GRAPH_VERSION", "v27.0")
PAGE_ID = os.environ["FB_PAGE_ID"]
PAGE_TOKEN = os.environ["FB_PAGE_ACCESS_TOKEN"]


def local_date():
    return datetime.now(TZ).date()


async def fetch_site_png(target_date):
    async with async_playwright() as p:
        browser = await p.chromium.launch()
        page = await browser.new_page(accept_downloads=True, locale="fr-FR", timezone_id="Africa/Porto-Novo")
        try:
            await page.goto(SITE_URL, wait_until="networkidle", timeout=90000)
            section = page.locator("#aujourdhui")
            await section.wait_for(state="visible", timeout=30000)
            await page.wait_for_function(
                """() => {
                  const s = document.querySelector('#aujourdhui');
                  return s && s.querySelectorAll('.scripture').length >= 1 &&
                    [...s.querySelectorAll('button')].some(b => b.innerText.trim() === "Télécharger l'image");
                }""",
                timeout=30000,
            )
            verse_text = (await section.locator(".scripture").first.inner_text()).strip()
            paragraphs = await section.locator("p").all_inner_texts()
            reference = next((x.strip() for x in paragraphs if re.search(r"\\d+\\.\\d+", x) and len(x.strip()) < 80), "")
            date_label = next((x.strip() for x in paragraphs if re.search(r"\\b\\d{1,2}\\b", x) and re.search(r"[a-zA-ZÀ-ÿ]", x) and len(x.strip()) < 60), "")
            if not verse_text or not reference or not date_label:
                raise RuntimeError(f"Impossible de lire le verset/date sur le site. Référence={reference!r}, date={date_label!r}")
            button = section.get_by_role("button", name="Télécharger l'image", exact=True)
            async with page.expect_download(timeout=60000) as download_info:
                await button.click()
            download = await download_info.value
            filename = download.suggested_filename
            expected_prefix = f"maranatha-verset-{target_date.isoformat()}-"
            if not filename.startswith(expected_prefix) or not filename.endswith(".png"):
                raise RuntimeError(f"Date du PNG incohérente : {filename}; date attendue {target_date.isoformat()}")
            output = Path("daily-verse.png")
            await download.save_as(output)
            raw = output.read_bytes()
            if len(raw) < 10_000 or not raw.startswith(b"\\x89PNG\\r\\n\\x1a\\n"):
                raise RuntimeError("Le fichier téléchargé n'est pas un PNG valide ou semble incomplet.")
            return output, verse_text, reference, date_label, filename
        finally:
            await browser.close()


def publish_photo(path: Path, caption: str):
    endpoint = f"https://graph.facebook.com/{GRAPH_VERSION}/{PAGE_ID}/photos"
    with path.open("rb") as image_file:
        response = requests.post(
            endpoint,
            data={"caption": caption, "access_token": PAGE_TOKEN, "published": "true"},
            files={"source": (path.name, image_file, "image/png")},
            timeout=120,
        )
    if not response.ok:
        # Never print the request headers or access token.
        raise RuntimeError(f"Facebook Graph API a refusé la publication (HTTP {response.status_code}): {response.text[:1200]}")
    result = response.json()
    if not result.get("id"):
        raise RuntimeError(f"Réponse Facebook inattendue : {result}")
    return result["id"]


async def main():
    today = local_date()
    path, verse, reference, date_label, filename = await fetch_site_png(today)
    caption = (
        f"📖 VERSET DU JOUR — {date_label}\\n\\n"
        f"« {verse} »\\n{reference}\\n\\n"
        "Prenons un instant pour méditer cette Parole et la mettre en pratique aujourd'hui. "
        "Que nous enseigne ce verset ? Partage ta réflexion en commentaire.\\n\\n"
        "#MaranathaGospel #VersetDuJour #ParoleDeDieu #Foi #Bénin"
    )
    post_id = publish_photo(path, caption)
    print(f"Publication Facebook réussie. Date={today.isoformat()} Référence={reference} Fichier={filename} PostID={post_id}")


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except Exception as exc:
        print(f"ÉCHEC: {exc}", file=sys.stderr)
        raise
