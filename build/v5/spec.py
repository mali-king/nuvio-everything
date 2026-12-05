"""Everything v5: one spec for the Everything Metadata catalogue addon, the Nuvio collection and its covers.

Usage: python3 -I build/v5/spec.py COVER_BASE [--counts] [--tag=TAG]
  COVER_BASE  public URL prefix the covers are served from, ending in "/"
  --counts    check every Discover rail against TMDB first (cached in cache/counts.json)
  --tag=TAG   name the files for a release ("v5.3": everything-metadata-v5.3.json, everything-collections-v5.3.json)

Writes, under dist/v5/:
  everything-metadata-v5.json   the AIOMetadata import file (API keys excluded; import keeps yours)
  everything-collections.json   the Nuvio import file, and a .min copy to paste
  folders.json                  every folder's cover spec, for the cover renderer
  report.txt                    every rail, where it comes from and how many titles it had today
Rails whose source returns fewer than MIN_TITLES titles are dropped, and listed in the report.
"""
import copy
import datetime as dt
import hashlib
import json
import os
import re
import sys
import uuid

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
DIST = os.path.join(ROOT, "dist", "v5")
REUSE = json.load(open(os.path.join(HERE, "cache", "reuse.json")))
IDS = json.load(open(os.path.join(HERE, "cache", "ids.json")))
BACKUP = "/Users/elmarco/Documents/Old Backups/2026/Nuvio-addons-2026-11-30/everything-metadata-config-3.5.1-2026-10-16.json"
NS = uuid.UUID("6f1c3a8e-2b7d-4e55-9a51-0c7e1d2f4b90")
ADDON_ID, ADDON_NAME = "aio-metadata", "Everything Metadata"
TTL = 86400
MIN_TITLES = 8
NO_TV = "16|10763|10764|10766|10767"       # animation, news, reality, soap, talk
NO_TV_KEEP_ANIM = "10763|10764|10766|10767"
TODAY = dt.date(2026, 12, 1)

# ---------------------------------------------------------------- AIOMetadata catalogs
CATS = []          # config entries, in manifest order
BY_KEY = {}        # (id, type) -> entry
_seq = iter(range(1000))


def _add(cat):
    k = (cat["id"], cat["type"])
    if k in BY_KEY:
        return BY_KEY[k]
    BY_KEY[k] = cat
    CATS.append(cat)
    return cat


def reuse(cid, typ, name=None, shape=None):
    """A catalog from the 16 Oct export, kept as it was (enabled, off Home, no rating badges)."""
    c = copy.deepcopy(REUSE["catalogs"][f"{cid}|{typ}"])
    c.update(enabled=True, showInHome=False, enableRatingPosters=False)
    if name:
        c["name"] = name
    if shape:
        c.setdefault("metadata", {})["posterShape"] = shape
    return _add(c)


def mdb(list_id, typ, name=None):
    return reuse(f"mdblist.{list_id}", typ, name)


def new_mdb(list_id, typ, name, author, slug, count):
    return _add({"id": f"mdblist.{list_id}", "name": name, "sort": "default", "type": typ, "order": "asc",
                 "source": "mdblist", "enabled": True, "cacheTTL": TTL, "showInHome": False, "displayType": typ,
                 "genreSelection": "standard", "enableRatingPosters": False,
                 "metadata": {"url": f"https://mdblist.com/lists/{author}/{slug}", "author": author,
                              "itemCount": count, "mediatype": "movie" if typ == "movie" else "show"}})


def flix(svc, country, typ, name):
    return reuse(f"flixpatrol.{svc}.{country}.{typ}", typ, name, shape="landscape")


def win(days, field, direction="last"):
    """A rolling date window AIOMetadata resolves against today."""
    return {f"{field}.gte": f"__tmdb_date__:{direction}_{days}_days:from",
            f"{field}.lte": f"__tmdb_date__:{direction}_{days}_days:to"}


SHOW_UNRELEASED = {"hideUnreleasedDigital": False, "hideUnreleasedShows": False}


def disc(typ, slug, name, params, shape=None, unreleased=False):
    """A TMDB Discover catalog in the configure page's own v2 shape.
    unreleased: keep titles the config-wide "hide unreleased" filters would drop."""
    media = "movie" if typ == "movie" else "tv"
    params = {"sort_by": "popularity.desc", "include_adult": False, **params}
    cid = f"tmdb.discover.{typ}.{slug}.v5x{next(_seq):03d}"
    md = {"description": f"TMDB Discover ({media})",
          "discover": {"version": 2, "source": "tmdb", "mediaType": media, "params": params,
                       "formState": {"catalogName": name, "discoverSource": "tmdb", "catalogType": typ,
                                     "tmdbMediaType": media, "sortBy": params["sort_by"], "includeAdult": False}}}
    if shape:
        md["posterShape"] = shape
    if unreleased:
        md.update(SHOW_UNRELEASED)
    return _add({"id": cid, "type": typ, "name": name, "enabled": True, "showInHome": False, "source": "tmdb",
                 "cacheTTL": TTL, "enableRatingPosters": False, "metadata": md})


def merge(slug, name, sources, shape=None, home=False, hide_sources=True, unreleased=False):
    """Movies and series in one rail, alternating and de-duplicated by AIOMetadata.
    hide_sources: the sources exist only for this merge, so they leave the manifest."""
    sources = [s for s in sources if s]
    if len(sources) == 1 and not home:
        return sources[0]
    mid = "merged." + hashlib.sha1(f"everything-v5/{slug}".encode()).hexdigest()[:12]
    types = {s["type"] for s in sources}
    for s in sources:
        if hide_sources:
            s.update(enabled=False, mergedInto=mid)
        if shape:
            s.setdefault("metadata", {})["posterShape"] = shape
    md = {"mergedSources": [{"catalogId": s["id"], "catalogType": s["type"], "originalEnabled": True,
                             "originalShowInHome": False} for s in sources],
          "mergeMode": "interleaved"}
    if shape:
        md["posterShape"] = shape
    if unreleased:  # AIOMetadata filters a merged row by the merged row's own setting
        md.update(SHOW_UNRELEASED)
    return _add({"id": mid, "name": name, "type": types.pop() if len(types) == 1 else "all", "enabled": True,
                 "source": "merged", "showInHome": home, "enableRatingPosters": False, "metadata": md})


# ---------------------------------------------------------------- Nuvio rails
def rail(title, cat, series_name=None):
    """A folder rail read from Everything Metadata. A movie-and-series pair becomes two rails (see split);
    series_name: what the series half is called, when not "Series"."""
    return {"addon": cat, "title": title, "series_name": series_name} if cat else None


TYPE_NAME = {"movie": "Movies", "series": "Series"}
TYPE_LABEL = {"movie": "Movie", "series": "Series", "anime": "Anime", "all": "All"}  # what Nuvio appends

# A rail title that could hold either kind -> what its movie and its series rail are called. Every rail's name says
# which it holds, in the name itself: Nuvio adds " - Movie" / " - Series" to an addon rail only when the profile's
# Show Catalog Type is on, and never to its own TMDB rails, so a bare "Top 10" pair reads as two identical rails.
TYPED = {
    "Top 10": ("Top 10 Movies", "Top 10 Series"),
    "Trending": ("Trending Movies", "Trending Series"),
    "Popular": ("Popular Movies", "Popular Series"),
    "New": ("New Movies", "New Series"),
    "New This Month": ("New Movies This Month", "New Series This Month"),
    "Top Rated": ("Top Rated Movies", "Top Rated Series"),
    "Classics": ("Classic Movies", "Classic Series"),
    "Hidden Gems": ("Hidden Gem Movies", "Hidden Gem Series"),
    "Most Watched": ("Most Watched Movies", "Most Watched Series"),
    "New on Streaming": ("New Movies on Streaming", "New Series on Streaming"),
}


def typed(title, kind, series_name=None):
    """A rail's name, saying whether it holds movies or series. kind: movie | series | tv (anything else: as is).
    series_name: what a series rail calls its titles ("J-Dramas" -> "Popular J-Dramas")."""
    if kind not in ("movie", "series", "tv") or title not in TYPED:
        return title
    if kind == "movie":
        return TYPED[title][0]
    return f"{title} {series_name}" if series_name else TYPED[title][1]


def split(rails):
    """Movies and series each get their own rail: the pair's two source catalogs, movies first, in place of the merge.
    The three Home rows stay merged."""
    out = []
    for r in rails:
        if not r or "addon" not in r or not r["addon"]["id"].startswith("merged."):
            out.append(r)
            continue
        for s in r["addon"]["metadata"]["mergedSources"]:
            cat = BY_KEY[(s["catalogId"], s["catalogType"])]
            cat["enabled"] = True
            cat.pop("mergedInto", None)
            out.append({"addon": cat, "title": typed(r["title"], cat["type"], r.get("series_name"))})
    return out


def tm(title, ttype, media, tid=None, sort=None, **filters):
    """A rail Nuvio reads from TMDB itself."""
    s = {"provider": "tmdb", "tmdbSourceType": ttype, "title": title, "mediaType": media}
    if tid is not None:
        s["tmdbId"] = tid
    if sort:
        s["sortBy"] = sort
    s["filters"] = filters
    return s


def nc(folder, titles=None):
    """Sources borrowed from nuvio-collections (built and checked there), optionally renamed."""
    out = copy.deepcopy(REUSE["nc"][folder])
    for s, t in zip(out, titles or []):
        if t:
            s["title"] = t
    return out


