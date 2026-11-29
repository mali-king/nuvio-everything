# Nuvio Everything Collection

Seven Home rows and 78 folders for Nuvio, built on one AIOMetadata addon, **Everything Metadata**
(197 catalogs), with an Aurora Glass cover for every folder and an animated cover for each Top 10 folder.
The Showcase look (tag v4) has a hover loop for every folder.

Checked against Nuvio 1.1.39 for macOS (`Collection`, `CollectionFolder`, `TmdbCollectionSourceResolver`). The
JSON passes the same checks as Nuvio's `validateImportModel`.

## What's in it

| Row (Home order) | Folders | Opens as | Built from |
|---|---|---|---|
| Top 10 Today | 12 | grid with All tab | FlixPatrol: Kenya for Netflix, the US for global services, India for JioHotstar and ZEE5 |
| Streaming Services | 21 | rows | Top 10, full catalog and New on … per service; five small Indian services from TMDB |
| Genres | 11 | rows | Popular, Top Rated and New for every genre: MDBList, and TMDB where MDBList has no list |
| Around the World | 9 | rows | K-Drama, Anime (MAL and MDBList), African and Made in Kenya; the rest by original language from TMDB |
| Moods & Themes | 14 | grid with All tab | TMDB keywords: the addon's row, plus Series and Top Rated from TMDB |
| The Canon | 5 | grid with All tab | IMDb Top 250, Best Picture, Letterboxd 250, A24, TMDB Top Rated |
| Decades | 6 | grid with All tab | Most-voted films, Top Rated films and the most-watched series of each decade |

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

## Files

- `everything-collections.min.json`: the file to import (paste its contents).
- `everything-collections.json`: the same, indented, for reading and diffs.
- `covers/<row>/<folder>.webp`: 1600×900 covers, about 65 KB each.
- `anim/top-10-today/<folder>.webp`: 512×288 animated WebP, 36 frames at 10 fps, every frame a keyframe.
  The Mac plays it while you hover a tile; the iPhone loops it.
- `build/` and `board/`: the pipeline that produced all of it.

## Other looks (tag v2)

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

## Before you import

- Install Everything Metadata in Nuvio first. Nuvio only resolves an addon row when an installed addon's
  manifest declares that catalog.
- Importing replaces the collections on the profile.

## Rebuilding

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
