"""Fetch live TMDB results for the Action folder's rails, as the v5 rail recipes define them.

Usage: python3 -I fetch_rails.py OUT_DIR TODAY(YYYY-MM-DD)
Saves posters (w342), and for the Trending rail backdrops (w780) and English logos, plus rails.json.
"""
import datetime as dt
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
NO_TV = "16|10763|10764|10766|10767"  # animation, news, reality, soap, talk


def get(path, **params):
    params["api_key"] = KEY
    url = f"{API}{path}?{urllib.parse.urlencode(params)}"
    for attempt in range(4):
        try:
            with urllib.request.urlopen(url, timeout=30) as r:
                return json.load(r)
        except Exception:
            time.sleep(1.5 * (attempt + 1))
    raise RuntimeError(path)


def save(path, out, size):
    if not os.path.exists(out):
        for attempt in range(4):
            try:
                urllib.request.urlretrieve(f"{IMG}{size}{path}", out)
                break
            except Exception:
                time.sleep(1.5 * (attempt + 1))
    return os.path.basename(out)


def interleave(a, b, n):
    out = []
    for x, y in zip(a, b):
        out += [x, y]
    out += a[len(b):] + b[len(a):]
    seen, res = set(), []
    for r in out:
        if r["id"] in seen or not r.get("poster_path"):
            continue
        seen.add(r["id"])
        res.append(r)
    return res[:n]


def disc(media, **p):
    base = {"include_adult": "false", "language": "en-US"}
    if media == "movie":
        base["with_genres"] = "28"
        base["without_genres"] = "16"  # animation has its own folder
    else:
        base["with_genres"] = "10759"
        base["without_genres"] = NO_TV
    base.update(p)
    return [dict(r, media=media) for r in get(f"/discover/{media}", **base)["results"]]


def main():
    out, today = sys.argv[1], dt.date.fromisoformat(sys.argv[2])
    os.makedirs(out, exist_ok=True)
    d90 = (today - dt.timedelta(days=90)).isoformat()
    rails = {}

    # Trending: this week's trending action, landscape cards with backdrop and logo
    tm = [dict(r, media="movie") for r in get("/trending/movie/week")["results"] if 28 in r.get("genre_ids", [])]
    tt = [dict(r, media="tv") for r in get("/trending/tv/week")["results"] if 10759 in r.get("genre_ids", [])]
    trend = []
    for r in interleave(tm, tt, 12):
        imgs = get(f"/{r['media']}/{r['id']}/images", include_image_language="en,null")
        bds = [b for b in imgs["backdrops"] if b["iso_639_1"] is None] or imgs["backdrops"]
        logos = [l for l in imgs["logos"] if l["iso_639_1"] == "en" and l["file_path"].endswith(".png")]
        if not bds or not logos:
            continue
        bds.sort(key=lambda b: b["vote_average"], reverse=True)
        logos.sort(key=lambda l: l["vote_average"], reverse=True)
        trend.append({"title": r.get("title") or r.get("name"), "media": r["media"],
                      "bd": save(bds[0]["file_path"], f"{out}/bd-{r['id']}.jpg", "w780"),
                      "logo": save(logos[0]["file_path"], f"{out}/logo-{r['id']}.png", "w500")})
        if len(trend) == 6:
            break
    rails["Trending"] = trend

    recipes = {
        "Popular": (dict(sort_by="popularity.desc", **{"vote_count.gte": 300}),
                    dict(sort_by="popularity.desc", **{"vote_count.gte": 150})),
        "New": (dict(sort_by="popularity.desc", **{"primary_release_date.gte": d90,
                                                     "primary_release_date.lte": today.isoformat(), "vote_count.gte": 20}),
                dict(sort_by="popularity.desc", **{"first_air_date.gte": d90,
                                                     "first_air_date.lte": today.isoformat(), "vote_count.gte": 5})),
        "Top Rated": (dict(sort_by="vote_average.desc", **{"vote_count.gte": 4000}),
                      dict(sort_by="vote_average.desc", **{"vote_count.gte": 1500})),
        "Hidden Gems": (dict(sort_by="vote_average.desc", **{"vote_average.gte": 7.2, "vote_count.gte": 80, "vote_count.lte": 1500}),
                        dict(sort_by="vote_average.desc", **{"vote_average.gte": 7.6, "vote_count.gte": 80, "vote_count.lte": 1500})),
        "Classics": (dict(sort_by="vote_average.desc", **{"primary_release_date.lte": "1989-12-31", "vote_count.gte": 1500}),
                     dict(sort_by="vote_average.desc", **{"first_air_date.lte": "1989-12-31", "vote_count.gte": 300})),
    }
    for name, (mp, tp) in recipes.items():
        rows = interleave(disc("movie", **mp), disc("tv", **tp), 10)
        rails[name] = [{"title": r.get("title") or r.get("name"), "media": r["media"],
                        "year": (r.get("release_date") or r.get("first_air_date") or "")[:4],
                        "poster": save(r["poster_path"], f"{out}/po-{r['id']}.jpg", "w342")} for r in rows]
    json.dump(rails, open(f"{out}/rails.json", "w"), indent=1, ensure_ascii=False)
    for k, v in rails.items():
        print(f"{k:<12} {len(v):>2}  " + " · ".join(f"{x['title']}" for x in v[:6]))


if __name__ == "__main__":
    main()