# ---------------------------------------------------------------- rail recipes
def both(slug, name, movie_params, tv_params, shape=None):
    m = disc("movie", slug, f"{name} · Movies", movie_params) if movie_params is not None else None
    t = disc("series", slug, f"{name} · Series", tv_params) if tv_params is not None else None
    return merge(slug, name, [m, t], shape=shape)


def genre_rails(slug, name, mg, tg, mdbl=None, anim=False, top_votes=(2000, 500)):
    """Trending · Popular · New · Top Rated · Hidden Gems · Classics for one genre.
    mg / tg: TMDB movie / TV genre ids (tg None: no TV genre). mdbl: MDBList (movie, series) ids per recipe.
    Top Rated is TMDB's, so Nuvio can read it; MDBList's series list is kept where TMDB has no TV genre.
    Hidden Gems are films only: its upper vote limit needs the addon, and the addon's catalogs are capped."""
    mdbl = mdbl or {}
    nm = {} if anim else {"without_genres": "16"}
    ntv = {"without_genres": NO_TV_KEEP_ANIM if anim else NO_TV}
    M = (lambda **p: {"with_genres": mg, **nm, **p})
    T = (lambda **p: {"with_genres": tg, **ntv, **p}) if tg else (lambda **p: None)

    def from_mdb(key, title):
        ids = mdbl.get(key)
        if not ids:
            return None
        m, s = ids
        return merge(f"{slug}-{key}", f"{name} · {title}", [mdb(m, "movie") if m else None, mdb(s, "series") if s else None])

    trending = both(f"{slug}-trending", f"{name} · Trending",
                    M(**win(365, "primary_release_date"), **{"vote_count.gte": 40}),
                    T(**win(365, "first_air_date"), **{"vote_count.gte": 15}), shape="landscape")
    popular = from_mdb("pop", "Popular") or both(f"{slug}-popular", f"{name} · Popular",
                                                 M(**{"vote_count.gte": 300}), T(**{"vote_count.gte": 100}))
    new = from_mdb("new", "New") or both(f"{slug}-new", f"{name} · New",
                                         M(**win(90, "primary_release_date"), **{"vote_count.gte": 20}),
                                         T(**win(90, "first_air_date"), **{"vote_count.gte": 5}))
    top = both(f"{slug}-top", f"{name} · Top Rated",
               M(sort_by="vote_average.desc", **{"vote_count.gte": top_votes[0]}),
               T(sort_by="vote_average.desc", **{"vote_count.gte": top_votes[1]}))
    if tg is None and mdbl.get("top"):
        top = merge(f"{slug}-top", f"{name} · Top Rated", [top, mdb(mdbl["top"][1], "series")])
    gems = disc("movie", f"{slug}-gems", f"{name} · Hidden Gems",
                M(sort_by="vote_average.desc", **{"vote_average.gte": 7.2, "vote_count.gte": 80, "vote_count.lte": 1500}))
    classics = both(f"{slug}-classics", f"{name} · Classics",
                    M(sort_by="vote_average.desc", **{"primary_release_date.lte": "1989-12-31", "vote_count.gte": 800}),
                    T(sort_by="vote_average.desc", **{"first_air_date.lte": "1989-12-31", "vote_count.gte": 150}))
    return [rail("Trending", trending), rail("Popular", popular), rail("New", new), rail("Top Rated", top),
            rail("Hidden Gems", gems), rail("Classics", classics)]


def language_rails(slug, name, lang, series_name=None, movie_lang=None, extra=None, top_votes=300, tv_extra=None):
    f = dict(extra or {})
    ml = movie_lang or lang
    tvf = {"without_genres": NO_TV, **(tv_extra or {})}
    M = lambda **p: {"with_original_language": ml, **f, **p}
    T = lambda **p: {"with_original_language": lang, **tvf, **p}
    return [
        rail("Trending", both(f"{slug}-trending", f"{name} · Trending", M(**win(365, "primary_release_date"), **{"vote_count.gte": 15}),
                              T(**win(365, "first_air_date"), **{"vote_count.gte": 5}), shape="landscape"), series_name),
        rail("Popular", both(f"{slug}-popular", f"{name} · Popular", M(**{"vote_count.gte": 50}), T(**{"vote_count.gte": 10})),
             series_name),
        rail("New", both(f"{slug}-new", f"{name} · New", M(**win(120, "primary_release_date"), **{"vote_count.gte": 5}),
                         T(**win(120, "first_air_date"), **{"vote_count.gte": 2})), series_name),
        rail("Top Rated", disc("movie", f"{slug}-top", f"{name} · Top Rated",
                               M(sort_by="vote_average.desc", **{"vote_count.gte": top_votes}))),
    ]


def indian_rails(slug, name, lang, top_votes, small=False):
    L = lambda **p: {"with_original_language": lang, **p}
    v = 1 if small else 3
    return [
        rail("In Cinemas Now", disc("movie", f"{slug}-cinemas", f"{name} · In Cinemas Now",
                                    L(**win(45, "primary_release_date"), **{"vote_count.gte": 0}), unreleased=True)),
        rail("New on Streaming", disc("movie", f"{slug}-streaming", f"{name} · New on Streaming",
                                      L(**win(180, "primary_release_date"), watch_region="IN",
                                        with_watch_monetization_types="flatrate|free|ads", **{"vote_count.gte": v}))),
        rail("Popular", both(f"{slug}-popular", f"{name} · Popular", L(**{"vote_count.gte": 10 if small else 30}),
                             L(without_genres=NO_TV, **{"vote_count.gte": v}))),
        rail("Blockbusters", disc("movie", f"{slug}-blockbusters", f"{name} · Blockbusters", L(sort_by="vote_count.desc"))),
        rail("Top Rated", disc("movie", f"{slug}-top", f"{name} · Top Rated",
                               L(sort_by="vote_average.desc", **{"vote_count.gte": top_votes}))),
        rail("Classics", disc("movie", f"{slug}-classics", f"{name} · Classics",
                              L(sort_by="vote_count.desc", **{"primary_release_date.lte": "1989-12-31"}))),
    ]


def mood_rails(slug, name, movie_params, tv_params, top_votes, series_votes=20, pop_votes=100):
    """Popular (movies, then series) · Top Rated, on the same keywords or genres."""
    return [
        rail("Popular", both(f"{slug}-popular", f"{name} · Popular", {**movie_params, "vote_count.gte": pop_votes},
                             {**tv_params, "without_genres": tv_params.get("without_genres", NO_TV), "vote_count.gte": series_votes}
                             if tv_params is not None else None)),
        rail("Top Rated", disc("movie", f"{slug}-top", f"{name} · Top Rated",
                               {**movie_params, "sort_by": "vote_average.desc", "vote_count.gte": top_votes})),
    ]


def kw(ids):
    return {"with_keywords": ids}


# ---------------------------------------------------------------- services
US = "US"


def provider(pid, region):
    return {"watch_region": region, "with_watch_providers": str(pid), "with_watch_monetization_types": "flatrate|free|ads"}


def service_rails(slug, name, pid, region, top10=None, mdb_pop=None, mdb_new=None, originals=None):
    p = provider(pid, region)
    rails = []
    rails += top10 or []
    new = (merge(f"{slug}-new", f"{name} · New This Month", [mdb(mdb_new[0], "movie"), mdb(mdb_new[1], "series")])
           if mdb_new else both(f"{slug}-new", f"{name} · New",
                                {**p, **win(730, "primary_release_date"), "sort_by": "primary_release_date.desc", "vote_count.gte": 2},
                                {**p, **win(730, "first_air_date"), "sort_by": "first_air_date.desc", "without_genres": NO_TV_KEEP_ANIM}))
    pop = (merge(f"{slug}-popular", f"{name} · Popular", [mdb(mdb_pop[0], "movie"), mdb(mdb_pop[1], "series")])
           if mdb_pop else both(f"{slug}-popular", f"{name} · Popular", {**p, "vote_count.gte": 20},
                                {**p, "without_genres": NO_TV_KEEP_ANIM, "vote_count.gte": 5}))
    rails += [rail("New This Month" if mdb_new else "New", new), rail("Popular", pop)]
    rails += originals or []
    floor = (500, 150) if region == US and pid != 11 else (25, 10)
    rails.append(rail("Top Rated", both(f"{slug}-top", f"{name} · Top Rated",
                                        {**p, "sort_by": "vote_average.desc", "vote_count.gte": floor[0]},
                                        {**p, "sort_by": "vote_average.desc", "without_genres": NO_TV_KEEP_ANIM,
                                         "vote_count.gte": floor[1]})))
    return rails


def originals(folder):
    """The service's own originals, as Nuvio's TMDB network rail from nuvio-collections."""
    return [s for s in nc(folder) if s.get("tmdbSourceType") == "NETWORK"][:1]


# ---------------------------------------------------------------- covers
# t: chart | brand | scene | person.  still: TMDB ref the plate and cut-out come from ("movie:1", "tv:2").
# person: TMDB person id (portrait), plate: a film of theirs.  Everything else is drawn by board's Headliner engine.
def C(slug, name, logo, c1, c2, where, flix_rails, ke=False, white=False):
    return dict(slug=slug, title=name, cover=dict(t="chart", logo=logo, c1=c1, c2=c2, where=where, ke=ke, white=white,
                                                  name=name), rails=flix_rails)


def B(slug, name, still, ac, logo, rails, **o):
    return dict(slug=slug, title=name, cover=dict(t="brand" if logo else "scene", logo=logo, name=name, ac=ac, still=still, **o),
                rails=rails)


