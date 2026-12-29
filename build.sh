#!/bin/bash
# Renders the whole video: ./build.sh NAME  ->  out/NAME.mp4
set -e
python3 -c "import skia,scipy" 2>/dev/null || pip install --break-system-packages -q skia-python scipy numpy
mkdir -p out; python3 music.py
N=$(python3 -c "from chart import *;print(int(DUR*30))"); H=$((N/2))
python3 draw.py 0 $H a.mp4 & P=$!
python3 draw.py $H $N b.mp4; wait $P
printf "file a.mp4\nfile b.mp4\n" > l.txt
ffmpeg -v error -y -f concat -i l.txt -i music.wav -map 0:v -map 1:a -c:v libx264 -crf 24 -preset veryfast -pix_fmt yuv420p -af volume=-3dB -c:a aac -b:a 192k -shortest -movflags +faststart "out/$1.mp4"
rm -f a.mp4 b.mp4 l.txt music.wav
