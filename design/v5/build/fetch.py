"""Fetch candidate art for the v5 design board from TMDB.

Usage: python3 -I fetch.py OUT_DIR
For every entry in ITEMS it resolves the title or person, then saves up to N textless
backdrops (or profile photos for people) and, where asked, the English title logo.
Writes OUT_DIR/index.json: key -> {"kind", "tmdb", "cands": [...], "logo": path|None}.
"""
import json
import os
import sys
import time
import urllib.parse
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
KEY = open(os.path.join(HERE, "..", "..", "..", "build", ".tmdbkey")).read().strip()
API = "https://api.themoviedb.org/3"
IMG = "https://image.tmdb.org/t/p/"
N = 3

# key: (kind, query, year, logo?)   kind: movie | tv | person | company
ITEMS = {
    # Universes: plate from a defining film, the franchise logo as the headline
    "uni--mcu": ("movie", "Avengers: Endgame", 2019, "company:420"),
    "uni--star-wars": ("tv", "The Mandalorian", 2019, "movie:11"),
    "uni--middle-earth": ("movie", "The Lord of the Rings: The Fellowship of the Ring", 2001, "self"),
    "uni--wizarding-world": ("movie", "Harry Potter and the Deathly Hallows: Part 2", 2011, "self"),
    "uni--spy-universe": ("movie", "Pathaan", 2023, None),
    "uni--kgf": ("movie", "K.G.F: Chapter 2", 2022, "self"),
    # Indian cinema, by language
    "ind--bollywood": ("movie", "Gangubai Kathiawadi", 2022, None),
    "ind--kollywood": ("movie", "Vikram", 2022, None),
    "ind--mollywood": ("movie", "Manjummel Boys", 2024, None),
    "ind--sandalwood": ("movie", "Kantara", 2022, None),
    "ind--bengali": ("movie", "Pather Panchali", 1955, None),
    # New moods
    "mood--feel-good": ("movie", "Paddington 2", 2017, None),
    "mood--mind-benders": ("movie", "The Matrix", 1999, None),
    # The Canon, new plates
    "canon--letterboxd-250": ("movie", "Seven Samurai", 1954, None),
    "canon--palme-dor": ("movie", "Anora", 2024, None),
    # Stars: portrait in front of the name, plate from one of their films
    "star--lupita-nyongo": ("person", "Lupita Nyong'o", None, None),
    "star--shah-rukh-khan": ("person", "Shah Rukh Khan", None, None),
    "star--zendaya": ("person", "Zendaya", None, None),
    "star--prabhas": ("person", "Prabhas", None, None),
    "star--denzel-washington": ("person", "Denzel Washington", None, None),
    "star--rajinikanth": ("person", "Rajinikanth", None, None),
    "plate--lupita-nyongo": ("movie", "A Quiet Place: Day One", 2024, None),
    "plate--shah-rukh-khan": ("movie", "Jawan", 2023, None),
    "plate--zendaya": ("movie", "Challengers", 2024, None),
    "plate--prabhas": ("movie", "Kalki 2898-AD", 2024, None),
    "plate--denzel-washington": ("movie", "Gladiator II", 2024, None),
    "plate--rajinikanth": ("movie", "Jailer", 2023, None),
    # Directors
    "dir--christopher-nolan": ("person", "Christopher Nolan", None, None),
    "dir--ss-rajamouli": ("person", "S. S. Rajamouli", None, None),
    "dir--denis-villeneuve": ("person", "Denis Villeneuve", None, None),
    "dir--wanuri-kahiu": ("person", "Wanuri Kahiu", None, None),
    "dir--bong-joon-ho": ("person", "Bong Joon-ho", None, None),
    "dir--mani-ratnam": ("person", "Mani Ratnam", None, None),
    "plate--christopher-nolan": ("movie", "Interstellar", 2014, None),
    "plate--ss-rajamouli": ("movie", "Baahubali 2: The Conclusion", 2017, None),
    "plate--denis-villeneuve": ("movie", "Arrival", 2016, None),
    "plate--wanuri-kahiu": ("movie", "Rafiki", 2018, None),
    "plate--bong-joon-ho": ("movie", "Parasite", 2019, None),
    "plate--mani-ratnam": ("movie", "Ponniyin Selvan: Part I", 2022, None),
}