def S(slug, name, still, ac, rails, **o):
    return dict(slug=slug, title=o.pop("title", name if isinstance(name, str) else " ".join(name)),
                cover=dict(t="scene", name=name, ac=ac, still=still, **o), rails=rails)


def P(slug, title, surname, ac, person, plate, rails, kick=None, bw=False):
    return dict(slug=slug, title=title, cover=dict(t="person", name=surname, kick=kick, ac=ac, person=person, still=plate,
                                                   bw=bw), rails=rails)


def person_rails(pid, kind, series=False, floor=200):
    """Essentials · Newest · Top Rated. floor: votes a film needs for Top Rated (Indian films get fewer on TMDB)."""
    t = "DIRECTOR" if kind == "dir" else "PERSON"
    out = [tm("Essentials", t, "movie", pid, "vote_count.desc"),
           tm("Newest", t, "movie", pid, "primary_release_date.desc"),
           tm("Top Rated", t, "movie", pid, "vote_average.desc", voteCountGte=floor)]
    if series:
        out.append(tm("Series", t, "tv", pid, "vote_count.desc", withoutGenres=NO_TV))
    return out


def person(name):
    return IDS["people"][name]["id"]


def director(name):
    """A director's TMDB id, as nuvio-collections resolved it (Wanuri Kahiu from the lookup)."""
    nc_names = {"Bong Joon-ho": "Bong Joon Ho"}
    src = REUSE["nc"].get(f"Directors|{nc_names.get(name, name)}")
    return src[0]["tmdbId"] if src else person(name)


# ---------------------------------------------------------------- the collection
HOME = [
    merge("home-kenya-top10", "Top 10 in Kenya Today",
          [flix("netflix", "ke", "movie", "Netflix Top 10 · Kenya · Movies"),
           flix("netflix", "ke", "series", "Netflix Top 10 · Kenya · Series")],
          shape="landscape", home=True, hide_sources=False),
    merge("home-new-hot", "New & Hot",
          [disc("movie", "new-hot", "New & Hot · Movies", {**win(60, "primary_release_date"), "vote_count.gte": 40}),
           disc("series", "new-hot", "New & Hot · Series", {**win(60, "first_air_date"), "without_genres": NO_TV, "vote_count.gte": 15})],
          shape="landscape", home=True),
    merge("home-coming-soon", "Coming Soon",
          [disc("movie", "coming-soon", "Coming Soon · Movies", {**win(60, "primary_release_date", "next"), "with_release_type": "2|3|4"}, unreleased=True),
           disc("series", "coming-soon", "Coming Soon · Series", {**win(60, "first_air_date", "next"), "without_genres": NO_TV}, unreleased=True)],
          shape="landscape", home=True, unreleased=True),
]

T10 = {  # FlixPatrol charts, as (movie, series) or one 'all'
    "netflix-ke": [flix("netflix", "ke", "movie", "Netflix Top 10 · Kenya · Movies"), flix("netflix", "ke", "series", "Netflix Top 10 · Kenya · Series")],
    "netflix": [flix("netflix", "us", "movie", "Netflix Top 10 · Movies"), flix("netflix", "us", "series", "Netflix Top 10 · Series")],
    "prime-video": [flix("amazon-prime", "us", "movie", "Prime Video Top 10 · Movies"), flix("amazon-prime", "us", "series", "Prime Video Top 10 · Series")],
    "disney-plus": [flix("disney", "us", "movie", "Disney+ Top 10 · Movies"), flix("disney", "us", "series", "Disney+ Top 10 · Series")],
    "hbo-max": [flix("hbo-max", "us", "movie", "HBO Max Top 10 · Movies"), flix("hbo-max", "us", "series", "HBO Max Top 10 · Series")],
    "apple-tv": [flix("apple-tv", "us", "movie", "Apple TV Top 10 · Movies"), flix("apple-tv", "us", "series", "Apple TV Top 10 · Series")],
    "paramount-plus": [flix("paramount", "us", "movie", "Paramount+ Top 10 · Movies"), flix("paramount", "us", "series", "Paramount+ Top 10 · Series")],
    "hulu": [flix("hulu", "us", "movie", "Hulu Top 10 · Movies"), flix("hulu", "us", "series", "Hulu Top 10 · Series")],
    "peacock": [flix("peacock", "us", "movie", "Peacock Top 10 · Movies"), flix("peacock", "us", "series", "Peacock Top 10 · Series")],
    "crunchyroll": [reuse("flixpatrol.crunchyroll.us.all", "all", "Crunchyroll Top 10", shape="landscape")],
    "jiohotstar": [reuse("flixpatrol.hotstar.in.all", "all", "JioHotstar Top 10 · India", shape="landscape")],
    "zee5": [reuse("flixpatrol.zee5.in.all", "all", "ZEE5 Top 10 · India", shape="landscape")],
}


def t10_rails(key):
    c = T10[key]
    return [rail("Top 10 Movies", c[0]), rail("Top 10 Series", c[1])] if len(c) == 2 else [rail("Top 10", c[0])]


def t10_one(key):
    """The service folder's Top 10 rails: the same chart catalogs the Top 10 folder reads."""
    return t10_rails(key)


