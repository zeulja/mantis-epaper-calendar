#pragma once
#include <cstdint>
#include <cstring>
#include <cstdio>
#include <cstdlib>
#include <cmath>
#include <ctime>
#include <algorithm>
#define LOG(...) printf(__VA_ARGS__)
#include "font.inc"
class Adafruit_GFX {
 public:
  int16_t _w,_h;
  Adafruit_GFX(int16_t w,int16_t h):_w(w),_h(h){}
  virtual ~Adafruit_GFX(){}
  virtual void drawPixel(int16_t x,int16_t y,uint16_t c)=0;
  void writeFastHLine(int16_t x,int16_t y,int16_t w,uint16_t c){ for(int i=0;i<w;i++) drawPixel(x+i,y,c); }
  void fillRect(int16_t x,int16_t y,int16_t w,int16_t h,uint16_t c){ for(int j=0;j<h;j++) writeFastHLine(x,y+j,w,c); }
  void drawChar(int16_t x,int16_t y,unsigned char ch,uint16_t c,uint16_t bg,uint8_t s){
    if(ch<32||ch>126) return; const unsigned char* g=FONT57[ch-32];
    for(int r=0;r<7;r++) for(int k=0;k<5;k++) if(g[r]&(16>>k)) fillRect(x+k*s,y+r*s,s,s,c);
  }
  // Adafruit GFX fillTriangle (same algorithm)
  void fillTriangle(int16_t x0,int16_t y0,int16_t x1,int16_t y1,int16_t x2,int16_t y2,uint16_t color){
    int16_t a,b,y,last;
    if(y0>y1){std::swap(y0,y1);std::swap(x0,x1);}
    if(y1>y2){std::swap(y2,y1);std::swap(x2,x1);}
    if(y0>y1){std::swap(y0,y1);std::swap(x0,x1);}
    if(y0==y2){a=b=x0; if(x1<a)a=x1; else if(x1>b)b=x1; if(x2<a)a=x2; else if(x2>b)b=x2; writeFastHLine(a,y0,b-a+1,color); return;}
    int16_t dx01=x1-x0,dy01=y1-y0,dx02=x2-x0,dy02=y2-y0,dx12=x2-x1,dy12=y2-y1;
    int32_t sa=0,sb=0;
    if(y1==y2) last=y1; else last=y1-1;
    for(y=y0;y<=last;y++){a=x0+sa/dy01;b=x0+sb/dy02;sa+=dx01;sb+=dx02; if(a>b)std::swap(a,b); writeFastHLine(a,y,b-a+1,color);}
    sa=(int32_t)dx12*(y-y1); sb=(int32_t)dx02*(y-y0);
    for(;y<=y2;y++){a=x1+sa/dy12;b=x0+sb/dy02;sa+=dx12;sb+=dx02; if(a>b)std::swap(a,b); writeFastHLine(a,y,b-a+1,color);}
  }
};
static const uint16_t C_BLACK=1,C_WHITE=0,C_RED=2;
struct FakeDisplay { uint8_t px[480][800]; void fillRect(int x,int y,int w,int h,uint16_t c){ for(int j=y;j<y+h;j++)for(int i=x;i<x+w;i++) if(i>=0&&i<800&&j>=0&&j<480) px[j][i]=c; } } display;
