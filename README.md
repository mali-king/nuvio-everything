# Nuvio Everything Collection

## v5: Everything, rebuilt

Eleven Home rows and 135 folders on one catalogue addon, **Everything Metadata v5** (AIOMetadata), with a
**Headliner** cover for every folder: the star of a defining film stands in front of the folder's name, and every
cover has a hover loop. Built for the Nuvio app (desktop 0.1.39 checked; update to 0.1.41 first, it fixes a crash
with animated collection covers).

| Row (Home order) | Folders | Opens as | Rails |
|---|---|---|---|
| Top 10 Today | 10 | rows | FlixPatrol: Kenya for Netflix, the US for global services, India for JioHotstar and ZEE5 |
| Streaming | 16 | rows | Top 10 Today, New, Popular, Originals, Top Rated |
| Universes | 21 | rows | Films in story order and series, from TMDB collections and keywords (Nuvio reads them itself) |
| Genres | 12 | rows | Trending, Popular, New, Top Rated, Hidden Gems, Classics |
| Indian Cinema | 8 | rows | In Cinemas Now, New on Streaming, Popular, Blockbusters, Top Rated, Series, Classics |
| Around the World | 10 | rows | Trending, Popular, New, Top Rated, Series (Anime from MyAnimeList, African from Kenya, Nigeria and South Africa) |
| Moods & Themes | 16 | rows | Popular, Top Rated, Series |
| Stars | 16 | rows | Essentials, Newest, Top Rated |
| Directors | 14 | rows | Essentials, Newest, Top Rated |
| The Canon | 6 | rows | IMDb Top 250, Best Picture, Letterboxd 250, A24, Palme d'Or, Criterion |
| Decades | 6 | rows | Most Watched, Top Rated, Series |