ROWS = [
    ("Top 10 Today", "top-10-today", "ROWS", [
        C("kenya", "Kenya", "netflix", "#d4101b", "#0b6b2a", "Kenya", t10_rails("netflix-ke"), ke=True),
        C("netflix", "Netflix", "netflix", "#e50914", "#3a0006", "US", t10_rails("netflix")),
        C("prime-video", "Prime Video", "prime-video", "#1a98ff", "#03204a", "US", t10_rails("prime-video"), white=True),
        C("disney-plus", "Disney+", "disney-plus", "#3a5cff", "#0a1a5c", "US", t10_rails("disney-plus")),
        C("hbo-max", "HBO Max", "hbo-max", "#9b3bff", "#2a0660", "US", t10_rails("hbo-max")),
        C("apple-tv", "Apple TV", "apple-tv", "#9a9aaa", "#1c1c22", "US", t10_rails("apple-tv")),
        C("paramount-plus", "Paramount+", "paramount-plus", "#0a64ff", "#001a4d", "US", t10_rails("paramount-plus"), white=True),
        C("crunchyroll", "Crunchyroll", "crunchyroll", "#f47521", "#4a1a00", "US", t10_rails("crunchyroll")),
        C("jiohotstar", "JioHotstar", "jiohotstar", "#7b3cff", "#0b1f6b", "India", t10_rails("jiohotstar"), white=True),
        C("zee5", "ZEE5", "zee5", "#a438e8", "#2a0a40", "India", t10_rails("zee5"), white=True),
    ]),
    ("Streaming", "streaming", "ROWS", [
        B("netflix", "Netflix", "tv:66732", "#e50914", "netflix", service_rails("netflix", "Netflix", "8|1796", US, t10_one("netflix"), (88328, 88329), (86752, 86751), originals("Streaming Services|Netflix"))),
        B("prime-video", "Prime Video", "tv:76479", "#1a98ff", "prime-video", service_rails("prime-video", "Prime Video", "9|2100", US, t10_one("prime-video"), (88332, 88333), (86755, 86753), originals("Streaming Services|Prime Video"))),
        B("disney-plus", "Disney+", "tv:83867", "#3a5cff", "disney-plus", service_rails("disney-plus", "Disney+", 337, US, t10_one("disney-plus"), (88322, 88323), (86759, 86758), originals("Streaming Services|Disney+"))),
        B("hbo-max", "HBO Max", "tv:100088", "#9b3bff", "hbo-max", service_rails("hbo-max", "HBO Max", 1899, US, t10_one("hbo-max"), (88324, 88325), (89647, 89649), originals("Streaming Services|HBO Max"))),
        B("apple-tv", "Apple TV", "tv:95396", "#a8a8b8", "apple-tv", service_rails("apple-tv", "Apple TV", 350, US, t10_one("apple-tv"), (88317, 88319), (86757, 86756), originals("Streaming Services|Apple TV"))),
        B("paramount-plus", "Paramount+", "tv:157741", "#0a64ff", "paramount-plus", service_rails("paramount-plus", "Paramount+", "2303|2616", US, t10_one("paramount-plus"), (88330, 88331), (86762, 86761), originals("Streaming Services|Paramount+")), white=True),
        B("hulu", "Hulu", "tv:136315", "#1ce783", "hulu", service_rails("hulu", "Hulu", 15, US, t10_one("hulu"), (88326, 88327), (216816, 216834), originals("Streaming Services|Hulu"))),
        B("peacock", "Peacock", "tv:222766", "#f5a300", "peacock", service_rails("peacock", "Peacock", "386|387", US, t10_one("peacock"), (84239, 84240), None, originals("Streaming Services|Peacock"))),
        B("crunchyroll", "Crunchyroll", "tv:127532", "#f47521", "crunchyroll", service_rails("crunchyroll", "Crunchyroll", 283, US, t10_one("crunchyroll"), (98862, 99202), None, originals("Streaming Services|Crunchyroll"))),
        B("mubi", "MUBI", "movie|Aftersun|2022", "#3d6bff", "mubi", service_rails("mubi", "MUBI", 11, US)),
        B("jiohotstar", "JioHotstar", "tv:104913", "#7b3cff", "jiohotstar", service_rails("jiohotstar", "JioHotstar", 2336, "IN", t10_one("jiohotstar"), originals=originals("Indian Streaming|JioHotstar"))),
        B("sonyliv", "SonyLIV", "tv:111188", "#e8b400", "sonyliv", service_rails("sonyliv", "SonyLIV", 237, "IN", originals=originals("Indian Streaming|SonyLIV"))),
        B("zee5", "ZEE5", "movie:1123960", "#a438e8", "zee5", service_rails("zee5", "ZEE5", 232, "IN", t10_one("zee5"), originals=originals("Indian Streaming|ZEE5")), white=True),
        B("aha", "aha", "movie:784572", "#ff6b00", "aha", service_rails("aha", "aha", 532, "IN", originals=originals("Indian Streaming|aha"))),
        B("sun-nxt", "Sun NXT", "movie|Thiruchitrambalam|2022", "#ff6a00", None, service_rails("sun-nxt", "Sun NXT", 309, "IN")),
        B("hoichoi", "Hoichoi", "tv:207305", "#e3262f", "hoichoi", service_rails("hoichoi", "Hoichoi", 315, "IN", originals=originals("Indian Streaming|Hoichoi"))),
    ]),
    ("Universes", "universes", "ROWS", [
        S("mcu", "Marvel", "movie:299534", "#e62429", nc("Franchises & Universes|Marvel Cinematic Universe"), kick="Cinematic Universe", title="Marvel Cinematic Universe"),
        B("star-wars", "Star Wars", "tv:82856", "#ffb020", "uni--star-wars", nc("Franchises & Universes|Star Wars"), white=True),
        B("middle-earth", "Middle-earth", "movie:120", "#d9a441", "uni--middle-earth", nc("Franchises & Universes|Middle-earth")),
        S("wizarding-world", ["Wizarding", "World"], "movie:12445", "#7aa6ff", nc("Franchises & Universes|Wizarding World"), fs=.17),
        S("dc", "DC", "movie|Superman|2025", "#2f7bff", nc("Franchises & Universes|DC Universe"), kick="Universe", title="DC"),
        S("james-bond", "007", "movie|Skyfall|2012", "#d8c27a", nc("Franchises & Universes|James Bond"), kick="James Bond", title="James Bond"),
        S("mission-impossible", "Mission", "movie|Mission: Impossible - Dead Reckoning Part One|2023", "#ff4a3d", nc("Franchises & Universes|Mission: Impossible"), kick="Impossible", title="Mission: Impossible"),
        S("fast-furious", "Fast & Furious", "movie|Furious 7|2015", "#ff8a1a", nc("Franchises & Universes|Fast & Furious")),
        S("john-wick", "John Wick", "movie|John Wick: Chapter 4|2023", "#c9a46a", nc("Franchises & Universes|John Wick")),
        S("jurassic", "Jurassic", "movie|Jurassic Park|1993", "#ffb02e", nc("Franchises & Universes|Jurassic Park"), kick="Park · World"),
        S("monsterverse", "Monsterverse", "movie|Godzilla x Kong: The New Empire|2024", "#3fd0ff", nc("Franchises & Universes|MonsterVerse")),
        S("dune", "Dune", "movie|Dune|2021", "#e0a15a", nc("Franchises & Universes|Dune")),
        S("pixar", "Pixar", "movie|Inside Out 2|2024", "#ffd23f", [tm("Films", "COMPANY", "movie", 3, "primary_release_date.asc"),
                                                     tm("Most Loved", "COMPANY", "movie", 3, "vote_count.desc")]),
        S("studio-ghibli", "Ghibli", "movie|Spirited Away|2001", "#8fd18f", [tm("Films", "COMPANY", "movie", 10342, "primary_release_date.asc"),
                                                            tm("Most Loved", "COMPANY", "movie", 10342, "vote_count.desc")],
          kick="Studio", title="Studio Ghibli"),
        S("spy-universe", "Spy Universe", "movie:864692", "#ff9d2e", nc("Indian Universes|YRF Spy Universe"), kick="YRF"),
        S("lcu", "LCU", "movie|Kaithi|2019", "#ff5a1f", nc("Indian Universes|Lokesh Cinematic Universe"), kick="Lokesh Cinematic Universe", title="Lokesh Cinematic Universe"),
        S("cop-universe", "Cop Universe", "movie|Singham Again|2024", "#3d8bff", nc("Indian Universes|Cop Universe"), kick="Rohit Shetty"),
        S("horror-comedy", ["Horror", "Comedy"], "movie|Stree 2|2024", "#7dff6b", nc("Indian Universes|Horror Comedy Universe"), kick="Maddock", fs=.17, title="Horror-Comedy Universe"),
        S("baahubali", "Baahubali", "movie|Baahubali: The Beginning|2015", "#ffb347", nc("Indian Universes|Baahubali")),
        S("kgf", "K.G.F", "movie:587412", "#ffb347", nc("Indian Universes|K.G.F")),
        S("indian-franchises", ["Indian", "Sagas"], "movie|Dhoom 3|2013", "#ff7a3d", [], fs=.17, title="Indian Franchises"),
    ]),
    ("Genres", "genres", "ROWS", [
        S("action", "Action", "movie:76341", "#ff7a1a", genre_rails("action", "Action", "28", "10759", {"pop": (91211, 91213), "top": (2407, 45762), "new": (128037, 128029)})),
        S("comedy", "Comedy", "movie:120467", "#ffd166", genre_rails("comedy", "Comedy", "35", "35", {"pop": (91223, 91224), "top": (2195, 45764), "new": (128040, 128041)})),
        S("drama", "Drama", "movie:244786", "#c9a2ff", genre_rails("drama", "Drama", "18", "18", {"pop": (91296, 91297), "top": (2408, 45766), "new": (128043, 128044)})),
        S("thriller", "Thriller", "movie:146233", "#ffd23f", genre_rails("thriller", "Thriller", "53", None, {"pop": (91893, 91894), "new": (128049, 128050)})),
        S("crime", "Crime", "movie|The Departed|2006", "#ff4d4d", genre_rails("crime", "Crime", "80", "80")),
        S("horror", "Horror", "movie:1233413", "#ff2a1a", genre_rails("horror", "Horror", "27", None, {"pop": (91215, 91217), "top": (2410, 10665), "new": (128045, 128046)})),
        S("sci-fi", "Sci-Fi", "movie|Blade Runner 2049|2017", "#39c6ff", genre_rails("sci-fi", "Sci-Fi", "878", "10765", {"pop": (91220, 91221), "top": (2412, 79476), "new": (128047, 128048)})),
        S("fantasy", "Fantasy", "movie|Pan's Labyrinth|2006", "#b98cff", genre_rails("fantasy", "Fantasy", "14", "10765")),
        S("romance", "Romance", "movie:313369", "#ff6b8b", genre_rails("romance", "Romance", "10749", None, {"pop": (128262, 128265), "new": (128261, 128264)})),
        S("mystery", "Mystery", "movie|Knives Out|2019", "#9fb4ff", genre_rails("mystery", "Mystery", "9648", "9648", {"top": (2416, 45183)})),
        S("animation", "Animation", "movie|Spider-Man: Across the Spider-Verse|2023", "#ff9ad5", genre_rails("animation", "Animation", "16", "16", {"pop": (116037, 116038), "top": (69018, 56500), "new": (128035, 128034)}, anim=True)),
        S("documentary", "Documentary", "tv:83880", "#9be6c4", genre_rails("documentary", "Documentary", "99", "99", {"pop": (128051, 128052), "top": (2406, 78412), "new": (128027, 128028)}, top_votes=(500, 100))),
    ]),
    ("Indian Cinema", "indian-cinema", "ROWS", [
        S("bollywood", "Bollywood", "movie:664332", "#ff7aa8", indian_rails("bollywood", "Bollywood", "hi", 300), kick="हिन्दी", script=1),
        S("tollywood", "Tollywood", "movie:579974", "#ff9a3c", indian_rails("tollywood", "Tollywood", "te", 100), kick="తెలుగు", script=1),
        S("kollywood", "Kollywood", "movie:743563", "#ff5a1f", indian_rails("kollywood", "Kollywood", "ta", 100), kick="தமிழ்", script=1),
        S("mollywood", "Mollywood", "movie:1069945", "#5fd38d", indian_rails("mollywood", "Mollywood", "ml", 100), kick="മലയാളം", script=1),
        S("sandalwood", "Sandalwood", "movie:858485", "#ff6a2a", indian_rails("sandalwood", "Sandalwood", "kn", 40, small=True), kick="ಕನ್ನಡ", script=1),
        S("bengali", "Bengali", "movie:5801", "#e8e2d0", indian_rails("bengali", "Bengali", "bn", 40, small=True), kick="বাংলা", script=1),
        S("marathi", "Marathi", "movie|Sairat|2016", "#ffb84d", indian_rails("marathi", "Marathi", "mr", 20, small=True), kick="मराठी", script=1),
        S("punjabi", "Punjabi", "movie|Qismat|2018", "#ffcf33", indian_rails("punjabi", "Punjabi", "pa", 20, small=True), kick="ਪੰਜਾਬੀ", script=1),
    ]),
    ("Around the World", "around-the-world", "ROWS", [
        S("african", "African", "movie:1013865", "#ffb000", [
            rail("Kenyan Movies", reuse("tmdb.discover.movie.made_in_kenya.mgt7x013", "movie", "Made in Kenya")),
            rail("Nollywood Movies", reuse("tmdb.discover.movie.nollywood.mgt7x012", "movie", "Nollywood")),
            rail("South African Movies", disc("movie", "south-african", "South African Films", {"with_origin_country": "ZA", "vote_count.gte": 10})),
            rail("African Cinema", reuse("tmdb.discover.movie.african_cinema.mgt7x010", "movie", "African Cinema")),
            rail("African Series", reuse("tmdb.discover.series.african_series.mgt7x011", "series", "African Series")),
        ], kick="Kenya · Nigeria · South Africa"),
        S("k-drama", "K-Drama", "tv:93405", "#ff5fa2", [
            rail("Popular", merge("k-drama-popular", "K-Drama · Popular", [mdb(130778, "movie"), mdb(130775, "series")]), "K-Dramas"),
            rail("New", merge("k-drama-new", "K-Drama · New", [mdb(130779, "movie"), mdb(130777, "series")]), "K-Dramas"),
            rail("Top Rated", merge("k-drama-top", "Korean · Top Rated", [mdb(150310, "movie"), mdb(3584, "series")]), "K-Dramas"),
        ], kick="한국 드라마", script=1),
        S("anime", "Anime", "tv:85937", "#ff4f6d", [
            rail("Airing Now", reuse("mal.airing", "anime", "Anime · Airing Now")),
            rail("Trending", merge("anime-trending", "Anime · Trending", [mdb(88468, "movie"), mdb(88469, "series")], shape="landscape")),
            rail("Most Popular", reuse("mal.most_popular", "anime", "Anime · Most Popular")),
            rail("Top Rated", reuse("mal.top_anime", "anime", "Anime · Top Rated")),
            rail("Next Season", reuse("mal.upcoming", "anime", "Anime · Next Season")),
            rail("Films", reuse("mal.top_movies", "anime", "Anime · Top Films")),
        ], kick="アニメ", script=1),
        S("japanese", "Japanese", "movie|Godzilla Minus One|2023", "#ff6b6b", language_rails("japanese", "Japanese", "ja", "J-Dramas", extra={"without_genres": "16"}), kick="日本", script=1),
        S("chinese", "Chinese", "movie|Crouching Tiger, Hidden Dragon|2000", "#ff3b3b", language_rails("chinese", "Chinese", "zh", "C-Dramas", movie_lang="zh|cn", extra={"without_genres": "16"}), kick="中文", script=1),
        S("spanish", "Spanish", "tv:71446", "#ffcc33", language_rails("spanish", "Spanish", "es", top_votes=1000), kick="Español"),
        S("french", "French", "tv:96677", "#7aa6ff", language_rails("french", "French", "fr"), kick="Français"),
        S("turkish", "Turkish", "movie:637920", "#ff3b3b", language_rails("turkish", "Turkish", "tr", "Dizi", top_votes=100), kick="Türkçe"),
        S("nordic-noir", ["Nordic", "Noir"], "tv|The Bridge|2011", "#9fd3ff", language_rails("nordic-noir", "Nordic Noir", "sv|da|no|fi|is", extra={"with_genres": "80|53|9648"},
                                                                                tv_extra={"with_genres": "80|9648"}, top_votes=200), fs=.17, title="Nordic Noir"),
        S("british", "British", "tv|Peaky Blinders|2013", "#c8102e", language_rails("british", "British", "en", extra={"with_origin_country": "GB"},
                                                                     tv_extra={"with_origin_country": "GB"}, top_votes=2000), kick="UK"),
    ]),
    # Christmas leads in November and December.
    ("Moods & Themes", "moods-and-themes", "ROWS", [
        S("christmas", "Christmas", "movie:771", "#ff4d4d", mood_rails("christmas", "Christmas", kw("207317"), kw("207317"), 800, 5)),
        S("feel-good", "Feel-Good", "movie:346648", "#ffcc33", mood_rails("feel-good", "Feel-Good", kw("383896|275276|319357"), kw("383896|275276|319357"), 1000, 50)),
        S("date-night", "Date Night", "movie|Crazy Rich Asians|2018", "#ff7a9c", mood_rails("date-night", "Date Night", {"with_genres": "10749,35"}, None, 2000, 20, pop_votes=1000)),
        S("edge-of-your-seat", ["Edge of", "Your Seat"], "movie|Sicario|2015", "#ffd23f", mood_rails("edge-of-your-seat", "Edge of Your Seat", {"with_genres": "53", "vote_average.gte": 7}, {"with_genres": "80,9648", "vote_average.gte": 7.5}, 3000, 100), fs=.17, title="Edge of Your Seat"),
        S("mind-benders", "Mind-Benders", "movie:603", "#33ff99", mood_rails("mind-benders", "Mind-Benders", kw("362567|326438|10854|157171"), kw("362567|326438|10854|157171"), 1000, 20)),
        S("laugh-out-loud", ["Laugh", "Out Loud"], "movie|Superbad|2007", "#ffb000", mood_rails("laugh-out-loud", "Laugh Out Loud", {"with_genres": "35", "without_genres": "18|10749|16"}, {"with_genres": "35", "without_genres": "18|" + NO_TV}, 2000, 100), fs=.17, title="Laugh Out Loud"),
        S("tearjerkers", "Tearjerkers", "movie|The Fault in Our Stars|2014", "#7fb0ff", mood_rails("tearjerkers", "Tearjerkers", kw("156924|346048"), kw("156924|346048"), 500, 50)),
        S("family-night", ["Family", "Night"], "movie|Matilda|1996", "#7dff9b", mood_rails("family-night", "Family Night", {"with_genres": "10751"}, {"with_genres": "10751", "without_genres": NO_TV_KEEP_ANIM}, 2000, 50), fs=.17, title="Family Night"),
        S("heists", "Heists", "movie:161", "#e8c15a", mood_rails("heists", "Heists", kw("10051|15363|191845"), kw("10051|15363|191845"), 1000, 20)),
        S("time-travel", "Time Travel", "tv:70523", "#b48cff", mood_rails("time-travel", "Time Travel", kw("4379"), kw("4379"), 1000, 20)),
        S("spies", "Spies", "movie:353081", "#7fd1ff", mood_rails("spies", "Spies", kw("470"), kw("470"), 3000, 20)),
        S("superheroes", "Superheroes", "movie:414906", "#4d7dff", mood_rails("superheroes", "Superheroes", kw("9715"), kw("9715"), 2000, 20)),
        S("true-crime", "True Crime", "movie:1949", "#ff3b3b", mood_rails("true-crime", "True Crime", kw("33722"), kw("33722"), 150, 10)),
        S("true-stories", "True Stories", "movie:640", "#f2d08a", mood_rails("true-stories", "True Stories", kw("9672"), kw("9672"), 2000, 30)),
        S("space", "Space", "movie|Gravity|2013", "#8fb8ff", mood_rails("space", "Space", kw("9882|161176|3801"), kw("9882|161176|3801"), 1000, 20)),
        S("zombies", "Zombies", "tv|The Walking Dead|2010", "#9bd16b", mood_rails("zombies", "Zombies", kw("12377"), kw("12377"), 800, 20)),
    ]),
    ("Stars", "stars", "ROWS", [
        P("lupita-nyongo", "Lupita Nyong'o", "Nyong’o", "#ffb000", person("Lupita Nyong'o"), "movie:762441", person_rails(person("Lupita Nyong'o"), "star"), kick="Lupita"),
        P("shah-rukh-khan", "Shah Rukh Khan", "Khan", "#ff7a1a", person("Shah Rukh Khan"), "movie:872906", person_rails(person("Shah Rukh Khan"), "star", floor=20), kick="Shah Rukh"),
        P("zendaya", "Zendaya", "Zendaya", "#ff6fa8", person("Zendaya"), "movie:937287", person_rails(person("Zendaya"), "star", series=True)),
        P("prabhas", "Prabhas", "Prabhas", "#e8b46a", person("Prabhas"), "movie:801688", person_rails(person("Prabhas"), "star", floor=20)),
        P("denzel-washington", "Denzel Washington", "Washington", "#d4a05a", person("Denzel Washington"), "movie:558449", person_rails(person("Denzel Washington"), "star"), kick="Denzel"),
        P("rajinikanth", "Rajinikanth", "Rajinikanth", "#ffcc00", person("Rajinikanth"), "movie:937020", person_rails(person("Rajinikanth"), "star", floor=20)),
        P("allu-arjun", "Allu Arjun", "Arjun", "#ff4a2a", person("Allu Arjun"), "movie|Pushpa: The Rise - Part 1|2021", person_rails(person("Allu Arjun"), "star", floor=20), kick="Allu"),
        P("deepika-padukone", "Deepika Padukone", "Padukone", "#ff8fb1", person("Deepika Padukone"), "movie|Padmaavat|2018", person_rails(person("Deepika Padukone"), "star", floor=20), kick="Deepika"),
        P("vijay", "Vijay", "Vijay", "#ffd23f", person("Vijay"), "movie|Leo|2023", person_rails(person("Vijay"), "star", floor=20), kick="Thalapathy"),
        P("mohanlal", "Mohanlal", "Mohanlal", "#5fd38d", person("Mohanlal"), "movie|L2: Empuraan|2025", person_rails(person("Mohanlal"), "star", floor=20)),
        P("tom-cruise", "Tom Cruise", "Cruise", "#7fd1ff", person("Tom Cruise"), "movie|Mission: Impossible - The Final Reckoning|2025", person_rails(person("Tom Cruise"), "star"), kick="Tom"),
        P("keanu-reeves", "Keanu Reeves", "Reeves", "#c9a46a", person("Keanu Reeves"), "movie|John Wick: Chapter 3 - Parabellum|2019", person_rails(person("Keanu Reeves"), "star"), kick="Keanu"),
        P("margot-robbie", "Margot Robbie", "Robbie", "#ff7ac0", person("Margot Robbie"), "movie|Barbie|2023", person_rails(person("Margot Robbie"), "star"), kick="Margot"),
        P("pedro-pascal", "Pedro Pascal", "Pascal", "#ffa64d", person("Pedro Pascal"), "movie|The Fantastic Four: First Steps|2025", person_rails(person("Pedro Pascal"), "star", series=True), kick="Pedro"),
        P("viola-davis", "Viola Davis", "Davis", "#d48cff", person("Viola Davis"), "movie|The Woman King|2022", person_rails(person("Viola Davis"), "star"), kick="Viola"),
        P("leonardo-dicaprio", "Leonardo DiCaprio", "DiCaprio", "#9fd3ff", person("Leonardo DiCaprio"), "movie|Killers of the Flower Moon|2023", person_rails(person("Leonardo DiCaprio"), "star"), kick="Leonardo"),
    ]),
    ("Directors", "directors", "ROWS", [
        P("christopher-nolan", "Christopher Nolan", "Nolan", "#9ab8d8", director("Christopher Nolan"), "movie:157336", person_rails(director("Christopher Nolan"), "dir"), kick="Christopher", bw=True),
        P("ss-rajamouli", "S. S. Rajamouli", "Rajamouli", "#ff9a3c", director("S. S. Rajamouli"), "movie:350312", person_rails(director("S. S. Rajamouli"), "dir", floor=20), kick="S. S.", bw=True),
        P("wanuri-kahiu", "Wanuri Kahiu", "Kahiu", "#ff5fa2", person("Wanuri Kahiu"), "movie:517987", person_rails(director("Wanuri Kahiu"), "dir", floor=5), kick="Wanuri", bw=True),
        P("denis-villeneuve", "Denis Villeneuve", "Villeneuve", "#ff8a3d", director("Denis Villeneuve"), "movie:329865", person_rails(director("Denis Villeneuve"), "dir"), kick="Denis", bw=True),
        P("bong-joon-ho", "Bong Joon-ho", "Bong", "#8fd18f", director("Bong Joon-ho"), "movie:496243", person_rails(director("Bong Joon-ho"), "dir"), kick="Joon-ho", bw=True),
        P("mani-ratnam", "Mani Ratnam", "Ratnam", "#e6c27a", director("Mani Ratnam"), "movie:660046", person_rails(director("Mani Ratnam"), "dir", floor=20), kick="Mani", bw=True),
        P("quentin-tarantino", "Quentin Tarantino", "Tarantino", "#ffcc33", director("Quentin Tarantino"), "movie|Once Upon a Time... in Hollywood|2019", person_rails(director("Quentin Tarantino"), "dir"), kick="Quentin", bw=True),
        P("martin-scorsese", "Martin Scorsese", "Scorsese", "#ff5a4a", director("Martin Scorsese"), "movie|Goodfellas|1990", person_rails(director("Martin Scorsese"), "dir"), kick="Martin", bw=True),
        P("steven-spielberg", "Steven Spielberg", "Spielberg", "#7fd1ff", director("Steven Spielberg"), "movie|Raiders of the Lost Ark|1981", person_rails(director("Steven Spielberg"), "dir"), kick="Steven", bw=True),
        P("hayao-miyazaki", "Hayao Miyazaki", "Miyazaki", "#9be6c4", director("Hayao Miyazaki"), "movie|The Boy and the Heron|2023", person_rails(director("Hayao Miyazaki"), "dir"), kick="Hayao", bw=True),
        P("greta-gerwig", "Greta Gerwig", "Gerwig", "#ff9ad5", director("Greta Gerwig"), "movie|Little Women|2019", person_rails(director("Greta Gerwig"), "dir", floor=20), kick="Greta", bw=True),
        P("lokesh-kanagaraj", "Lokesh Kanagaraj", "Kanagaraj", "#ff6a2a", director("Lokesh Kanagaraj"), "movie|Master|2021", person_rails(director("Lokesh Kanagaraj"), "dir", floor=20), kick="Lokesh", bw=True),
        P("sanjay-leela-bhansali", "Sanjay Leela Bhansali", "Bhansali", "#e8b46a", director("Sanjay Leela Bhansali"), "movie|Bajirao Mastani|2015", person_rails(director("Sanjay Leela Bhansali"), "dir", floor=20), kick="Sanjay Leela", bw=True),
        P("rajkumar-hirani", "Rajkumar Hirani", "Hirani", "#7aa6ff", director("Rajkumar Hirani"), "movie|3 Idiots|2009", person_rails(director("Rajkumar Hirani"), "dir", floor=20), kick="Rajkumar", bw=True),
    ]),
    ("The Canon", "the-canon", "ROWS", [
        S("imdb-top-250", "IMDb", "movie:238", "#f5c518", [rail("Top 250 Movies", mdb(12306, "movie", "IMDb Top 250 · Movies")),
                                                             rail("Top 250 Series", mdb(94576, "series", "IMDb Top 250 · Series"))],
          kick="Top 250", nocase=1, title="IMDb Top 250"),
        S("best-picture", "Best Picture", "movie:872585", "#d4af37", [rail("Winners", mdb(110942, "movie", "Best Picture · Winners")),
                                                                       rail("Nominees", mdb(84226, "movie", "Best Picture · Nominees"))],
          kick="The Oscars"),
        S("letterboxd-250", "Letterboxd", "movie:346", "#40bcf4", [rail("Top 250", mdb(10526, "movie", "Letterboxd Top 250"))],
          kick="Top 250", title="Letterboxd 250"),
        S("a24", "A24", "movie:545611", "#f2f2f2", [rail("A24", mdb(6395, "movie", "A24"))]),
        S("palme-dor", "Palme d’Or", "movie|Anatomy of a Fall|2023", "#e3b04b", [rail("Every Winner", new_mdb(99248, "movie", "Palme d'Or", "kackebob", "cannes-film-festival-palme-dor", 98))],
          kick="Cannes", title="Palme d'Or"),
        S("criterion", "Criterion", "movie|In the Mood for Love|2000", "#e9e4da", [rail("The Collection", new_mdb(77495, "movie", "Criterion Collection", "jarvis-13941646", "criterion-collection", 3040)),
                                                               rail("New in the Collection", new_mdb(13674, "movie", "Criterion · New", "linvo", "criterion-new-movies", 1503))],
          kick="The Collection"),
    ]),
    ("Decades", "decades", "ROWS", [
        S(f"{d}", n, still, ac, [rail("Most Watched", reuse(f"tmdb.discover.movie.the_{start}s.mgt7x0{31 + (start - 1970) // 10}", "movie", f"The {d}")),
                                 tm("Top Rated", "DISCOVER", "movie", sort="vote_average.desc", voteCountGte=tv_top,
                                    releaseDateGte=f"{start}-01-01", releaseDateLte=f"{start + 9}-12-31"),
                                 tm("Most Watched Series", "DISCOVER", "tv", sort="vote_count.desc", withoutGenres=NO_TV.replace("16|", ""),
                                    voteCountGte=sv, releaseDateGte=f"{start}-01-01", releaseDateLte=f"{start + 9}-12-31")])
        for d, n, still, ac, start, tv_top, sv in (
            ("70s", "’70s", "movie:1366", "#ff9f43", 1970, 800, 50), ("80s", "’80s", "movie:105", "#ff3cac", 1980, 1200, 80),
            ("90s", "’90s", "movie:680", "#b06bff", 1990, 2000, 100), ("2000s", "2000s", "movie:155", "#4cc9f0", 2000, 3000, 150),
            ("2010s", "2010s", "movie:284054", "#7b61ff", 2010, 4000, 300), ("2020s", "2020s", "movie:361743", "#ffd166", 2020, 4000, 200))
    ]),
]

