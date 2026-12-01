"""One-off ID lookups for the v5 spec, cached in build/v5/cache/ids.json.

Usage: python3 -I build/v5/lookup.py
Reads the TMDB key from build/.tmdbkey and the MDBList key from the backed-up AIOMetadata export; prints
no keys. Re-running only fetches what the cache lacks.
"""
import json
import os
import urllib.parse
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
CACHE = os.path.join(HERE, "cache", "ids.json")
TMDB = open(os.path.join(HERE, "..", ".tmdbkey")).read().strip()
BACKUP = "/Users/elmarco/Documents/Old Backups/2026/Nuvio-addons-2026-11-30/everything-metadata-config-3.5.1-2026-10-16.json"
MDBL = json.load(open(BACKUP))["config"]["apiKeys"]["mdblist"]

STARS = ["Lupita Nyong'o", "Shah Rukh Khan", "Zendaya", "Prabhas", "Denzel Washington", "Rajinikanth", "Allu Arjun",
         "Deepika Padukone", "Vijay", "Mohanlal", "Tom Cruise", "Keanu Reeves", "Margot Robbie", "Pedro Pascal",
         "Viola Davis", "Leonardo DiCaprio", "Wanuri Kahiu"]
# The Indian franchise rows TMDB Discover+ carried, as TMDB collection names
FRANCHISES = ["1920", "3 Idiots", "Aashiqui", "Aranmanai", "Baaghi", "Bhool Bhulaiyaa", "Bhoot", "Bhoothnath", "Dabangg",
              "Devara", "Dhamaal", "Dhoom", "Don", "Dostana", "Drishyam", "Enthiran", "Fukrey", "Gadar",
              "Gangs of Wasseypur", "Golmaal", "Hera Pheri", "Housefull", "Jailer", "Judwaa", "Kahaani", "Kanchana",
              "Kantara", "Kick", "Krrish", "Lucifer", "Munna Bhai", "Murder", "Ponniyin Selvan", "Pushpa", "Raaz",
              "Race", "Raid", "Salaar", "Sarkar", "Stree", "Student of the Year", "Tanu Weds Manu", "Tiger", "Uriyadi",
              "War", "Welcome", "Yamla Pagla Deewana", "Baahubali", "K.G.F"]
KEYWORDS = ["tearjerker", "feel-good", "heartwarming", "suspense"]
LISTS = ["palme d'or", "criterion collection"]


def get(url):
    with urllib.request.urlopen(url, timeout=30) as r:
        return json.load(r)


def tmdb(path, **q):
    q["api_key"] = TMDB
    return get(f"https://api.themoviedb.org/3{path}?{urllib.parse.urlencode(q)}")


def main():
    ids = json.load(open(CACHE)) if os.path.exists(CACHE) else {}
    people = ids.setdefault("people", {})
    for name in STARS:
        if name in people:
            continue
        res = tmdb("/search/person", query=name)["results"]
        res.sort(key=lambda p: p.get("popularity", 0), reverse=True)
        people[name] = {"id": res[0]["id"], "dept": res[0].get("known_for_department"), "name": res[0]["name"]} if res else None
    cols = ids.setdefault("collections", {})
    for name in FRANCHISES:
        if name in cols:
            continue
        res = tmdb("/search/collection", query=name + " Collection")["results"] or tmdb("/search/collection", query=name)["results"]
        cols[name] = [{"id": c["id"], "name": c["name"]} for c in res[:4]]
    kws = ids.setdefault("keywords", {})
    for k in KEYWORDS:
        if k not in kws:
            kws[k] = [{"id": r["id"], "name": r["name"]} for r in tmdb("/search/keyword", query=k)["results"][:6]]
    lists = ids.setdefault("mdblist", {})
    for q in LISTS:
        if q not in lists:
            try:
                res = get(f"https://api.mdblist.com/lists/search?{urllib.parse.urlencode({'query': q, 'apikey': MDBL})}")
            except Exception as e:  # report the failure, never the URL (it carries the key)
                res = {"error": type(e).__name__}
            lists[q] = [{k: r.get(k) for k in ("id", "name", "slug", "user_name", "items", "likes", "mediatype")}
                        for r in (res if isinstance(res, list) else [])][:10]
    json.dump(ids, open(CACHE, "w"), indent=1, ensure_ascii=False)
    for name, p in people.items():
        print("person", name, p)
    for name, c in cols.items():
        print("collection", name, c[:2])
    print(json.dumps(kws, ensure_ascii=False))
    print(json.dumps(lists, ensure_ascii=False, indent=0))


if __name__ == "__main__":
    main()
