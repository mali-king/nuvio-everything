"""Cover art for Everything v5: every folder's plate and cut-out at 1920 px, ready for the renderer.

Usage (from the repo root):
  python3 -I build/v5/covers.py design     the 63 designed covers: board / work stills, and the 35 the
                                           headroom scorer replaced, matched back to TMDB at full size
  python3 -I build/v5/covers.py cands      candidates for every other scene and brand cover: 8 textless
                                           stills each at 780 px, cut out, as 960 px WebP for score.html
  python3 -I build/v5/covers.py pick FILE  FILE: {key: n} the scorer chose; fetches those stills at full size
  python3 -I build/v5/covers.py people     portraits and plates for the stars and directors not designed yet
  python3 -I build/v5/covers.py logos      logos at up to 1400 px
Everything lands in design/v5/final/{p,c,l}/ as WebP, named by folder key (row--slug).
"""
import json
import os
import shutil
import subprocess
import sys
import time
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
V5 = os.path.join(ROOT, "design", "v5")
FINAL = os.path.join(V5, "final")
WORK = os.path.join(V5, "work")
BOARD = os.path.join(ROOT, "board", "assets")
CUTOUT = os.path.join(ROOT, "build", "cutout")
KEY = open(os.path.join(ROOT, "build", ".tmdbkey")).read().strip()
COVERS = json.load(open(os.path.join(ROOT, "dist", "v5", "folders.json")))["covers"]

# v5 folder key -> the design board's key for the 63 covers drawn on the design page
DESIGN = {
    **{f"streaming--{s}": f"streaming-services--{s}" for s in ("netflix", "prime-video", "disney-plus", "hbo-max", "apple-tv", "crunchyroll", "jiohotstar")},
    **{f"universes--{s}": f"uni--{s}" for s in ("mcu", "star-wars", "middle-earth", "wizarding-world", "spy-universe", "kgf")},
    **{f"genres--{s}": f"genres--{s}" for s in ("action", "horror", "thriller", "romance", "comedy", "drama")},
    **{f"indian-cinema--{s}": f"ind--{s}" for s in ("bollywood", "kollywood", "mollywood", "sandalwood", "bengali")},
    "indian-cinema--tollywood": "around-the-world--indian",
    **{f"around-the-world--{s}": f"around-the-world--{s}" for s in ("african", "k-drama", "anime", "japanese", "spanish", "turkish", "french")},
    **{f"moods-and-themes--{s}": f"moods-and-themes--{s}" for s in ("christmas", "heists", "true-crime", "spies", "superheroes")},
    "moods-and-themes--feel-good": "mood--feel-good", "moods-and-themes--mind-benders": "mood--mind-benders",
    "the-canon--imdb-top-250": "the-canon--imdb-top-250", "the-canon--best-picture": "the-canon--best-picture",
    "the-canon--a24": "the-canon--a24", "the-canon--letterboxd-250": "canon--letterboxd-250",
    **{f"decades--{d}": f"decades--{d}" for d in ("70s", "80s", "90s", "2000s", "2010s", "2020s")},
}
# The 35 design stills the headroom scorer replaced: board key -> (film, candidate index)
REPLACED = {
    "around-the-world--african": ("movie:1013865", 2), "around-the-world--anime": ("tv:85937", 1), "around-the-world--turkish": ("movie:637920", 7),
    "canon--letterboxd-250": ("movie:346", 1), "canon--palme-dor": ("movie:1064213", 7), "decades--2010s": ("movie:284054", 1),
    "decades--70s": ("movie:1366", 6), "decades--90s": ("movie:680", 1), "genres--comedy": ("movie:120467", 0), "genres--drama": ("movie:244786", 5),
    "genres--horror": ("movie:1233413", 4), "ind--bengali": ("movie:5801", 3), "ind--bollywood": ("movie:664332", 6),
    "ind--kollywood": ("movie:743563", 5), "ind--sandalwood": ("movie:858485", 0), "mood--feel-good": ("movie:346648", 6),
    "mood--mind-benders": ("movie:603", 4), "moods-and-themes--christmas": ("movie:771", 6), "moods-and-themes--heists": ("movie:161", 6),
    "moods-and-themes--spies": ("movie:353081", 3), "moods-and-themes--superheroes": ("movie:414906", 6),
    "moods-and-themes--true-crime": ("movie:1949", 4), "streaming-services--apple-tv": ("tv:95396", 7),
    "streaming-services--crunchyroll": ("tv:127532", 0), "streaming-services--disney-plus": ("tv:83867", 5),
    "streaming-services--hbo-max": ("tv:100088", 7), "streaming-services--jiohotstar": ("tv:104913", 0),
    "the-canon--a24": ("movie:545611", 6), "the-canon--imdb-top-250": ("movie:238", 5), "uni--mcu": ("movie:299534", 4),
    "uni--middle-earth": ("movie:120", 2), "uni--spy-universe": ("movie:864692", 5), "uni--star-wars": ("tv:82856", 5),
    "uni--wizarding-world": ("movie:12445", 4),
}
PEOPLE_DESIGNED = {"lupita-nyongo", "shah-rukh-khan", "zendaya", "prabhas", "denzel-washington", "rajinikanth",
                   "christopher-nolan", "ss-rajamouli", "wanuri-kahiu", "denis-villeneuve", "bong-joon-ho", "mani-ratnam"}