# The Indian Franchises folder: every saga TMDB Discover+ carried that is not a universe of its own.
OWN = {"Baahubali", "K.G.F", "Pushpa", "Jailer"}
_folder = next(f for t, s, v, fs in ROWS if s == "universes" for f in fs if f["slug"] == "indian-franchises")
for name, found in sorted(IDS["collections"].items()):
    if name in OWN or not found:
        continue
    best = next((c for c in found if c["name"].lower().startswith(name.lower())), found[0])
    _folder["rails"].append(tm(name, "COLLECTION", "movie", best["id"]))


for _, _, _, _folders in ROWS:
    for _f in _folders:
        _f["rails"] = split(_f["rails"])


# ---------------------------------------------------------------- rails Nuvio can read itself
# ElfHosted's AIOMetadata takes at most 200 enabled catalogs. A Discover rail with fixed rules (no rolling dates, no
# upper vote limit, not a merge) works the same as Nuvio's own TMDB Discover source, so it moves there and costs the
# addon nothing. Merged rails, rolling windows, Hidden Gems, lists and charts stay in the addon.
ADDON_CAP = 200
TO_NATIVE = {"with_genres": "withGenres", "without_genres": "withoutGenres", "with_keywords": "withKeywords",
             "without_keywords": "withoutKeywords", "with_original_language": "withOriginalLanguage",
             "with_origin_country": "withOriginCountry", "vote_count.gte": "voteCountGte",
             "vote_average.gte": "voteAverageGte", "primary_release_date.gte": "releaseDateGte",
             "first_air_date.gte": "releaseDateGte", "primary_release_date.lte": "releaseDateLte",
             "first_air_date.lte": "releaseDateLte", "watch_region": "watchRegion",
             "with_watch_providers": "withWatchProviders", "with_networks": "withNetworks", "with_companies": "withCompanies"}
