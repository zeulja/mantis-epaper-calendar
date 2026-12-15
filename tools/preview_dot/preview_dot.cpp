// PC 미리보기: 펌웨어의 face_dot.h 를 그대로 컴파일해서 PPM 으로 출력 (글꼴은 GFX 기본 5x7 근사)
// 빌드: g++ -std=c++17 -I EpaperMonthDayClock -I tools/preview_dot tools/preview_dot/preview_dot.cpp -o preview_dot
// 사용: ./preview_dot 2026-11-21 out.ppm   |  ./preview_dot busy busy.ppm  |  ./preview_dot 2026-11-21 out.ppm fail
#include "stub.h"
#define MONTH_HAND_SMOOTH 0
#include "holidays_kr.h"
static time_t lastSyncEpoch = 0;   // main()에서 2026-11-16 12:00 KST 로 설정 (미리보기용)
static const char* MONTH_NAMES[12]={"JANUARY","FEBRUARY","MARCH","APRIL","MAY","JUNE","JULY","AUGUST","SEPTEMBER","OCTOBER","NOVEMBER","DECEMBER"};
static const char* WEEKDAY_NAMES[7]={"SUNDAY","MONDAY","TUESDAY","WEDNESDAY","THURSDAY","FRIDAY","SATURDAY"};
static int daysInMonth(int y,int m){ static const int d[]={31,28,31,30,31,30,31,31,30,31,30,31}; return m==2&&((y%4==0&&y%100)||y%400==0)?29:d[m-1]; }
static int holidayIndex(int y,int m,int d){ uint32_t k=y*10000+m*100+d; for(auto&h:HOLIDAYS) if(h.ymd==k) return h.name; return -1; }
static const char* holidayName(int i){ return HOLIDAY_NAMES[i]; }
static bool isRedDay(int y,int m,int d,int wd){ return wd==0||wd==6||holidayIndex(y,m,d)>=0; }
#include "face_dot.h"
int main(int argc,char**argv){
  int y,m,d; sscanf(argv[1],"%d-%d-%d",&y,&m,&d); bool ok=argc<4||argv[3][0]!='f';
  struct tm t={}; t.tm_year=y-1900;t.tm_mon=m-1;t.tm_mday=d;t.tm_hour=12; setenv("TZ","KST-9",1); tzset(); mktime(&t);
  { struct tm s={}; s.tm_year=126; s.tm_mon=10; s.tm_mday=16; s.tm_hour=12; lastSyncEpoch=mktime(&s); }
  memset(display.px,0,sizeof display.px);
  if(!strcmp(argv[1],"busy")) dotface::drawBusy(); else dotface::drawAll(t,ok);
  FILE*f=fopen(argv[2],"wb"); fprintf(f,"P6 800 480 255\n");
  for(int j=0;j<480;j++)for(int i=0;i<800;i++){uint8_t v=display.px[j][i]; unsigned char c[3]={255,255,255}; if(v==1)c[0]=c[1]=c[2]=0; if(v==2){c[0]=200;c[1]=20;c[2]=20;} fwrite(c,1,3,f);} fclose(f);
}