583 rails (v5.3): 211 from Everything Metadata, 372 that Nuvio reads from TMDB itself. ElfHosted's AIOMetadata takes at
most 200 enabled catalogs, so every rail with a fixed rule is one of Nuvio's own TMDB sources; the addon keeps what only
it can do (199 catalogs): rolling date windows, Hidden Gems, lists and charts. Movies and series are always separate
rails (only the three Home rows are merged); "New" and "Coming Soon" use rolling date windows. Every folder opens as
rails: Nuvio draws rails as landscape cards when the profile's landscape setting is on, while its grid view is always
portrait. No catalog asks for landscape art. Every rail was checked against TMDB on 1 Dec 2026 and any with fewer than
8 titles left out (3 for a saga); so is a TMDB rail of 20 titles or fewer that an earlier rail in its folder already
shows in full (a director's Essentials, Newest and Top Rated are often the same handful of films), and a saga with fewer
than two films out. `v5/report.txt` lists each rail, its count, and what was left out and why.

**Rail names.** Every rail says what it holds: "Top 10 Movies" and "Top 10 Series", "Popular J-Dramas", "Classic
Movies". Nuvio titles an addon rail with its catalog's name and ignores the title in the collection; it adds
" - Movie" / " - Series" only on a profile with **Show Catalog Type** on, and never to its own TMDB rails. So the name,
type included, lives in each catalog, and Show Catalog Type belongs off (on, a rail reads "Top 10 Movies - Movie").
`spec.py` refuses to build a folder that would show two rails under one name, with the setting either way.

Three addon rows go on Home: **Top 10 in Kenya Today**, **New & Hot** and **Coming Soon**.

### Files

- `v5/everything-collections.min.json`: the Nuvio import file (paste its contents). `v5/everything-collections.json` is the same, indented.
- `v5/covers/<row>/<folder>.webp`: 1600×900 covers. `v5/anim/<row>/<folder>.webp`: 576×324 hover loops (a Mac
  tile at 2×), 40 frames at 10 fps, every frame a keyframe; frame 0 is the still.
- The AIOMetadata import file is written to `dist/v5/everything-metadata-v5.3.json` and is not committed: it carries
  your settings (API keys are left out and the import keeps the ones you have).
- `build/v5/`: the pipeline. `design/v5/`: the design page and the cover engine.

### Switching over

1. Update Nuvio to 0.1.41.
2. AIOMetadata configure page → Import → `dist/v5/everything-metadata-v5.3.json` → Save. It replaces the catalogs and
   keeps your API keys and logins. This alone renames the addon rails on every profile.
3. Nuvio → Collections → Import → paste `v5/everything-collections.min.json` (or a look's file, below). Importing
   replaces the collections on the profile; it renames the rails Nuvio reads from TMDB ("Popular - Movies" →
   "Popular Movies").
4. Nuvio → Settings → Home screen: Show Catalog Type off, on every profile.
5. Remove TMDB Discover+; in Home settings hide Cinemeta's Popular and Featured rows.

### Rebuilding

```sh
python3 -I build/v5/lookup.py                         # one-off TMDB / MDBList ids  -> build/v5/cache/ids.json
python3 -I build/v5/spec.py https://raw.githubusercontent.com/mali-king/nuvio-everything/v5/v5/ --counts --tag=v5.3
for x in .json .min.json; do cp dist/v5/everything-collections-v5.3$x v5/everything-collections$x; done
cp dist/v5/report-v5.3.txt v5/report.txt
python3 -I build/v5/looks.py import https://raw.githubusercontent.com/mali-king/nuvio-everything/v5-looks/v5/looks/
python3 -I build/v5/covers.py logos|design|cands|people   # art at 1920 px -> design/v5/final/
node build/v5/export.cjs --score OUT.json             # score candidate stills; then covers.py pick PICKS.json
node build/v5/export.cjs --place                      # place every name (design/v5/final/place.json)
node build/v5/export.cjs v5                           # render covers and loops
```

`build/v5/spec.py` is the single spec: rows, folders, rails, rail recipes and each cover's still. The Headliner
engine is `design/v5/site/tiles.js`: it fits every name to 86% of the cover's width with Mona Sans's width axis, and
`V5.place()` measures how much of each letter the star covers (at most 26% of the name, never the first or last
letter, logos 98.5% clear), moving the name or re-framing the still, or bringing the name in front.

### Four more looks

The same 135 folders and rails (the v5.3 collection), with each set of covers
drawn in a different look. Importing one replaces the collections on the profile, like any import.

| Look | Cover | Hover loop | Import file |
|---|---|---|---|
| A · Title Card | the still in a wide band, the name in Bodoni capitals at the bottom left | the shot drifts closer, the name opens up | `v5/looks/title-card/everything-collections.min.json` |
| C · Breakout | the scene in a rounded window, its star stepping out over the top edge | the window grows and the star climbs out | `v5/looks/breakout/everything-collections.min.json` |
| J · Stage | the star in a spotlight on a glossy floor, the name reflected beside them | the light comes up, the star steps forward | `v5/looks/stage/everything-collections.min.json` |
| N · Focus Pull | the scene out of focus behind a sharp star | focus racks back onto the scene | `v5/looks/focus-pull/everything-collections.min.json` |

Each look's covers are in `v5/looks/<look>/covers/` (1600×900) and its loops in `v5/looks/<look>/anim/` (576×324,
40 frames at 10 fps; frame 0 is the still). The import files point at tag `v5-looks`.

```sh
python3 -I build/v5/looks.py art                      # full-size stills and cut-outs, design/v5/looks/data.json
node build/v5/export_looks.cjs fp --place              # Focus Pull: frame each cover clear of its title (place-fp.json)
node build/v5/export_looks.cjs tc|bo|sg|fp             # render one look's covers and loops into v5/looks/<look>/
node build/v5/export_looks.cjs tc --sheet OUT.jpg [ROW] [POSE]   # a contact sheet
python3 -I build/v5/looks.py import https://raw.githubusercontent.com/mali-king/nuvio-everything/v5-looks/v5/looks/
```

The engine is `design/v5/looks.html`, the four looks as designed on `board/develop.html`; the hover state is one value
(`--p`, 0 to 1), so every loop frame is posed exactly. Where a star runs into the edge of its photo (most portraits'
shoulders, figures cut at the knee), `looks.py art` notes the side and the engine fades it out instead of showing a
straight cut. Kickers shrink to their look's title column and wrap onto two lines rather than go below 1.6% of the width.
In Focus Pull the title sits over the scene, so `--place` searches each cover's zoom and position for the framing that
keeps the star (faces most) clear of the title, kicker and logo without cropping it; a wide shot can shrink into the top
right corner, fading into a darker, softer copy of itself. 23 covers are placed this way; the rest keep the default framing.

### The Cinema set

Three looks drawn for Nuvio 0.1.43 and later, which puts a blurred, tinted copy of the hero behind the whole home and
draws every card's edge light, sheen and accent focus ring itself. So these covers carry no frame, floor or reflection
of their own; each sets one big name in Inter (the face Nuvio's JetBrains Sans is drawn from) that still reads on a
160 pt card, and the Top 10 cards are told apart by logo and country ("Top 10 · Kenya"), not by a repeated "10".
The same 135 folders and rails (the v5.3 collection).

| Look | Cover | Hover loop | Import file |
|---|---|---|---|
| Clearlogo | the scene full bleed, the name set like a title logo at the bottom left, as Nuvio's own landscape cards show theirs | a slow push in | `v5/looks/clearlogo/everything-collections.min.json` |
| Duotone | the scene in two tones picked by the folder's colour, the star in full colour in front | the colour floods back into the scene | `v5/looks/duotone/everything-collections.min.json` |
| Ambient | the scene melted into a field of its own colours, the star sharp in front, the name on a frosted plate | the light rises, the star steps in | `v5/looks/ambient/everything-collections.min.json` |

Where a folder's cut-out is a group much wider than tall, or the whole frame (15 folders: Horror, Heists, Apple TV…),
Ambient shows the scene itself, sharp on the right and melting into the field on the left, rather than shrink the group
to fit. Duotone lifts each still's grey until its mean sits near the middle, so dark stills show both tones. The names
are set in a copy of Inter kept in `design/v5/fonts/` (SIL Open Font License). The import files point at tag `v5-cinema`.

```sh
node build/v5/export_looks.cjs cl|dt|am               # render one look's covers and loops into v5/looks/<look>/
python3 -I build/v5/looks.py import https://raw.githubusercontent.com/mali-king/nuvio-everything/v5-cinema/v5/looks/ cl dt am
```

### The Studio set

Eight redesigned looks (A–H) for Nuvio 0.1.44+ across all 135 v5.3 folders and rails, each with `1600×900` covers
(`v5/looks/<look>/covers/`) and `576×324` 40-frame 10 fps animated WebP hover loops (`v5/looks/<look>/anim/`).
The import files point at tag `v5-studio`.

| Look | Cover | Hover loop | Import file |
|---|---|---|---|
| A · Monograph | archival split-field collector edition: tinted obsidian spine with index, title and color-key bar beside an unobstructed cinema aperture | cinema aperture widens, shot dollies in, seam pip glides down the rail | `v5/looks/monograph/everything-collections.min.json` |
| B · Reeded Prism | full-bleed film refracted vertically through cylindrical fluted glass ribs on the left, meeting a sharp widescreen frame and horizontal anamorphic flare | fluted glass prism glides open, glass ribs shimmer laterally, flare brightens | `v5/looks/reeded-prism/everything-collections.min.json` |
| C · Eclipse | OLED void with a luminous chromatic portal framing the scene while single-subject stars break sculpturally over the glowing top rim | corona expands and warms, outer tick ring rotates, hero rises slightly | `v5/looks/eclipse/everything-collections.min.json` |
| D · Pigment Studio | jewel-toned signature pigment sleeves (neutral alabaster for monochrome folders) with flush Swiss type, index stamp and recessed cinema plate | cinema plate lifts with deeper shadow while a diagonal silk-foil sheen sweeps across | `v5/looks/pigment-studio/everything-collections.min.json` |
| E · Alabaster Gallery | warm cotton-ivory collector paper, charcoal Baskerville typography, letterpress hairline frame and a vivid mounted cinema plate | color wash blooms warmer, letterpress border illuminates, print glides forward | `v5/looks/alabaster-gallery/everything-collections.min.json` |
| F · 70mm IMAX Gate | matte black 70mm celluloid gate with backlit translucent sprocket perforations glowing with the movie's own live color and amber edge codes | 70mm sprocket strip advances laterally while warm halation blooms | `v5/looks/imax-70mm/everything-collections.min.json` |
| G · Prestige Noir | double-exposure opening-credit aesthetic: atmospheric monochrome mist, chiaroscuro hero and wide-tracked Didot credit typography | cinema color awakens out of monochrome mist and title tracking widens subtly | `v5/looks/prestige-noir/everything-collections.min.json` |
| H · 3D Parallax Slab | frameless cinema glass screen suspended at a 3D perspective angle with a luminous beveled edge, faint studio grid and flat foreground type | 3D screen swings flatter toward the viewer (`-18° → -7°`) with a glass reflection sweep | `v5/looks/parallax-slab/everything-collections.min.json` |

```sh
node build/v5/export_looks.cjs mo|rp|ec|pg|al|im|pn|sl   # render one look's covers and loops into v5/looks/<look>/
python3 -I build/v5/looks.py import https://raw.githubusercontent.com/mali-king/nuvio-everything/v5-studio/v5/looks/ mo rp ec pg al im pn sl
```

## Earlier versions

Seven Home rows and 78 folders for Nuvio, built on one AIOMetadata addon, **Everything Metadata**
(197 catalogs), with an Aurora Glass cover for every folder and an animated cover for each Top 10 folder.
The Showcase look (tag v4) has a hover loop for every folder.

Checked against Nuvio 1.1.39 for macOS (`Collection`, `CollectionFolder`, `TmdbCollectionSourceResolver`). The
JSON passes the same checks as Nuvio's `validateImportModel`.

### v1–v4: what's in it

| Row (Home order) | Folders | Opens as | Built from |
|---|---|---|---|
| Top 10 Today | 12 | grid with All tab | FlixPatrol: Kenya for Netflix, the US for global services, India for JioHotstar and ZEE5 |
| Streaming Services | 21 | rows | Top 10, full catalog and New on … per service; five small Indian services from TMDB |
| Genres | 11 | rows | Popular, Top Rated and New for every genre: MDBList, and TMDB where MDBList has no list |
| Around the World | 9 | rows | K-Drama, Anime (MAL and MDBList), African and Made in Kenya; the rest by original language from TMDB |
| Moods & Themes | 14 | grid with All tab | TMDB keywords: the addon's row, plus Series and Top Rated from TMDB |
| The Canon | 5 | grid with All tab | IMDb Top 250, Best Picture, Letterboxd 250, A24, TMDB Top Rated |
| Decades | 6 | rows | Most-voted films, Top Rated films and the most-watched series of each decade |

287 rows in all: 193 from Everything Metadata and 94 that Nuvio reads from TMDB itself.

### Changes in v4

- Hover loops for all 78 Showcase folders (were 12). Service tiles get their own motion: the brand light
  breathes and a glint crosses the logo. Frame 0 of every loop is the published still.
- Every Genres folder has Popular, Top Rated and New (Thriller and Romance gained Top Rated; Mystery gained
  Popular and New, movies and series).
- Moods & Themes folders gained Series and Top Rated rows; Decades gained Top Rated films and Series.
- Language series rows leave out Animation, so donghua and cartoons no longer lead Chinese and French.
- Spanish covers all Spanish-language titles, not only Spain. Turkish Top Rated needs 100 votes, not 300
  (it had 14 films).
- EPIC ON and Hungama Play have one Series row: their whole TV catalog fits on one page, so Popular and
  New showed the same titles.
- Christmas leads Moods & Themes; Spooky Season moved to the end until October.

### Files

- `everything-collections.min.json`: the file to import (paste its contents).
- `everything-collections.json`: the same, indented, for reading and diffs.
- `covers/<row>/<folder>.webp`: 1600×900 covers, about 65 KB each.
- `anim/top-10-today/<folder>.webp`: 512×288 animated WebP, 36 frames at 10 fps, every frame a keyframe.
  The Mac plays it while you hover a tile; the iPhone loops it.
- `build/` and `board/`: the pipeline that produced all of it.

### Other looks (tag v2)

The same collection with four other cover designs. Every folder, row and source is identical to the
Aurora Glass file; only the covers change, so you can switch looks by importing a different file.

| Look | Import file | What it is |
|---|---|---|
| Polaroid Table | `styles/polaroid-table/polaroid-table.json` | Instant photos on a desk, labelled in marker; Top 10 gets a sticky note |
| Arcade | `styles/arcade/arcade.json` | Each film as a 16-bit title screen, PICO-8 colours, CRT glass |
| Riso Zine | `styles/riso-zine/riso-zine.json` | Two-ink risograph prints, torn, taped and scribbled on |
| Hype Reel | `styles/hype-reel/hype-reel.json` | Sports-broadcast style: slashed colour panel, cast breaking out, echoing type |

Two more under tag v3:

| Look | Import file | What it is |
|---|---|---|
| True Black Mono | `styles/true-black-mono/true-black-mono.json` | Pure black for OLED: the cast cut out in silver and lit out of the black, white type and logos |
| Showcase | `styles/showcase/showcase.json` | Built like a premium streaming app: true-colour key art, brand tiles for services, a Top 10 badge |

Tag v4 updates Showcase: the v4 rows above, and a hover loop for every folder (`styles/showcase/anim/`).

Each look has `covers/` (1600×900) and `anim/` (the 12 Top 10 hover loops) beside its import file, served from
`raw.githubusercontent.com/mali-king/nuvio-everything/<tag>/styles/<look>/`.

### Before you import

- Install Everything Metadata in Nuvio first. Nuvio only resolves an addon row when an installed addon's
  manifest declares that catalog.
- Importing replaces the collections on the profile.

### Rebuilding

```sh
python3 -I build/everything.py <everything-config.json> https://raw.githubusercontent.com/mali-king/nuvio-everything/<tag>/
python3 -I build/hires.py build/stills.json board/assets/art/art.json board/assets/hi/still
node build/export_covers.cjs
```

`build/everything.py` is the single spec: every folder's cover, its rows, and which collection it sits in.
It checks every addon row against the config before writing anything. In place of the config export (which
holds API keys) it also takes the installed addon's `manifest.json`. The cover design lives in
`board/covers.html`; `covers.html#r-<folder key>` draws one cover full-window for the exporter. New covers
need a new tag, since Nuvio caches by URL.

The other looks:

```sh
python3 -I build/styles_assets.py                      # stills, cut-outs, Polaroid back photos -> board/styles.js
node build/export_styles.cjs dist/styles               # all four looks; or name some: pol arc riso hype
python3 -I build/style_collections.py dist/styles <tag>  # one import file per look, v1 with the cover URLs swapped
```

The four designs live in `board/styles.html`; `styles.html#r-<look>-<folder key>` draws one cover and
`styles.html?s=<look>` draws a look's whole sheet.

True Black Mono and Showcase live in `board/looks3.html` (styles `mono` and `app`, same contract), with the
candidates that were not picked:

```sh
LAB=looks3 node build/export_styles.cjs dist/styles                                   # mono and app
python3 -I build/style_collections.py dist/styles <tag> true-black-mono showcase
```

Showcase v4, with a loop for every folder (`ALLANIM=1`; `ONLYANIM=1 KEYS=…` renders only some loops):

```sh
LAB=looks3 ALLANIM=1 node build/export_styles.cjs dist/styles app
python3 -I build/style_collections.py dist/styles v4 showcase
```