IGNORED = {"sort_by", "include_adult", "with_watch_monetization_types"}


def native_of(cat, title):
    """The Nuvio TMDB Discover source equal to a fixed-rule Discover catalog, or None."""
    if not cat["id"].startswith("tmdb.discover.") or cat.get("mergedInto"):
        return None
    params = cat["metadata"]["discover"]["params"]
    if any(isinstance(v, str) and v.startswith("__tmdb_date__") for v in params.values()):
        return None
    if any(k not in TO_NATIVE and k not in IGNORED for k in params):
        return None
    media = cat["metadata"]["discover"]["mediaType"]
    filters = {TO_NATIVE[k]: v for k, v in params.items() if k in TO_NATIVE}
    return tm(typed(title, cat["type"]), "DISCOVER", media, sort=params.get("sort_by"), **filters)


# ---------------------------------------------------------------- checking rails against TMDB
def resolve(params):
    out = {}
    for k, v in params.items():
        if isinstance(v, str) and v.startswith("__tmdb_date__:"):
            _, preset, bound = v.split(":")
            d, n, _ = preset.split("_")
            n = int(n)
            lo, hi = (TODAY - dt.timedelta(days=n), TODAY) if d == "last" else (TODAY, TODAY + dt.timedelta(days=n))
            out[k] = (lo if bound == "from" else hi).isoformat()
        else:
            out[k] = v
    return out


