#!/bin/sh
# produce.sh <project> <output name> '<mix json>'  : events, readcheck, mix, render, master, srt, poster
set -e
P=/home/claude/$1; NAME=$2; CFG=$3
export LIB=/root/lemo-opuscar; cd $LIB
node core/render/events.mjs $P --size 1080x1920 --out $P/out/events.json > /dev/null 2>&1
node core/render/readcheck.mjs $P --size 1080x1920 > $P/out/readcheck.txt 2>&1 || true
grep "^BAD" $P/out/readcheck.txt || echo "readcheck ok"
.venv/bin/python /home/claude/stops-mix.py $P "$CFG"
node core/render/video.mjs $P --size 1080x1920 --fps 24 --workers 2 --out $P/out/video.mp4 2>&1 | tail -1
cd $P && sh master.sh out/video.mp4 out/mix.wav $NAME.mp4
/root/lemo-opuscar/.venv/bin/python /root/lemo-opuscar/core/render/srt.py out/cues.json subtitles_en.srt | tail -1
D=$(ffprobe -v error -show_entries format=duration -of csv=p=0 $NAME.mp4)
mkdir -p review; rm -f review/*.jpg
for f in 0.08 0.2 0.32 0.44 0.56 0.68 0.8 0.92; do T=$(python3 -c "print(round($D*$f,2))"); ffmpeg -v error -y -ss $T -i $NAME.mp4 -frames:v 1 -q:v 3 review/r_$T.jpg; done
/root/lemo-opuscar/.venv/bin/python /root/lemo-opuscar/core/render/sheet.py review/sheet.jpg $(ls review/r_*.jpg | sort -t_ -k2 -n) --cols 8 --w 220 | tail -1
ffmpeg -v error -y -ss $(python3 -c "print(round($D*0.5,2))") -i $NAME.mp4 -frames:v 1 -q:v 2 poster.jpg
