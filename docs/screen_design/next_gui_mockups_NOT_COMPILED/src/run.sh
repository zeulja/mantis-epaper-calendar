#!/bin/bash
# run.sh NAME DAYPX DAYSS DAYRING "-DV_..." y m d
set -e; cd /root/w/tool; S=/root/w/src/EpaperMonthDayClock_v1.5
N=$1; mkdir -p v/$N
DAYPX=$2 DAYSS=$3 DAYRING=$4 python3 gen.py $S/EpaperMonthDayClock/BigDigits.h v/$N/SquareFonts.h
g++ -std=gnu++17 -w -O1 -DARDUINO=100 $5 -Iv/$N -I$S/tools/preview_square/stub -I/root/w/gfx/src -I. -I$S/EpaperMonthDayClock main.cpp /root/w/gfx/src/Adafruit_GFX.cpp -o v/$N/prev
v/$N/prev ${6:-2026} ${7:-12} ${8:-7} v/$N/out.ppm rtc
python3 -c "from PIL import Image;Image.open('v/$N/out.ppm').save('v/$N/$N.png')"