def native_params(s):
    f = s.get("filters") or {}
    m = {"voteCountGte": "vote_count.gte", "releaseDateGte": ("primary_release_date.gte", "first_air_date.gte"),
         "releaseDateLte": ("primary_release_date.lte", "first_air_date.lte"), "withoutGenres": "without_genres",
         "withGenres": "with_genres", "withKeywords": "with_keywords", "withNetworks": "with_networks",
         "withOriginCountry": "with_origin_country", "withOriginalLanguage": "with_original_language",
         "voteAverageGte": "vote_average.gte", "withWatchProviders": "with_watch_providers", "watchRegion": "watch_region",
         "withCompanies": "with_companies"}
    tv = s["mediaType"] == "tv"
    p = {}
    for k, v in f.items():
        key = m.get(k)
        if isinstance(key, tuple):
            key = key[1] if tv else key[0]
        if key:
            p[key] = v
    t = s["tmdbSourceType"]
    if t == "PERSON":
        p["with_cast"] = s["tmdbId"]
    elif t == "DIRECTOR":
        p["with_crew"] = s["tmdbId"]
    elif t == "NETWORK":
        p["with_networks"] = s["tmdbId"] if not p.get("with_networks") else f"{s['tmdbId']}|{p['with_networks']}"
    elif t == "COMPANY":
        p["with_companies"] = s["tmdbId"]
    elif t in ("COLLECTION", "LIST"):
        return None
    if s.get("sortBy"):
        p["sort_by"] = s["sortBy"]
    return ("tv" if tv else "movie"), p


def counts(jobs):
    """jobs: {key: (media, params)} -> {key: total_results}, cached for today."""
    import urllib.parse
    import urllib.request
    from concurrent.futures import ThreadPoolExecutor
    path = os.path.join(HERE, "cache", "counts.json")
    cache = json.load(open(path)) if os.path.exists(path) else {}
    cache = {k: v for k, v in cache.items() if v.get("day") == TODAY.isoformat()}
    key = open(os.path.join(ROOT, "build", ".tmdbkey")).read().strip()

    def one(item):
        k, (media, params) = item
        q = {kk: (str(vv).lower() if isinstance(vv, bool) else vv) for kk, vv in params.items()}
        q.update(api_key=key, language="en-US", page=1)
        url = f"https://api.themoviedb.org/3/discover/{media}?{urllib.parse.urlencode(q)}"
        for attempt in range(4):
            try:
                with urllib.request.urlopen(url, timeout=30) as r:
                    d = json.load(r)
                    return k, {"day": TODAY.isoformat(), "n": d.get("total_results", 0),
                               "first": [x.get("title") or x.get("name") for x in d.get("results", [])[:4]]}
            except Exception:
                import time
                time.sleep(1 + attempt)
        return k, {"day": TODAY.isoformat(), "n": -1, "first": []}

    qkey = {k: json.dumps(v, sort_keys=True) for k, v in jobs.items()}
    todo = {k: v for k, v in jobs.items() if qkey[k] not in cache}
    with ThreadPoolExecutor(8) as ex:
        for k, v in ex.map(one, todo.items()):
            cache[qkey[k]] = v
    json.dump(cache, open(path, "w"), indent=0, ensure_ascii=False)
    return {k: cache[qkey[k]] for k in jobs}


def page_key(s):
    return json.dumps({k: v for k, v in s.items() if k != "title"}, sort_keys=True)


def pages(rails):
    """Nuvio TMDB rails -> {page_key: {"n", "ids"}} (first page), or {"parts": [[id, release_date]]} for a saga.
    Cached in cache/pages.json; delete it to fetch again."""
    import urllib.parse
    import urllib.request
    from concurrent.futures import ThreadPoolExecutor
    path = os.path.join(HERE, "cache", "pages.json")
    cache = json.load(open(path)) if os.path.exists(path) else {}
    key = open(os.path.join(ROOT, "build", ".tmdbkey")).read().strip()

    def one(s):
        if s["tmdbSourceType"] == "COLLECTION":
            url = f"https://api.themoviedb.org/3/collection/{s['tmdbId']}?api_key={key}&language=en-US"
        else:
            media, p = native_params(s)
            q = {kk: (str(vv).lower() if isinstance(vv, bool) else vv) for kk, vv in p.items()}
            url = f"https://api.themoviedb.org/3/discover/{media}?{urllib.parse.urlencode({**q, 'api_key': key, 'language': 'en-US', 'page': 1})}"
        for attempt in range(4):
            try:
                with urllib.request.urlopen(url, timeout=30) as r:
                    d = json.load(r)
                if s["tmdbSourceType"] == "COLLECTION":
                    return page_key(s), {"parts": [[x["id"], x.get("release_date") or ""] for x in d.get("parts", [])]}
                return page_key(s), {"n": d.get("total_results", 0), "ids": [x["id"] for x in d.get("results", [])]}
            except Exception:
                import time
                time.sleep(1 + attempt)
        return page_key(s), None

    todo = {page_key(s): s for s in rails if page_key(s) not in cache and (s["tmdbSourceType"] == "COLLECTION" or native_params(s))}
    with ThreadPoolExecutor(8) as ex:
        for k, v in ex.map(one, todo.values()):
            if v is not None:
                cache[k] = v
    json.dump(cache, open(path, "w"), indent=0, ensure_ascii=False)
    return cache


def needless(s, kept, P):
    """Why a Nuvio TMDB rail adds nothing to its folder, or None: a saga with fewer than two films out, or a rail of
    20 titles or fewer (so all of it shows at once) that an earlier rail of the folder already shows."""
    info = P.get(page_key(s))
    if not info:
        return None
    if s["tmdbSourceType"] == "COLLECTION":
        out = sum(1 for _, d in info["parts"] if d and d <= TODAY.isoformat())
        return f"only {out} of its films out" if out < 2 else None
    if not info["ids"] or info["n"] > 20:
        return None
    for e in kept:
        if e.get("provider") != "tmdb" or e["mediaType"] != s["mediaType"] or e["tmdbSourceType"] == "COLLECTION":
            continue
        seen = set((P.get(page_key(e)) or {}).get("ids", []))
        if len(seen & set(info["ids"])) >= 0.9 * len(info["ids"]):
            return f"all {info['n']} titles already in {e['title']}"
    return None


def catalog_jobs(cat):
    if cat["id"].startswith("tmdb.discover."):
        media = cat["metadata"]["discover"]["mediaType"]
        p = resolve(cat["metadata"]["discover"]["params"])
        return {f"{cat['id']}|{cat['type']}": (media, p)}  # keyed below by the query itself
    return {}


def ckey(cat):
    return f"{cat['id']}|{cat['type']}"