def api(path, **q):
    q["api_key"] = KEY
    url = f"https://api.themoviedb.org/3{path}?{urllib.parse.urlencode(q)}"
    for attempt in range(5):
        try:
            with urllib.request.urlopen(url, timeout=30) as r:
                return json.load(r)
        except Exception:
            time.sleep(1 + attempt)
    raise RuntimeError(path)


def fetch(file_path, dst, size="original"):
    if os.path.exists(dst) and os.path.getsize(dst) > 1000:
        return dst
    for attempt in range(5):
        try:
            urllib.request.urlretrieve(f"https://image.tmdb.org/t/p/{size}{file_path}", dst)
            return dst
        except Exception:
            time.sleep(1 + attempt)
    raise RuntimeError(file_path)


def magick(*args):
    subprocess.run(["magick", *args], check=True)


def plate_webp(src, key):
    os.makedirs(f"{FINAL}/p", exist_ok=True)
    magick(src, "-resize", "1920x1080^", "-gravity", "center", "-extent", "1920x1080", "-quality", "86", f"{FINAL}/p/{key}.webp")


def cut_webp(src, key, portrait=False):
    os.makedirs(f"{FINAL}/c", exist_ok=True)
    if portrait:
        magick(src, "-trim", "+repage", "-resize", "x1400>", "-quality", "88", "-define", "webp:alpha-quality=92", f"{FINAL}/c/{key}.webp")
    else:
        magick(src, "-background", "none", "-resize", "1920x1080^", "-gravity", "center", "-extent", "1920x1080",
               "-quality", "88", "-define", "webp:alpha-quality=92", f"{FINAL}/c/{key}.webp")


def cutout(pairs):
    """pairs: [(in.jpg, out.png)]; macOS Vision cuts the subject out. Returns the outputs that exist."""
    todo = [p for p in pairs if not os.path.exists(p[1])]
    for i in range(0, len(todo), 40):
        args = [x for p in todo[i:i + 40] for x in p]
        subprocess.run([CUTOUT, *args], check=False, stdout=subprocess.DEVNULL)
    return [p for p in pairs if os.path.exists(p[1])]


def resolve(ref):
    """'movie:123' or 'movie|Title|Year' -> ('movie', id)."""
    if "|" not in ref:
        kind, tid = ref.split(":")
        return kind, int(tid)
    kind, title, year = ref.split("|")
    q = {"query": title, ("year" if kind == "movie" else "first_air_date_year"): year}
    res = api(f"/search/{kind}", **q)["results"] or api(f"/search/{kind}", query=title)["results"]
    if not res:
        raise SystemExit(f"not found: {ref}")
    return kind, max(res[:5], key=lambda r: r.get("vote_count", 0))["id"]


def backdrops(kind, tid, min_w=1280):
    """Textless 16:9 stills, best voted first; smaller ones only when a title has none that large."""
    all_bds = [b for b in api(f"/{kind}/{tid}/images", include_image_language="null")["backdrops"]
               if b["iso_639_1"] is None and abs(b["aspect_ratio"] - 1.778) < .02]
    bds = [b for b in all_bds if b["width"] >= min_w] or [b for b in all_bds if b["width"] >= 780]
    bds.sort(key=lambda b: (b["vote_average"], b["width"]), reverse=True)
    return bds


def signature(path):
    out = subprocess.run(["magick", path, "-resize", "32x18!", "-colorspace", "gray", "-depth", "8", "gray:-"],
                         check=True, capture_output=True).stdout
    return list(out)