def get(path, **params):
    params["api_key"] = KEY
    url = f"{API}{path}?{urllib.parse.urlencode(params)}"
    for attempt in range(4):
        try:
            with urllib.request.urlopen(url, timeout=30) as r:
                return json.load(r)
        except Exception:
            time.sleep(1.5 * (attempt + 1))
    raise RuntimeError(f"TMDB request failed: {path}")


def save(src_path, out, size="original"):
    if os.path.exists(out):
        return out
    for attempt in range(4):
        try:
            urllib.request.urlretrieve(f"{IMG}{size}{src_path}", out)
            return out
        except Exception:
            time.sleep(1.5 * (attempt + 1))
    raise RuntimeError(f"download failed: {src_path}")


def resolve(kind, query, year):
    if kind == "person":
        res = get("/search/person", query=query)["results"]
        return res[0]["id"] if res else None
    params = {"query": query}
    if year:
        params["year" if kind == "movie" else "first_air_date_year"] = year
    res = get(f"/search/{kind}", **params)["results"]
    if not res and year:
        res = get(f"/search/{kind}", query=query)["results"]
    return max(res[:5], key=lambda r: r.get("vote_count", 0))["id"] if res else None


def score(img):
    return img.get("vote_average", 0) * 10 + min(img.get("vote_count", 0), 20) + img["width"] / 1000


def main():
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    index = {}
    for key, (kind, query, year, logo) in ITEMS.items():
        tid = resolve(kind, query, year)
        if not tid:
            print("NOT FOUND", key, query)
            continue
        entry = {"kind": kind, "tmdb": f"{kind}:{tid}", "query": query, "cands": [], "logo": None}
        if kind == "person":
            imgs = get(f"/person/{tid}/images")["profiles"]
            imgs = sorted([i for i in imgs if i["height"] >= 900], key=score, reverse=True)[:N]
            for n, i in enumerate(imgs):
                entry["cands"].append(save(i["file_path"], os.path.join(out, f"{key}-{n}.jpg")))
        else:
            imgs = get(f"/{kind}/{tid}/images", include_image_language="null,en")
            bds = [i for i in imgs["backdrops"] if i["iso_639_1"] is None and i["width"] >= 1920]
            bds = sorted(bds, key=score, reverse=True)[:N]
            for n, i in enumerate(bds):
                entry["cands"].append(save(i["file_path"], os.path.join(out, f"{key}-{n}.jpg"), "w1920"))
            if logo:
                lk, lid = ("movie", tid) if logo == "self" else logo.split(":")
                if lk == "self":
                    lk = kind
                if lk == "company":
                    logos = get(f"/company/{lid}/images")["logos"]
                else:
                    logos = get(f"/{lk if lk != 'self' else kind}/{lid}/images",
                                include_image_language="en,null")["logos"]
                logos = [l for l in logos if l["file_path"].endswith((".png", ".svg"))]
                logos = sorted(logos, key=lambda l: (l.get("iso_639_1") == "en", score(l)), reverse=True)
                if logos:
                    ext = os.path.splitext(logos[0]["file_path"])[1]
                    entry["logo"] = save(logos[0]["file_path"], os.path.join(out, f"{key}-logo{ext}"))
        index[key] = entry
        print(f"{key:<28} {entry['tmdb']:<16} {len(entry['cands'])} cand  logo={'y' if entry['logo'] else '-'}")
    json.dump(index, open(os.path.join(out, "index.json"), "w"), indent=1)


if __name__ == "__main__":
    main()