# ---------------------------------------------------------------- main
def main():
    base = sys.argv[1]
    assert base.endswith("/"), "COVER_BASE must end in /"
    check = "--counts" in sys.argv
    tag = next((a.split("=", 1)[1] for a in sys.argv if a.startswith("--tag=")), None)
    named_as = lambda stem, ext, plain: f"{stem}-{tag}{ext}" if tag else plain
    os.makedirs(DIST, exist_ok=True)

    # 1. how many titles each rail has today
    n_of = {}
    if check:
        jobs = {}
        for c in CATS:
            jobs.update(catalog_jobs(c))
        native = {}
        for _, cslug, _, folders in ROWS:
            for f in folders:
                for r in f["rails"]:
                    if r and "addon" not in r:
                        np = native_params(r)
                        if np:
                            native[json.dumps(r, sort_keys=True)] = np
        res = counts({**jobs, **native})
        n_of = {k: v["n"] for k, v in res.items()}
        first_of = {k: v["first"] for k, v in res.items()}
        mine = [r for _, _, _, fs in ROWS for f in fs for r in f["rails"] if r and "addon" not in r]
        mine += [nat for _, _, _, fs in ROWS for f in fs for r in f["rails"] if r and "addon" in r
                 for nat in [native_of(r["addon"], typed(r["title"], r["addon"]["type"]))] if nat]
        P = pages([{**r, "title": ""} for r in mine])

    def titles(cat):
        """Known title count for a catalog; None when it is not a Discover rail (lists and charts are trusted)."""
        if cat["id"].startswith("merged."):
            ns = [titles(BY_KEY[(s["catalogId"], s["catalogType"])]) for s in cat["metadata"]["mergedSources"]]
            ns = [n for n in ns if n is not None]
            return sum(ns) if ns else None
        if cat["id"].startswith("mdblist."):
            return cat.get("metadata", {}).get("itemCount")
        return n_of.get(ckey(cat))

    # 2. drop thin rails (and TMDB rails that add nothing: needless), then any merge source a dropped merge no longer needs
    report, dropped, out = [], [], []
    for title, cslug, view, folders in ROWS:
        coll = {"id": str(uuid.uuid5(NS, f"everything-v5/{cslug}")), "title": title, "backdropImageUrl": None,
                "pinToTop": True, "viewMode": view, "showAllTab": view == "TABBED_GRID", "folders": []}
        report.append(f"\n== {title} ({view})")
        for f in folders:
            key = f"{cslug}--{f['slug']}"
            sources = []
            for r in f["rails"]:
                if not r:
                    continue
                if "addon" in r:
                    cat = r["addon"]
                    name = typed(r["title"], cat["type"])
                    n = titles(cat) if check else None
                    if n is not None and 0 <= n < MIN_TITLES:
                        dropped.append(f"{key}: {name} ({cat['name']}) had {n}")
                        continue
                    nat = native_of(cat, name)
                    why = needless(nat, sources, P) if nat and check else None
                    if why:
                        dropped.append(f"{key}: {name} (TMDB discover): {why}")
                        continue
                    if nat:
                        sources.append(nat)
                        report.append(f"  {f['title']:<22} {name:<26} tmdb discover (fixed rule){'':<25} {'' if n is None else n}")
                        continue
                    sources.append({"provider": "addon", "addonId": ADDON_ID, "addonName": ADDON_NAME,
                                    "type": cat["type"], "catalogId": cat["id"], "catalogName": cat["name"],
                                    "title": name, "genre": None, "_cat": cat})
                    report.append(f"  {f['title']:<22} {name:<26} {cat['id']:<48} {'' if n is None else n}")
                else:
                    n = n_of.get(json.dumps(r, sort_keys=True)) if check else None
                    r = {**r, "title": typed(r["title"], r["mediaType"])}
                    if n is not None and 0 <= n < (3 if cslug == "universes" else MIN_TITLES):
                        dropped.append(f"{key}: {r['title']} (TMDB {r['tmdbSourceType']}) had {n}")
                        continue
                    why = needless(r, sources, P) if check else None
                    if why:
                        dropped.append(f"{key}: {r['title']} (TMDB {r['tmdbSourceType']}): {why}")
                        continue
                    sources.append(r)
                    report.append(f"  {f['title']:<22} {r['title']:<26} tmdb {r['tmdbSourceType'].lower():<43} {'' if n is None else n}")
            if not sources:
                raise SystemExit(f"{key}: every rail was dropped")
            coll["folders"].append({"_key": key, "_f": f, "id": str(uuid.uuid5(NS, f"everything-v5/{cslug}/{f['slug']}")),
                                    "title": f["title"], "sources": sources})
        out.append(coll)

    # 2b. Nuvio titles an addon rail with its catalog's name and ignores the rail title in the collection, adding
    #     " - Movie" / " - Series" only on a profile with Show Catalog Type on. So each catalog takes its rail's full
    #     name ("Top 10 Movies", "Popular Series"), and Show Catalog Type belongs off; the three Home rows keep theirs.
    #     Card shape is left to Nuvio: rails follow the profile's landscape setting, so no catalog asks for landscape
    #     art (a landscape-flagged catalog sends wide art that a portrait card crops).
    named = {}
    for coll in out:
        for f in coll["folders"]:
            for s_ in f["sources"]:
                cat = s_.get("_cat")
                if not cat or cat in HOME:
                    continue
                if id(cat) in named and named[id(cat)] != s_["title"]:
                    raise SystemExit(f"{cat['id']} is both {named[id(cat)]!r} and {s_['title']!r}")
                named[id(cat)] = cat["name"] = s_["catalogName"] = s_["title"]

    # 2c. no folder may show two rails under one name, whichever way Show Catalog Type is set
    for coll in out:
        for f in coll["folders"]:
            for on in (False, True):
                seen = [s_["title"] + (f" - {TYPE_LABEL.get(s_['type'], s_['type'].title())}" if on and s_["provider"] == "addon" else "")
                        for s_ in f["sources"]]
                twice = sorted({t for t in seen if seen.count(t) > 1})
                if twice:
                    raise SystemExit(f"{coll['title']} / {f['title']}: two rails named {twice} (Show Catalog Type {on})")

    # 3. the addon config: Home rows, then every catalog a kept rail reads (and its merge sources), in row order
    used = []

    def use(cat):
        if cat in used:
            return
        if cat["id"].startswith("merged."):
            for s in cat["metadata"]["mergedSources"]:
                use(BY_KEY[(s["catalogId"], s["catalogType"])])
        used.append(cat)

    for c in HOME:
        use(c)
    for coll in out:
        for f in coll["folders"]:
            for s in f["sources"]:
                if "_cat" in s:
                    use(s.pop("_cat"))

    for c in used:
        (c.get("metadata") or {}).pop("posterShape", None)

    backup = json.load(open(BACKUP))
    cfg = copy.deepcopy(backup["config"])
    cfg.pop("apiKeys", None)
    for stamp in ("configHash", "lastModified", "configVersion"):
        cfg.pop(stamp, None)
    cfg.update(addonName="Everything Metadata", catalogs=used, posterRatingProvider="none",
               enableRatingPostersForLibrary=False, showDisabledCatalogs=False, timezone="Africa/Nairobi",
               mdblistWatchTracking=False)  # five profiles share this addon; tracking merged their history
    # MyAnimeList has no backgrounds, so anime landscape cards were blank (15 of 25 in Airing Now); Cinemeta's are
    # there for any anime IMDb knows, and AIOMetadata recommends them
    cfg["artProviders"] = {**cfg["artProviders"], "anime": {**cfg["artProviders"]["anime"], "background": "imdb"}}
    addon_file = {"version": "4.2.3", "exportedAt": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
                  "config": cfg,
                  "metadata": {"apiKeysExcluded": True, "totalCatalogs": len(used),
                               "enabledCatalogs": sum(1 for c in used if c["enabled"])}}
    json.dump(addon_file, open(os.path.join(DIST, named_as("everything-metadata", ".json", "everything-metadata-v5.json")), "w"), ensure_ascii=False, indent=1)

    # 4. the Nuvio collection, and the cover specs
    covers = {}
    for coll in out:
        cslug = next(s for t, s, v, fs in ROWS if t == coll["title"])
        for f in coll["folders"]:
            key, spec = f.pop("_key"), f.pop("_f")
            f.update({
                "coverImageUrl": f"{base}covers/{cslug}/{spec['slug']}.webp",
                "focusGifUrl": f"{base}anim/{cslug}/{spec['slug']}.webp",
                "focusGifEnabled": True, "mobileFocusGifEnabled": True, "coverEmoji": None,
                "tileShape": "LANDSCAPE", "hideTitle": True,
                "heroBackdropUrl": f"{base}covers/{cslug}/{spec['slug']}.webp", "heroVideoUrl": None, "titleLogoUrl": None,
            })
            f["sources"] = [{k: v for k, v in s.items() if not k.startswith("_")} for s in f["sources"]]
            covers[key] = {**spec["cover"], "row": cslug, "slug": spec["slug"], "title": spec["title"]}
    with open(os.path.join(DIST, named_as("everything-collections", ".json", "everything-collections.json")), "w") as fh:
        json.dump(out, fh, ensure_ascii=False, indent=2)
        fh.write("\n")
    with open(os.path.join(DIST, named_as("everything-collections", ".min.json", "everything-collections.min.json")), "w") as fh:
        json.dump(out, fh, ensure_ascii=False, separators=(",", ":"))
    json.dump({"rows": [[t, s] for t, s, v, fs in ROWS], "covers": covers},
              open(os.path.join(DIST, "folders.json"), "w"), ensure_ascii=False, indent=1)
    with open(os.path.join(DIST, named_as("report", ".txt", "report.txt")), "w") as fh:
        fh.write("\n".join(report) + "\n\nDropped (fewer than %d titles today, or nothing a rail before it lacks):\n" % MIN_TITLES + "\n".join(dropped) + "\n")

    n_f = sum(len(c["folders"]) for c in out)
    n_r = sum(len(f["sources"]) for c in out for f in c["folders"])
    n_a = sum(1 for c in out for f in c["folders"] for s in f["sources"] if s["provider"] == "addon")
    vis = [c for c in used if c["enabled"]]
    if len(vis) > ADDON_CAP:
        raise SystemExit(f"{len(vis)} enabled catalogs: over the instance's cap of {ADDON_CAP}")
    print(f"{len(out)} rows, {n_f} folders, {n_r} rails ({n_a} from {ADDON_NAME}, {n_r - n_a} from TMDB in Nuvio)")
    print(f"addon config: {len(used)} catalogs, {len(vis)} in the manifest "
          f"({sum(1 for c in vis if c['id'].startswith('merged.'))} merged), {sum(1 for c in vis if c['showInHome'])} on Home")
    print(f"dropped {len(dropped)} rails" + (":\n  " + "\n  ".join(dropped) if dropped else ""))


if __name__ == "__main__":
    main()
