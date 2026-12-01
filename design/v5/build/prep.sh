#!/bin/zsh
# Web-size art for the v5 design page: plates and cut-outs at 960x540 WebP, portraits trimmed to 640 high,
# logos trimmed to 800 wide. Usage: zsh build/prep.sh   (from design/v5)
set -e
A=../../board/assets
W=work
O=site/img
mkdir -p $O/p $O/c $O/l $O/r

plate() { [ -f $O/p/$1.webp ] || magick "$2" -resize 960x540^ -gravity center -extent 960x540 -quality 80 $O/p/$1.webp; }
cut()   { [ -f $O/c/$1.webp ] || magick "$2" -background none -resize 960x540^ -gravity center -extent 960x540 -quality 82 -define webp:alpha-quality=90 $O/c/$1.webp; }
port()  { [ -f $O/c/$1.webp ] || magick "$2" -trim +repage -resize x640 -quality 84 -define webp:alpha-quality=90 $O/c/$1.webp; }
logo()  { [ -f $O/l/$1.webp ] || magick "$2" -trim +repage -resize '800x300>' -quality 92 -define webp:lossless=false $O/l/$1.webp; }

# Folders reusing earlier stills and cut-outs
for k in streaming-services--netflix streaming-services--prime-video streaming-services--disney-plus streaming-services--hbo-max \
         streaming-services--apple-tv streaming-services--crunchyroll streaming-services--jiohotstar \
         genres--action genres--horror genres--sci-fi genres--thriller genres--romance genres--comedy genres--drama \
         around-the-world--indian around-the-world--african around-the-world--k-drama around-the-world--anime \
         around-the-world--japanese around-the-world--spanish around-the-world--turkish around-the-world--french \
         moods-and-themes--christmas moods-and-themes--heists moods-and-themes--true-crime moods-and-themes--spies \
         moods-and-themes--superheroes the-canon--imdb-top-250 the-canon--best-picture the-canon--a24 \
         decades--80s decades--90s decades--2000s decades--2020s; do
  plate $k $A/hi/still/$k.jpg
  cut $k $A/st/cut/$k.png
done

# New stills picked for v5 (cut-out made from the same frame)
for f in $W/still/uni--* $W/still/ind--* $W/still/mood--* $W/still/canon--*; do
  k=${f:t:r}
  plate $k $f
  cut $k $W/cut/$k.png
done
for d in 70s 2010s; do
  plate decades--$d src/decades--$d-0.jpg
done
# People: a film plate, and the portrait cut-out on its own
for f in $W/still/plate--*; do k=${f:t:r}; plate ${k#plate--} $f; done
for f in $W/cut/star--* $W/cut/dir--*; do k=${f:t:r}; port $k $f; done

# Logos
for f in $W/logo/*.png; do logo ${f:t:r} $f; done
du -sh $O/p $O/c $O/l