def design():
    """The 63 designed covers at full size."""
    src_dir = os.path.join(WORK, "full")
    os.makedirs(src_dir, exist_ok=True)
    jobs, cut_pairs = [], []
    for key, dk in DESIGN.items():
        if dk in REPLACED:
            ref, n = REPLACED[dk]
            kind, tid = resolve(ref)
            local = os.path.join(WORK, "cand", f"{dk}-{n}.jpg")
            mine = signature(local)
            # The chosen still was candidate n of the film's best-voted eight; look among the top twelve today.
            top = backdrops(kind, tid)[:12]
            with ThreadPoolExecutor(6) as ex:
                thumbs = list(ex.map(lambda b: fetch(b["file_path"], os.path.join(src_dir, f"t{b['file_path'].replace('/', '_')}"), "w300"), top))
            best = min(((sum(abs(x - y) for x, y in zip(mine, signature(t))), b) for t, b in zip(thumbs, top)), key=lambda r: r[0])
            dst = os.path.join(src_dir, f"{key}.jpg")
            full = fetch(best[1]["file_path"], os.path.join(src_dir, f"o-{key}.jpg"))
            magick(full, "-resize", "1920x1080^", "-gravity", "center", "-extent", "1920x1080", "-quality", "94", dst)
            print(f"{key:<40} matched {best[1]['file_path']} ({best[1]['width']} px, distance {best[0]})")
            cut_pairs.append((dst, os.path.join(src_dir, f"{key}.png")))
            jobs.append((key, dst))
        elif os.path.exists(os.path.join(WORK, "still", f"{dk}.jpg")):
            jobs.append((key, os.path.join(WORK, "still", f"{dk}.jpg")))
            shutil.copy(os.path.join(WORK, "cut", f"{dk}.png"), os.path.join(src_dir, f"{key}.png"))
        else:
            jobs.append((key, os.path.join(BOARD, "hi", "still", f"{dk}.jpg")))
            shutil.copy(os.path.join(BOARD, "st", "cut", f"{dk}.png"), os.path.join(src_dir, f"{key}.png"))
    cutout(cut_pairs)
    for key, src in jobs:
        plate_webp(src, key)
        cut_webp(os.path.join(src_dir, f"{key}.png"), key)
    # the twelve designed portraits and their plates
    for slug in PEOPLE_DESIGNED:
        row = "stars" if f"stars--{slug}" in COVERS else "directors"
        key = f"{row}--{slug}"
        pk = ("star--" if row == "stars" else "dir--") + slug
        plate_webp(os.path.join(WORK, "still", f"plate--{slug}.jpg"), key)
        cut_webp(os.path.join(WORK, "cut", f"{pk}.png"), key, portrait=True)
    print(len(jobs), "designed scene and brand covers,", len(PEOPLE_DESIGNED), "portraits")


def todo_keys():
    return [k for k, v in COVERS.items() if v["t"] in ("scene", "brand") and k not in DESIGN]


def cands():
    out = os.path.join(WORK, "cand5")
    os.makedirs(out, exist_ok=True)
    os.makedirs(os.path.join(V5, "site", "cand5", "p"), exist_ok=True)
    os.makedirs(os.path.join(V5, "site", "cand5", "c"), exist_ok=True)
    index = {}

    def one(key):
        kind, tid = resolve(COVERS[key]["still"])
        bds = backdrops(kind, tid)[:8]
        files = []
        for n, b in enumerate(bds):
            files.append(fetch(b["file_path"], os.path.join(out, f"{key}-{n}.jpg"), "w780"))
        return key, {"ref": f"{kind}:{tid}", "paths": [b["file_path"] for b in bds]}

    with ThreadPoolExecutor(6) as ex:
        for key, v in ex.map(one, todo_keys()):
            index[key] = v
            print(f"{key:<44} {v['ref']:<16} {len(v['paths'])} stills")
    json.dump(index, open(os.path.join(out, "index.json"), "w"), indent=1)
    pairs = [(os.path.join(out, f"{k}-{n}.jpg"), os.path.join(out, f"{k}-{n}.png")) for k, v in index.items() for n in range(len(v["paths"]))]
    done = cutout(pairs)
    for jpg, png in done:
        name = os.path.basename(jpg)[:-4]
        magick(jpg, "-resize", "960x540^", "-gravity", "center", "-extent", "960x540", "-quality", "80", f"{V5}/site/cand5/p/{name}.webp")
        magick(png, "-background", "none", "-resize", "960x540^", "-gravity", "center", "-extent", "960x540", "-quality", "82",
               "-define", "webp:alpha-quality=90", f"{V5}/site/cand5/c/{name}.webp")
    print(len(done), "of", len(pairs), "candidates have a subject")


