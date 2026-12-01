"""Fetch up to N textless stills per folder film, to be scored for headroom by score.html.

Usage: python3 -I fetch_cands.py OUT_DIR KEY=kind:id [KEY=kind:id ...]
"""
import json
import os
import sys
import time
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
KEY = open(os.path.join(HERE, "..", "..", "..", "build", ".tmdbkey")).read().strip()
N = 8


def get(path, **q):
    q["api_key"] = KEY
    for attempt in range(4):
        try:
            with urllib.request.urlopen(f"https://api.themoviedb.org/3{path}?{urllib.parse.urlencode(q)}", timeout=30) as r:
                return json.load(r)
        except Exception:
            time.sleep(1.5 * (attempt + 1))
    return {"backdrops": []}


def fetch(job):
    out, key, ref = job
    kind, tid = ref.split(":")
    bds = [b for b in get(f"/{kind}/{tid}/images", include_image_language="null")["backdrops"]
           if b["iso_639_1"] is None and b["width"] >= 1280 and abs(b["aspect_ratio"] - 1.778) < .02]
    bds.sort(key=lambda b: (b["vote_average"], b["width"]), reverse=True)
    saved = 0
    for n, b in enumerate(bds[:N]):
        dst = os.path.join(out, f"{key}-{n}.jpg")
        for attempt in range(4):
            try:
                if not os.path.exists(dst):
                    urllib.request.urlretrieve(f"https://image.tmdb.org/t/p/w1280{b['file_path']}", dst)
                saved += 1
                break
            except Exception:
                time.sleep(1.5 * (attempt + 1))
    return key, saved


def main():
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    jobs = [(out, *a.split("=", 1)) for a in sys.argv[2:]]
    with ThreadPoolExecutor(6) as ex:
        for key, n in ex.map(fetch, jobs):
            print(f"{key:<36} {n}")


if __name__ == "__main__":
    main()
