"""Everything v5 looks: art and import files for Title Card, Breakout, Stage and Focus Pull (tag v5-looks),
the Cinema set (Clearlogo, Duotone and Ambient; tag v5-cinema), and the Studio set (A–H; tag v5-studio).

Usage (from the repo root):
  python3 -I build/v5/looks.py art             stills and cut-outs at full size -> design/v5/final/looks/{s,c}/,
                                               every folder's data -> design/v5/looks/data.json
  python3 -I build/v5/looks.py import BASE [LOOK ...]
                                               one Nuvio import file per look (all, or the looks named: tc bo sg fp
                                               cl dt am mo rp ec pg al im pn sl), from the live collection (v5.3),
                                               its covers and loops pointed at BASE<look>/ (BASE ends in "/")
The covers themselves are drawn by design/v5/looks.html and rendered by build/v5/export_looks.cjs.
"""
import json
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
FINAL = os.path.join(ROOT, "design", "v5", "final")
ART = os.path.join(FINAL, "looks")
DATA = os.path.join(ROOT, "design", "v5", "looks", "data.json")
FOLDERS = json.load(open(os.path.join(ROOT, "dist", "v5", "folders.json")))
LIVE = os.path.join(ROOT, "dist", "v5", "everything-collections-v5.3.json")
OLD_BASE = "https://raw.githubusercontent.com/mali-king/nuvio-everything/v5/v5/"
LOOKS = {"tc": "title-card", "bo": "breakout", "sg": "stage", "fp": "focus-pull",
         "cl": "clearlogo", "dt": "duotone", "am": "ambient",
         "mo": "monograph", "rp": "reeded-prism", "ec": "eclipse", "pg": "pigment-studio",
         "al": "alabaster-gallery", "im": "imax-70mm", "pn": "prestige-noir", "sl": "parallax-slab"}
PAD = 28  # px of soft edge kept around each cut-out's 40%-alpha bounds


def magick(*args, out=False):
    r = subprocess.run(["magick", *args], check=True, capture_output=True, text=True)
    return r.stdout.strip() if out else None


def prep(key):
    """The still (the original frame for scenes and brands, the film backdrop for people) and the cut-out, cropped
    to its bounds plus PAD. Returns bb (layout bounds) and cb (crop box), both [x, y, w, h, W, H] in source px."""
    os.makedirs(f"{ART}/s", exist_ok=True)
    os.makedirs(f"{ART}/c", exist_ok=True)
    src = f"{FINAL}/p0/{key}.webp" if os.path.exists(f"{FINAL}/p0/{key}.webp") else f"{FINAL}/p/{key}.webp"
    s_dst = f"{ART}/s/{key}.webp"
    if not os.path.exists(s_dst):
        magick(src, "-resize", "1920x1080^", "-gravity", "center", "-extent", "1920x1080", "-quality", "90", s_dst)
    cut = f"{FINAL}/c/{key}.webp"
    W, H = map(int, magick(cut, "-format", "%w %h", "info:", out=True).split())
    g = magick(cut, "-alpha", "extract", "-threshold", "40%", "-format", "%@", "info:", out=True)
    wh, x, y = g.split("+")
    w, h = map(int, wh.split("x"))
    x, y = int(x), int(y)
    cx, cy = max(0, x - PAD), max(0, y - PAD)
    cw, ch = min(W, x + w + PAD) - cx, min(H, y + h + PAD) - cy
    c_dst = f"{ART}/c/{key}.webp"
    if not os.path.exists(c_dst):
        magick(cut, "-crop", f"{cw}x{ch}+{cx}+{cy}", "+repage", "-quality", "90", "-define", "webp:alpha-quality=94", c_dst)
    return key, [x, y, w, h, W, H], [cx, cy, cw, ch, W, H], touching(c_dst)


