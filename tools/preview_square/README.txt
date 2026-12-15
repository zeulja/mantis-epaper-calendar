PC 미리보기 (CAL_STYLE 2 사각 다이얼)
- face_square.h 와 drawSidePanel 을 그대로 컴파일해서 800x480 PPM 이미지를 만든다 (패널 없이 화면 확인용).
- 필요: g++, Adafruit-GFX-Library 소스(src 폴더), python3
  1) python3 extract.py ../../EpaperMonthDayClock/EpaperMonthDayClock.ino > extracted.inc
  2) g++ -std=gnu++17 -w -DARDUINO=100 -Istub -I<GFX>/src -I../../EpaperMonthDayClock -I. main.cpp <GFX>/src/Adafruit_GFX.cpp -o prev
  3) ./prev 2026 12 6 out.ppm [ntp|rtc|phone|fail]   (마지막 값: 오른쪽 아래 상태 줄 모드, v1.4)
