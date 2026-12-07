"""
Scraping des sets de skins officiels du wiki League of Legends.

1. Page Official_Sets  -> sets + skins (champion, skin, variant)
2. API MediaWiki (Tooltip/Skin) -> prix, description, image, date de sortie

Sortie : skins_sets.csv (et un cache JSON pour ne pas refaire les requêtes).
"""

# scrap complet prend environ 20min
# peut réduire le nombre de skins à scraper à `skins = get_skins_from_page()` en ajoutant par exemple skins[:20]

import json
import re
import time
from pathlib import Path
from urllib.parse import urljoin

import pandas as pd
import requests
from bs4 import BeautifulSoup

BASE = "https://wiki.leagueoflegends.com"
PAGE_URL = f"{BASE}/en-us/Champion_skin/Skin_themes/Official_Sets"
API_URL = f"{BASE}/en-us/api.php"
HEADERS = {
    "User-Agent": "garen is the best champ"
}
CACHE_FILE = Path("tooltips_cache.json")
PAUSE = 0.4  


# Page des sets 
def get_skins_from_page():
    r = requests.get(PAGE_URL, headers=HEADERS, timeout=30)
    r.raise_for_status()
    soup = BeautifulSoup(r.text, "html.parser")

    rows = []
    for tr in soup.select("tr"):
        th = tr.find("th", recursive=False)
        td = tr.find("td", recursive=False)
        if not th or not td:
            continue
        set_name = th.get_text(strip=True)
        for icon in td.select("span.skin-icon"):
            rows.append(
                {
                    "set": set_name,
                    "champion": icon.get("data-champion"),
                    "skin": icon.get("data-skin"),
                    "variant": icon.get("data-param", ""),
                    "game": icon.get("data-game", "lol"),
                }
            )
    return rows


# récupération hover data via l'API
def fetch_tooltip_html(champion, skin, variant="", game="lol"):
    wikitext = (
        "{{Tooltip/Skin|champion=%s|skin=%s|variant=%s|game=%s}}"
        % (champion, skin, variant, game)
    )
    params = {
        "action": "parse",
        "format": "json",
        "disablelimitreport": "true",
        "prop": "text",
        "contentmodel": "wikitext",
        "text": wikitext,
    }
    r = requests.get(API_URL, params=params, headers=HEADERS, timeout=30)
    r.raise_for_status()
    return r.json()["parse"]["text"]["*"]


def parse_tooltip(html):
    soup = BeautifulSoup(html, "html.parser")
    out = {"nom_complet": None, "prix_rp": None, "date_sortie": None,
           "description": None, "image_url": None}

    img = soup.select_one("div.tooltip-bg-image img")
    if img and img.get("src"):
        out["image_url"] = urljoin(BASE, img["src"])

    feat = soup.select_one("div.skin-features")
    if not feat:
        return out

    name = feat.select_one("span[style*='text-transform']")
    if name:
        out["nom_complet"] = name.get_text(strip=True)

    rp = feat.find("img", alt=re.compile(r"\d+\s*RP"))
    if rp:
        out["prix_rp"] = int(re.search(r"(\d+)\s*RP", rp["alt"]).group(1))

    m = re.search(r"\d{1,2}-[A-Za-z]{3}-\d{4}", feat.get_text(" ", strip=True))
    if m:
        out["date_sortie"] = m.group(0)

    desc = feat.select_one("div[style*='justify']")
    if desc:
        out["description"] = desc.get_text(" ", strip=True)

    return out


# Main 
def main():
    skins = get_skins_from_page()
    print(f"{len(skins)} entrées trouvées sur la page")

    cache = json.loads(CACHE_FILE.read_text("utf-8")) if CACHE_FILE.exists() else {}
    errors = []

    for i, s in enumerate(skins, 1):
        key = f"{s['champion']}|{s['skin']}|{s['variant']}|{s['game']}"
        if key not in cache:
            try:
                html = fetch_tooltip_html(s["champion"], s["skin"], s["variant"], s["game"])
                cache[key] = parse_tooltip(html)
            except Exception as e:  
                errors.append((key, str(e)))
                continue
            time.sleep(PAUSE)
            if i % 25 == 0:
                CACHE_FILE.write_text(json.dumps(cache, ensure_ascii=False), "utf-8")
                print(f"{i}/{len(skins)}")
        s.update(cache[key])

    CACHE_FILE.write_text(json.dumps(cache, ensure_ascii=False), "utf-8")

    df = pd.DataFrame(skins)
    df.to_csv("skins_sets.csv", index=False, encoding="utf-8")
    print(df.head())
    print(f"{len(df)} lignes, {len(errors)} erreurs")
    for k, e in errors[:20]:
        print("ERREUR:", k, e)


if __name__ == "__main__":
    main()