def touching(path):
    """The sides where the star runs into its source frame: a straight hard edge the looks fade out. Read on the crop,
    whose sides are padding (clear) unless the star reaches the frame there."""
    sides = ""
    for side, gravity, geo in (("L", "west", "1x%[h]"), ("R", "east", "1x%[h]"), ("T", "north", "%[w]x1"), ("B", "south", "%[w]x1")):
        w, h = map(int, magick(path, "-format", "%w %h", "info:", out=True).split())
        g = geo.replace("%[w]", str(w)).replace("%[h]", str(h))
        frac = float(magick(path, "-alpha", "extract", "-gravity", gravity, "-crop", f"{g}+0+0", "+repage",
                            "-threshold", "50%", "-format", "%[fx:mean]", "info:", out=True))
        if frac > 0.02:
            sides += side
    return sides


def art():
    covers = FOLDERS["covers"]
    keys = [k for k, v in covers.items() if v["t"] != "chart"]
    with ThreadPoolExecutor(6) as ex:
        boxes = {k: (bb, cb, edge) for k, bb, cb, edge in ex.map(prep, keys)}
    logos = {}
    for name in sorted({v["logo"] for v in covers.values() if v.get("logo")}):
        w, h = map(int, magick(f"{FINAL}/l/{name}.webp", "-format", "%w %h", "info:", out=True).split())
        logos[name] = round(w / h, 3)
    data = []
    for k, v in covers.items():
        f = {"k": k, "t": v["t"], "row": v["row"], "name": v["name"], "title": v["title"]}
        for opt in ("kick", "script", "nocase", "logo", "c1", "c2", "where"):
            if v.get(opt):
                f[opt] = v[opt]
        if v.get("white") or v.get("logo") == "uni--star-wars":
            f["white"] = True
        if v["t"] == "chart":
            # a chart shows its service's still; Kenya's chart is Netflix's
            f["photo"] = "streaming--" + ("netflix" if v["slug"] == "kenya" else v["slug"])
            f["ac"] = v["c1"]
        else:
            f["ac"] = v["ac"]
            f["bb"], f["cb"], edge = boxes[k]
            # in a full frame, a star that stops a few pixels short of the edge has the same straight edge (portraits
            # are trimmed to their outline, so every side is "near" there and only the alpha test counts)
            x, y, w, h, W, H = f["bb"]
            near = {"L": x <= 8, "R": x + w >= W - 8, "T": y <= 8, "B": y + h >= H - 8} if v["t"] != "person" else {}
            edge = "".join(s for s in "LRTB" if s in edge or near.get(s))
            if edge:
                f["edge"] = edge
        data.append(f)
    os.makedirs(os.path.dirname(DATA), exist_ok=True)
    json.dump({"rows": FOLDERS["rows"], "logo": logos, "data": data}, open(DATA, "w"), ensure_ascii=False, indent=0)
    print(f"{len(keys)} stills and cut-outs in {ART}, {len(data)} folders in {DATA}")


def import_files(base, looks=()):
    assert base.endswith("/"), "BASE must end in /"
    unknown = [k for k in looks if k not in LOOKS]
    assert not unknown, f"unknown look {unknown}: one of {' '.join(LOOKS)}"
    live = open(LIVE).read()
    assert live.count(OLD_BASE) == 405, "the live collection's cover URLs have changed"
    for name in (LOOKS[k] for k in (looks or LOOKS)):
        out = json.loads(live.replace(OLD_BASE, f"{base}{name}/"))
        dst = os.path.join(ROOT, "v5", "looks", name)
        os.makedirs(dst, exist_ok=True)
        with open(os.path.join(dst, "everything-collections.json"), "w") as fh:
            json.dump(out, fh, ensure_ascii=False, indent=2)
            fh.write("\n")
        with open(os.path.join(dst, "everything-collections.min.json"), "w") as fh:
            json.dump(out, fh, ensure_ascii=False, separators=(",", ":"))
        n = sum(len(c["folders"]) for c in out)
        print(f"{name}: {len(out)} rows, {n} folders -> {base}{name}/")


if __name__ == "__main__":
    {"art": art, "import": lambda: import_files(sys.argv[2], sys.argv[3:])}[sys.argv[1]]()
