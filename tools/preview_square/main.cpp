#include <Arduino.h>
#include <string.h>
#include "Adafruit_GFX.h"
#include "Fonts/FreeSans9pt7b.h"
#include "Fonts/FreeSansBold9pt7b.h"
#include "Fonts/FreeSansBold12pt7b.h"
#include "Fonts/FreeSansBold18pt7b.h"
#include "Fonts/FreeSansBold24pt7b.h"
#define GxEPD_BLACK 0x0000
#define GxEPD_WHITE 0xFFFF
#define GxEPD_RED   0xF800
class Disp : public Adafruit_GFX { public: uint8_t buf[800*480]; Disp():Adafruit_GFX(800,480){memset(buf,0,sizeof buf);}
  void drawPixel(int16_t x,int16_t y,uint16_t c) override { if(x<0||y<0||x>=800||y>=480)return; buf[y*800+x]= c==GxEPD_BLACK?1:(c==GxEPD_RED?2:0);} };
Disp display;
static const uint16_t C_BLACK = GxEPD_BLACK, C_WHITE = GxEPD_WHITE, C_RED = GxEPD_RED;
#include "config.h"
#include "BigDigits.h"
#include "holidays_kr.h"
#include "logo_mantis.h"
#include "SquareFonts.h"
#define LOG(...)
#define HOLIDAY_GENERIC 100
static int holidaySrvLookup(int, int, int) { return -1; }
time_t lastSyncEpoch; double clockRatio = 1.001840; uint16_t syncFailCount = 0;
uint8_t lastSetSrc = 0; bool g_extRtcValid = false;   // v1.4
#include "extracted.inc"
#include "face_square.h"
int main(int argc, char** argv) {
  int y=atoi(argv[1]), m=atoi(argv[2]), d=atoi(argv[3]);
  struct tm t{}; t.tm_year=y-1900; t.tm_mon=m-1; t.tm_mday=d; t.tm_hour=12; mktime(&t);
  struct tm ls{}; ls.tm_year=126; ls.tm_mon=10; ls.tm_mday=16; ls.tm_hour=12; lastSyncEpoch=mktime(&ls);
  // argv[5] (선택): 상태 줄 모드 ntp | rtc | phone | fail
  const char* mode = argc > 5 ? argv[5] : "ntp";
  bool ok = true;
  if (!strcmp(mode, "rtc"))   g_extRtcValid = true;
  if (!strcmp(mode, "phone")) { lastSetSrc = 1; g_extRtcValid = true; }
  if (!strcmp(mode, "fail"))  { ok = false; syncFailCount = 2; g_extRtcValid = true; }
  sqface::drawFace(t); drawSidePanel(t, ok);
  FILE* f=fopen(argv[4],"wb"); fprintf(f,"P6\n800 480\n255\n");
  for(int i=0;i<800*480;i++){ uint8_t v=display.buf[i]; unsigned char px[3]={255,255,255}; if(v==1){px[0]=px[1]=px[2]=0;} if(v==2){px[0]=200;px[1]=20;px[2]=20;} fwrite(px,1,3,f);} fclose(f);
}