def pick(path):
    chosen = json.load(open(path))
    index = json.load(open(os.path.join(WORK, "cand5", "index.json")))
    src_dir = os.path.join(WORK, "full")
    os.makedirs(src_dir, exist_ok=True)
    pairs = []
    for key, n in chosen.items():
        full = fetch(index[key]["paths"][n], os.path.join(src_dir, f"o-{key}.jpg"))
        dst = os.path.join(src_dir, f"{key}.jpg")
        magick(full, "-resize", "1920x1080^", "-gravity", "center", "-extent", "1920x1080", "-quality", "94", dst)
        pairs.append((dst, os.path.join(src_dir, f"{key}.png")))
    for jpg, png in cutout(pairs):
        key = os.path.basename(jpg)[:-4]
        plate_webp(jpg, key)
        cut_webp(png, key)
    missing = [k for k in chosen if not os.path.exists(f"{FINAL}/c/{k}.webp")]
    print(len(chosen) - len(missing), "picked;", "no subject found:", missing)


def people():
    src_dir = os.path.join(WORK, "people")
    os.makedirs(src_dir, exist_ok=True)
    pairs, plates = [], []
    for key, v in COVERS.items():
        if v["t"] != "person" or key.split("--")[1] in PEOPLE_DESIGNED:
            continue
        allp = api(f"/person/{v['person']}/images")["profiles"]
        prof = [p for p in allp if p["height"] >= 900] or [p for p in allp if p["height"] >= 500]
        prof.sort(key=lambda p: (p["vote_average"], p["height"]), reverse=True)
        portrait = fetch(prof[0]["file_path"], os.path.join(src_dir, f"{key}.jpg"))
        pairs.append((portrait, os.path.join(src_dir, f"{key}.png")))
        kind, tid = resolve(v["still"])
        bd = backdrops(kind, tid)[0]
        plates.append((key, fetch(bd["file_path"], os.path.join(src_dir, f"plate-{key}.jpg"), "w1920")))
        print(f"{key:<36} portrait {prof[0]['file_path']}  plate {kind}:{tid}")
    for jpg, png in cutout(pairs):
        cut_webp(png, os.path.basename(jpg)[:-4], portrait=True)
    for key, src in plates:
        plate_webp(src, key)


def logos():
    os.makedirs(f"{FINAL}/l", exist_ok=True)
    srcs = {**{os.path.splitext(f)[0]: os.path.join(BOARD, "hi", "logo", f) for f in os.listdir(os.path.join(BOARD, "hi", "logo"))},
            "mubi": "/Users/elmarco/Projects/nuvio-collections/build/assets/logos/mubi.png",
            "uni--star-wars": os.path.join(WORK, "logo", "uni--star-wars.png"),
            "uni--middle-earth": os.path.join(WORK, "logo", "uni--middle-earth.png")}
    for name in sorted({v["logo"] for v in COVERS.values() if v.get("logo")}):
        magick(srcs[name], "-trim", "+repage", "-resize", "1400x520>", "-quality", "94", f"{FINAL}/l/{name}.webp")
    print(len(os.listdir(f"{FINAL}/l")), "logos")


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd != "clean":
        {"design": design, "cands": cands, "people": people, "logos": logos}.get(cmd, lambda: pick(sys.argv[2]))()


def clean_plates():
    """Erase the star from each scene and brand plate (normalized blur fill), so the hover loop's parallax shows
    soft background behind the cut-out instead of a second copy of the star. The original plates go to final/p0/."""
    import tempfile
    os.makedirs(f"{FINAL}/p0", exist_ok=True)
    keys = [k for k, v in COVERS.items() if v["t"] in ("scene", "brand")]

    def one(key):
        src = f"{FINAL}/p0/{key}.webp"
        if not os.path.exists(src):
            shutil.copy(f"{FINAL}/p/{key}.webp", src)
        with tempfile.TemporaryDirectory() as t:
            m = f"{t}/m.png"; inv = f"{t}/inv.png"; small = f"{t}/s.png"; fill = f"{t}/fill.png"
            # the star's area, grown a little so its edge pixels go too
            magick(f"{FINAL}/c/{key}.webp", "-alpha", "extract", "-threshold", "20%", "-morphology", "Dilate", "Disk:10", "-blur", "0x4", m)
            magick(m, "-negate", inv)
            # fill = blur(plate * keep) / blur(keep), worked out at 320 px: it is soft by nature
            magick(src, inv, "-compose", "Multiply", "-composite", "-resize", "320x180!", "-blur", "0x14", f"{t}/a.png")
            magick(inv, "-resize", "320x180!", "-blur", "0x14", f"{t}/b.png")
            magick(f"{t}/a.png", f"{t}/b.png", "-fx", "v.r>0.02 ? u/v : u", "-resize", "1920x1080!", "-blur", "0x6", fill)
            magick(src, fill, m, "-composite", "-quality", "86", f"{FINAL}/p/{key}.webp")
        return key

    with ThreadPoolExecutor(6) as ex:
        done = list(ex.map(one, keys))
    print(len(done), "clean plates")


if __name__ == "__main__" and sys.argv[1] == "clean":
    clean_plates()
