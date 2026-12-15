#!/bin/bash
# run2.sh NAME TODAYPX TODAYSS "-DT_..." y m d
set -e; cd /root/w/tool; S=/root/w/src/EpaperMonthDayClock_v1.5
N=$1; mkdir -p v/$N
TODAYPX=$2 TODAYSS=$3 python3 gen.py $S/EpaperMonthDayClock/BigDigits.h v/$N/SquareFonts.h
sed 's/#include "face_square.h"/#include "face_today.h"/' $S/tools/preview_square/main.cpp > main2.cpp
g++ -std=gnu++17 -w -O1 -DARDUINO=100 $4 -Iv/$N -I$S/tools/preview_square/stub -I/root/w/gfx/src -I. -I$S/EpaperMonthDayClock main2.cpp /root/w/gfx/src/Adafruit_GFX.cpp -o v/$N/prev
v/$N/prev ${5:-2026} ${6:-12} ${7:-7} v/$N/out.ppm rtc
python3 -c "from PIL import Image;Image.open('v/$N/out.ppm').save('v/$N/$N.png')"
