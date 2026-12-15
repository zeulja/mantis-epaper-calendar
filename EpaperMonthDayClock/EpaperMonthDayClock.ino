// SPDX-License-Identifier: GPL-3.0-or-later
// Copyright (c) 2026 MANTIS — MANTIS e-Paper Calendar

/*
 * ESP32-C3 SuperMini + Waveshare 7.5" e-Paper HAT (B) (검정/흰색/빨강)
 * "월침 · 일침" 아날로그 캘린더
 *
 *  - 시침 → 월침 (12칸)   분침 → 일침 (31칸), 바늘은 모두 검정
 *  - 다이얼: 바깥 트랙 = 일 눈금, 그 안쪽 = 월 숫자
 *  - 토·일·공휴일(음력·대체공휴일 포함, holidays_kr.h) 빨강
 *  - 평소에는 deep sleep
 *  - 매일 00:00:30 에 깨어나 화면 갱신 후 다시 deep sleep
 *  - 1주일에 한 번 Wi-Fi + NTP 로 시간을 받아 내부 RTC 보정
 *    + RTC 오차율(ppm)을 학습해서 다음 1주일 동안 수면 시간/시각을 자동 보정
 *  v1.4
 *  - 외부 RTC DS3231(ZS-042) 지원: 깨어날 때 읽고, NTP·휴대폰으로 시간을 받으면 기록 (없으면 기존 방식)
 *  - Wi-Fi 없이도: 설정 페이지(QR)에서 휴대폰의 현재 시각·시간대를 받아 시계를 맞춤
 *  - USB 호스트에 연결된 동안은 deep sleep 하지 않음, 빼면 원래대로 잠듦
 *  - 사각 다이얼: 이번 달이 아닌 월 숫자는 외곽선만
 *  v1.5
 *  - 사각 다이얼: 이번 달이 아닌 월 숫자는 10% 작게, 25% 옅은 회색 점 (엇갈린 디더링, 시안 L2, MONTH_OUTLINE_OTHERS 3)
 *
 * 필요 라이브러리: GxEPD2 (ZinggJM), Adafruit GFX Library
 * 보드: ESP32C3 Dev Module (Arduino-ESP32 2.x / 3.x), USB CDC On Boot: Enabled
 */
#include <Arduino.h>
#include <WiFi.h>
#include <SPI.h>
#include <time.h>
#include <sys/time.h>
#include "esp_sleep.h"
#include "esp_sntp.h"
#include "esp_timer.h"
#include "driver/gpio.h"

#include <GxEPD2_3C.h>
#include <Fonts/FreeSans9pt7b.h>
#include <Fonts/FreeSansBold9pt7b.h>
#include <Fonts/FreeSansBold12pt7b.h>
#include <Fonts/FreeSansBold18pt7b.h>
#include <Fonts/FreeSansBold24pt7b.h>

#include "config.h"
#if OFFLINE_TEST
#include "test_time.h"   // TEST_EPOCH_UTC: 빌드 직전에 PC 시각으로 생성
#endif
#if BIG_DATE_HIRES
#include "BigDigits.h"   // 큰 날짜용 고해상도 숫자 글꼴 (tools/make_big_digits.ps1 로 생성)
#endif
#include "holidays_kr.h"
#include "logo_mantis.h"
#include "FreeSans14pt_digits.h"   // 월 숫자용 (18pt 의 80%)
#if CAL_STYLE == 2
#include "SquareFonts.h"   // 사각 다이얼 + 오른쪽 패널(요일 확대, 토요일 외곽선 큰 날짜)용 글꼴
#endif

#if DEBUG_SERIAL
  #define LOG(...)  Serial.printf(__VA_ARGS__)
#else
  #define LOG(...)
#endif

#include "wifi_config.h"      // Wi-Fi/API 키 저장값 (NVS)
#include "holiday_server.h"   // 서버 공휴일 (LOG 매크로 이후에 포함)
#include "ext_rtc.h"          // v1.4: 외부 RTC DS3231 (VCC = GPIO0, SDA 20, SCL 21)
#if USB_STAY_AWAKE
#include "HWCDC.h"            // HWCDC::isPlugged() — USB 호스트 연결 확인
#endif
#include <WiFiManager.h>
#include "ricmoo_qrcode.h"  // ESP32 core qrcode.h 와 이름이 겹쳐 사본 사용

// ------------------------------------------------------------
// 디스플레이 (전체 프레임 버퍼: 800x480 → 흑/적 각 48KB)
// ------------------------------------------------------------
#if EPD_PANEL_V2
GxEPD2_3C<GxEPD2_750c_Z08, GxEPD2_750c_Z08::HEIGHT> display(
    GxEPD2_750c_Z08(PIN_EPD_CS, PIN_EPD_DC, PIN_EPD_RST, PIN_EPD_BUSY));
#else
GxEPD2_3C<GxEPD2_750c, GxEPD2_750c::HEIGHT> display(
    GxEPD2_750c(PIN_EPD_CS, PIN_EPD_DC, PIN_EPD_RST, PIN_EPD_BUSY));
#endif

static const uint16_t C_BLACK = GxEPD_BLACK;
static const uint16_t C_WHITE = GxEPD_WHITE;
static const uint16_t C_RED   = GxEPD_RED;

// ------------------------------------------------------------
// deep sleep 중에도 유지되는 RTC 메모리 변수
// ------------------------------------------------------------
#define RTC_MAGIC 0xCA1E0D05u
RTC_DATA_ATTR uint32_t rtcMagic       = 0;
RTC_DATA_ATTR time_t   lastSyncEpoch  = 0;    // 마지막 NTP 성공 시각 (실시간)
RTC_DATA_ATTR double   clockRatio     = 1.0;  // 실제경과 / RTC경과 (학습값)
RTC_DATA_ATTR int64_t  plannedSleepUs = 0;    // 직전 deep sleep 타이머 값
RTC_DATA_ATTR int64_t  sleepStartUs   = 0;    // 잠들기 직전 시스템 시각 (버튼 기상 보정용)
RTC_DATA_ATTR int32_t  lastDrawnYmd   = 0;    // 마지막으로 그린 날짜 YYYYMMDD
RTC_DATA_ATTR uint16_t syncFailCount  = 0;
RTC_DATA_ATTR bool     errorShown     = false;
RTC_DATA_ATTR bool     lastDrawnSyncOk = true;  // 화면에 표시된 동기화 상태
RTC_DATA_ATTR uint8_t  lastSetSrc     = 0;      // v1.4: lastSyncEpoch 의 출처 0 = NTP, 1 = 휴대폰
RTC_DATA_ATTR bool     skipRatioLearn = false;  // v1.4: 마지막으로 맞춘 뒤 USB 로 깨어 있던 적 있음 → 오차율 학습 건너뜀

// SNTP 콜백에서 채우는 값
static volatile bool    ntpDone = false;
static volatile int64_t ntpTvUs = 0;      // NTP가 설정한 시각(us)
static volatile int64_t ntpAtTimerUs = 0; // 그때의 esp_timer 값

static const char* MONTH_NAMES[12] = {
  "JANUARY","FEBRUARY","MARCH","APRIL","MAY","JUNE",
  "JULY","AUGUST","SEPTEMBER","OCTOBER","NOVEMBER","DECEMBER"};
static const char* WEEKDAY_NAMES[7] = {
  "SUNDAY","MONDAY","TUESDAY","WEDNESDAY","THURSDAY","FRIDAY","SATURDAY"};

// ============================================================
// 시간 유틸
// ============================================================
static int64_t nowUs() {
  struct timeval tv; gettimeofday(&tv, nullptr);
  return (int64_t)tv.tv_sec * 1000000LL + tv.tv_usec;
}
static void setNowUs(int64_t us) {
  struct timeval tv;
  tv.tv_sec  = (time_t)(us / 1000000LL);
  tv.tv_usec = (suseconds_t)(us % 1000000LL);
  settimeofday(&tv, nullptr);
}
static bool timeLooksValid(time_t t) { return t > 1704067200; } // 2024-01-01 이후

static int daysInMonth(int year, int month /*1..12*/) {
  static const uint8_t d[12] = {31,28,31,30,31,30,31,31,30,31,30,31};
  if (month == 2) {
    bool leap = (year % 4 == 0 && year % 100 != 0) || (year % 400 == 0);
    return leap ? 29 : 28;
  }
  return d[month - 1];
}

// deep sleep 동안 RTC 저속클럭 오차를 학습된 비율로 보정
static void applySleepDriftCorrection() {
  // 타이머든 버튼이든, 잠들어 있던 시간(RTC 기준)에 학습된 오차율을 적용
  if (sleepStartUs <= 0) return;
  esp_sleep_wakeup_cause_t cause = esp_sleep_get_wakeup_cause();
  if (cause == ESP_SLEEP_WAKEUP_TIMER || cause == ESP_SLEEP_WAKEUP_GPIO) {
    int64_t slept = nowUs() - sleepStartUs;
    if (slept > 0) {
      int64_t corr = (int64_t)((clockRatio - 1.0) * (double)slept);
      if (corr != 0) setNowUs(nowUs() + corr);
      LOG("[RTC] slept %lld s, drift correction %+lld ms (ratio %.6f)\n",
          (long long)(slept / 1000000LL), (long long)(corr / 1000), clockRatio);
    }
  }
  sleepStartUs = 0;
  plannedSleepUs = 0;
}

// ============================================================
// Wi-Fi + NTP 동기화 (RTC 오차율 학습 포함)
// ============================================================
static void onNtpSync(struct timeval* tv) {
  ntpTvUs      = (int64_t)tv->tv_sec * 1000000LL + tv->tv_usec;
  ntpAtTimerUs = esp_timer_get_time();
  ntpDone      = true;
}

static void learnClockRatio(int64_t realAtT0Us, int64_t sysBeforeUs);

static bool syncTimeWithNtp() {
  // 동기화 직전의 "RTC가 믿고 있는 시각"과 고정밀 타이머 기준점
  const int64_t sysBeforeUs = nowUs();
  const int64_t t0          = esp_timer_get_time();

  LOG("[WiFi] connecting to %s\n", g_wifiSsid.c_str());
  WiFi.persistent(false);              // 매번 Flash에 쓰지 않도록
  WiFi.mode(WIFI_STA);
  WiFi.setTxPower(WIFI_POWER_8_5dBm);   // C3 SuperMini 안테나 이슈 완화 + 피크전류 감소
  WiFi.begin(g_wifiSsid.c_str(), g_wifiPass.c_str());
  uint32_t start = millis();
  while (WiFi.status() != WL_CONNECTED && millis() - start < WIFI_TIMEOUT_MS) delay(100);

  bool ok = false;
  if (WiFi.status() == WL_CONNECTED) {
    LOG("[WiFi] connected, IP %s\n", WiFi.localIP().toString().c_str());
    ntpDone = false;
    sntp_set_time_sync_notification_cb(onNtpSync);
    configTzTime(cfgTz(), NTP_SERVER_1, NTP_SERVER_2, NTP_SERVER_3);
    start = millis();
    while (!ntpDone && millis() - start < NTP_TIMEOUT_MS) delay(50);
    ok = ntpDone;
#if ESP_ARDUINO_VERSION_MAJOR >= 3
    esp_sntp_stop();
#else
    sntp_stop();
#endif
  } else {
    LOG("[WiFi] connect failed\n");
  }
  // 시간 동기화 성공 + Wi-Fi 연결 중 → 한 달에 한 번 서버 공휴일 갱신
  if (ok) {
    time_t nowT = time(nullptr);
    struct tm nt; localtime_r(&nowT, &nt);
    holidaySrvFetchIfDue(nt);
  }
  WiFi.disconnect(true);
  WiFi.mode(WIFI_OFF);

  if (!ok) { LOG("[NTP] failed\n"); return false; }
  LOG("[NTP] synced\n");

  // t0 시점의 실제 시각 = NTP시각 - (NTP 수신까지 흐른 시간)
  const int64_t realAtT0Us = ntpTvUs - (ntpAtTimerUs - t0);
  learnClockRatio(realAtT0Us, sysBeforeUs);
  lastSyncEpoch = time(nullptr);
  lastSetSrc = 0;
  extRtcWrite(lastSyncEpoch);                          // v1.4: DS3231 에도 기록 (없으면 무시)
  return true;
}

// 실제 시각(realUs)과 그때 시스템이 믿던 시각(sysUs)으로 내부 RTC 오차율 학습 (NTP·휴대폰 공용)
static void learnClockRatio(int64_t realAtT0Us, int64_t sysBeforeUs) {
  const double errSec = (double)(realAtT0Us - sysBeforeUs) / 1e6;   // +면 RTC가 늦었음
  LOG("[TIME] corrected by %.2f s\n", errSec);
  // 이전 동기화 이후 경과로 오차율 학습 (USB 로 깨어 있던 기간이 섞였으면 건너뜀)
  if (!skipRatioLearn && lastSyncEpoch > 0 && timeLooksValid((time_t)(sysBeforeUs / 1000000LL))) {
    const double L = (double)realAtT0Us / 1e6 - (double)lastSyncEpoch; // 실제 경과
    const double S = L - errSec;                                          // 시스템이 센 경과
    if (L > 20 * 3600 && S > 0 && fabs(errSec) < 0.1 * L) {
      double r = clockRatio * (L / S);
      if (r < 0.90) r = 0.90;
      if (r > 1.10) r = 1.10;
      LOG("[RTC] err %.1f s over %.1f h → ratio %.6f → %.6f (%.0f ppm)\n",
          errSec, L / 3600.0, clockRatio, r, (r - 1.0) * 1e6);
      clockRatio = r;
    }
  }
  skipRatioLearn = false;
}

// ============================================================
// 공휴일 / 빨간 날
// ============================================================
// 반환: 공휴일 이름 인덱스, 공휴일 아니면 -1
static int holidayIndexBuiltin(int y, int m, int d) {
  uint32_t ymd = (uint32_t)(y * 10000 + m * 100 + d);
  if (y >= HOLIDAY_TABLE_FIRST_YEAR && y <= HOLIDAY_TABLE_LAST_YEAR) {
    size_t lo = 0, hi = HOLIDAY_COUNT;
    while (lo < hi) {
      size_t mid = (lo + hi) / 2;
      if (HOLIDAYS[mid].ymd < ymd) lo = mid + 1; else hi = mid;
    }
    return (lo < HOLIDAY_COUNT && HOLIDAYS[lo].ymd == ymd) ? HOLIDAYS[lo].name : -1;
  }
  // 표 범위 밖: 양력 고정 공휴일만
  static const uint16_t FIXED[] = {101, 301, 505, 606, 815, 1003, 1009, 1225};
  static const uint8_t  NAME[]  = {0, 2, 3, 5, 6, 8, 9, 10};
  for (size_t i = 0; i < sizeof(FIXED) / sizeof(FIXED[0]); i++)
    if (FIXED[i] == m * 100 + d) return NAME[i];
  return -1;
}

#define HOLIDAY_GENERIC 100   // 서버에만 있는 공휴일(임시공휴일 등)

// 서버 데이터가 있는 연도는 서버 우선, 없으면 내장 표
static int holidayIndex(int y, int m, int d) {
  int srv = holidaySrvLookup(y, m, d);
  if (srv < 0) return holidayIndexBuiltin(y, m, d);
  if (srv == 0) return -1;
  int b = holidayIndexBuiltin(y, m, d);
  return b >= 0 ? b : HOLIDAY_GENERIC;
}

static const char* holidayName(int idx) {
  return idx == HOLIDAY_GENERIC ? "PUBLIC HOLIDAY" : HOLIDAY_NAMES[idx];
}

// 토요일·일요일·공휴일이면 빨강
static bool isRedDay(int y, int m, int d, int wday) {
  return wday == 0 || wday == 6 || holidayIndex(y, m, d) >= 0;
}

// ============================================================
// 그리기 유틸
// ============================================================
static inline float deg2rad(float d) { return d * (float)M_PI / 180.0f; }

static void polar(int cx, int cy, float r, float deg, int& x, int& y) {
  float a = deg2rad(deg);
  x = cx + (int)lroundf(r * sinf(a));
  y = cy - (int)lroundf(r * cosf(a));
}

static void drawCentered(const char* s, int x, int yCenter, const GFXfont* f,
                         uint16_t color, uint8_t size = 1) {
  display.setFont(f);
  display.setTextSize(size);
  display.setTextColor(color);
  int16_t x1, y1; uint16_t w, h;
  display.getTextBounds(s, 0, 0, &x1, &y1, &w, &h);
  display.setCursor(x - (int)w / 2 - x1, yCenter - (int)h / 2 - y1);
  display.print(s);
  display.setTextSize(1);
}

static void thickLine(int x0, int y0, int x1, int y1, int t, uint16_t c) {
  // 짧은 눈금용: 선분 양옆으로 평행선 겹쳐 그리기
  float dx = x1 - x0, dy = y1 - y0, len = sqrtf(dx * dx + dy * dy);
  if (len < 1) return;
  float nx = -dy / len, ny = dx / len;
  for (int i = 0; i < t; i++) {
    float o = i - (t - 1) / 2.0f;
    display.drawLine(x0 + lroundf(nx * o), y0 + lroundf(ny * o),
                     x1 + lroundf(nx * o), y1 + lroundf(ny * o), c);
  }
}

// 고리 모양 부채꼴(rIn~rOut, deg0~deg1) 채우기
static void fillArcSegment(int cx, int cy, int rIn, int rOut, float deg0, float deg1, uint16_t c) {
  const float step = 0.5f;
  for (float a = deg0; a < deg1; a += step) {
    float a2 = fminf(a + step, deg1);
    int x0, y0, x1, y1, x2, y2, x3, y3;
    polar(cx, cy, rIn,  a,  x0, y0);
    polar(cx, cy, rOut, a,  x1, y1);
    polar(cx, cy, rOut, a2, x2, y2);
    polar(cx, cy, rIn,  a2, x3, y3);
    display.fillTriangle(x0, y0, x1, y1, x2, y2, c);
    display.fillTriangle(x0, y0, x2, y2, x3, y3, c);
  }
}

// 가운데에서 tip 방향으로 뾰족해지는 바늘 (꼬리 포함)
static void drawHand(int cx, int cy, float deg, int len, int tail, int halfW, uint16_t c) {
  int tx, ty, bx, by, lx, ly, rx, ry;
  polar(cx, cy, len,  deg, tx, ty);           // 끝
  polar(cx, cy, tail, deg + 180, bx, by);     // 꼬리
  polar(cx, cy, halfW, deg - 90, lx, ly);     // 왼쪽 어깨
  polar(cx, cy, halfW, deg + 90, rx, ry);     // 오른쪽 어깨
  display.fillTriangle(tx, ty, lx, ly, rx, ry, c);
  display.fillTriangle(bx, by, lx, ly, rx, ry, c);
}

// ============================================================
// 캘린더 화면
// ============================================================
static void drawFace(const struct tm& t) {
  // 다이얼 (바깥 → 안쪽): 일 칸 링(31칸, 숫자 포함) → 큰 월 숫자(12칸)
  // 오늘 날짜 칸은 월 숫자처럼 반전: 검정 바탕 + 흰 숫자 (토·일·공휴일이면 빨강 바탕)
  const int CX = 240, CY = 240, R = 230;
  const int R_TRACK = R - 28;              // 일 칸 링 안쪽 경계
  const int R_DAYN  = (R + R_TRACK) / 2;   // 일 숫자 중심 반지름
  const int R_MONTH = R - 64;              // 월 숫자 중심 반지름
  const float STEP  = 360.0f / 31.0f;
  const int year  = t.tm_year + 1900;
  const int month = t.tm_mon + 1;
  const int mday  = t.tm_mday;
  const int dim   = daysInMonth(year, month);

  // ---- 일 칸 링 ----
  for (int d = 1; d <= 31; d++) {
    float a = d * STEP;
    int nx, ny;
    polar(CX, CY, R_DAYN, a, nx, ny);
    if (d > dim) {
      if (d == 31) {   // 12시 위(31일) 칸이 비는 달: MANTIS 원형 심볼
        display.drawBitmap(nx - LOGO_ICON_W / 2, ny - LOGO_ICON_H / 2, LOGO_ICON,
                           LOGO_ICON_W, LOGO_ICON_H, C_BLACK);
      } else {         // 그 밖의 빈 날짜(2월 29·30일 등): 작은 빈 점
        display.drawCircle(nx, ny, 3, C_BLACK);
      }
      continue;
    }
    int wd = ((t.tm_wday - (mday - d)) % 7 + 7) % 7;
    bool red = isRedDay(year, month, d, wd);
    char buf[3]; snprintf(buf, sizeof buf, "%d", d);
    if (d == mday) {
      fillArcSegment(CX, CY, R_TRACK, R, a - STEP / 2, a + STEP / 2, red ? C_RED : C_BLACK);
      drawCentered(buf, nx, ny, &FreeSansBold9pt7b, C_WHITE);
    } else {
      drawCentered(buf, nx, ny, &FreeSans9pt7b, red ? C_RED : C_BLACK);
    }
  }
  // 칸 구분선 + 테두리 (모두 검정)
  for (int d = 0; d < 31; d++) {
    int x0, y0, x1, y1;
    float a = (d + 0.5f) * STEP;
    polar(CX, CY, R_TRACK, a, x0, y0);
    polar(CX, CY, R,       a, x1, y1);
    display.drawLine(x0, y0, x1, y1, C_BLACK);
  }
  for (int i = 0; i < 2; i++) display.drawCircle(CX, CY, R - i, C_BLACK);
  display.drawCircle(CX, CY, R_TRACK, C_BLACK);

  // ---- 월 숫자 (12칸) ----
  for (int m = 1; m <= 12; m++) {
    int px, py;
    polar(CX, CY, R_MONTH, m * 30.0f, px, py);
    char buf[3]; snprintf(buf, sizeof buf, "%d", m);
#if MONTH_INVERT_CURRENT
    if (m == month) {   // 이번 달 반전 (검정 원 + 흰 숫자)
      display.fillCircle(px, py, 20, C_BLACK);
      drawCentered(buf, px, py, &FreeSans14pt_digits, C_WHITE);
      continue;
    }
#endif
    drawCentered(buf, px, py, &FreeSans14pt_digits, C_BLACK);
  }

  // ---- 바늘 (모두 검정) ----
#if MONTH_HAND_SMOOTH
  float monthDeg = (month + (mday - 1) / (float)dim) * 30.0f;
#else
  float monthDeg = month * 30.0f;
#endif
  float dayDeg = mday * STEP;

  drawHand(CX, CY, monthDeg, R_MONTH - 25, 20, 8, C_BLACK);  // 월침: 짧고 굵게 → 월 숫자
  drawHand(CX, CY, dayDeg,   R_TRACK - 3,  20, 8, C_BLACK);  // 일침: 월침과 같은 폭, 길게 → 일 칸 링 바로 앞
  display.fillCircle(CX, CY, 9, C_BLACK);
  display.fillCircle(CX, CY, 3, C_WHITE);
}

static void drawSidePanel(const struct tm& t, bool lastSyncOk) {
  const int X0 = 505, X1 = 790, XC = (X0 + X1) / 2;
  const int year  = t.tm_year + 1900;
  const int month = t.tm_mon + 1;
  const int mday  = t.tm_mday;
  const int hol   = holidayIndex(year, month, mday);
  const bool red  = isRedDay(year, month, mday, t.tm_wday);
  char buf[48];

  snprintf(buf, sizeof buf, "%d", year);
  drawCentered(buf, XC, 70, &FreeSansBold18pt7b, C_BLACK);
  drawCentered(MONTH_NAMES[month - 1], XC, 120, &FreeSansBold12pt7b, C_BLACK);
  display.fillRect(X0 + 40, 148, X1 - X0 - 80, 2, C_BLACK);

  snprintf(buf, sizeof buf, "%d", mday);
#if CAL_STYLE == 2 && BIG_DATE_HIRES
  if (t.tm_wday == 6 && hol < 0) {
    // 토요일(공휴일 아님): 속 빈 빨강 외곽선. 외곽선 글꼴을 빨강으로 그린 뒤 같은 자리에 원래 글꼴을 흰색으로
    int16_t bx1, by1; uint16_t bw, bh;
    display.setFont(&BigDigits); display.setTextSize(1);
    display.getTextBounds(buf, 0, 0, &bx1, &by1, &bw, &bh);
    const int cx = XC - (int)bw / 2 - bx1, cy = 235 - (int)bh / 2 - by1;
    display.setFont(&BigDigitsOutline); display.setTextColor(C_RED);   display.setCursor(cx, cy); display.print(buf);
    display.setFont(&BigDigits);        display.setTextColor(C_WHITE); display.setCursor(cx, cy); display.print(buf);
  } else {
    drawCentered(buf, XC, 235, &BigDigits, red ? C_RED : C_BLACK);
  }
#elif BIG_DATE_HIRES
  drawCentered(buf, XC, 235, &BigDigits, red ? C_RED : C_BLACK);
#else
  drawCentered(buf, XC, 235, &FreeSansBold24pt7b, red ? C_RED : C_BLACK, 3);
#endif

  display.fillRect(X0 + 40, 318, X1 - X0 - 80, 2, C_BLACK);
#if CAL_STYLE == 2
  drawCentered(WEEKDAY_NAMES[t.tm_wday], XC, 352, &SqWeekday, red ? C_RED : C_BLACK);   // 12pt 의 약 1.3배
#else
  drawCentered(WEEKDAY_NAMES[t.tm_wday], XC, 352, &FreeSansBold12pt7b, red ? C_RED : C_BLACK);
#endif
  if (hol >= 0) drawCentered(holidayName(hol), XC, 388, &FreeSansBold9pt7b, C_RED);

  // ---- 브랜드: 요일 아래 작게 ----
  // 한 줄: "Designed by" (기본 5x7 폰트) + 로고
  const char* cap = "Designed by";
  const int capW = 6 * (int)strlen(cap) - 1, gap = 5;
  const int brandX0 = XC - (capW + gap + LOGO_MANTIS_W) / 2;   // 아래 SYNC 줄도 이 x에서 시작
  {
    const int x0 = brandX0, yMid = 430;
    display.setFont(nullptr);
    display.setTextSize(1);
    display.setTextColor(C_BLACK);
    display.setCursor(x0, yMid - 4);
    display.print(cap);
    display.drawBitmap(x0 + capW + gap, yMid - LOGO_MANTIS_H / 2, LOGO_MANTIS,
                       LOGO_MANTIS_W, LOGO_MANTIS_H, C_BLACK);
  }

  // ---- 동기화 상태: "Designed by" 아래, 같은 시작점 ----
  display.setFont(nullptr);
  display.setTextSize(1);
  display.setTextColor(lastSyncOk ? C_BLACK : C_RED);
  struct tm ls; time_t lse = lastSyncEpoch; localtime_r(&lse, &ls);
#if OFFLINE_TEST
  if (true)
    snprintf(buf, sizeof buf, "TEST MODE (no Wi-Fi) set %02d/%02d", ls.tm_mon + 1, ls.tm_mday);
  else
#endif
  if (lastSyncOk && lastSyncEpoch == 0)                 // v1.4: DS3231 시각만 있음
    snprintf(buf, sizeof buf, "TIME from DS3231");
  else if (lastSyncOk && lastSetSrc == 1)               // v1.4: 휴대폰으로 맞춤
    snprintf(buf, sizeof buf, "TIME set by phone %02d/%02d%s",
             ls.tm_mon + 1, ls.tm_mday, g_extRtcValid ? "  DS3231" : "");
  else if (lastSyncOk && g_extRtcValid)
    snprintf(buf, sizeof buf, "SYNC on %02d/%02d  DS3231", ls.tm_mon + 1, ls.tm_mday);
  else if (lastSyncOk)
    snprintf(buf, sizeof buf, "SYNC on %02d/%02d  rtc %+.0fppm",
             ls.tm_mon + 1, ls.tm_mday, (clockRatio - 1.0) * 1e6);
  else
    snprintf(buf, sizeof buf, "SYNC FAILED x%u (last %02d/%02d)%s",
             syncFailCount, ls.tm_mon + 1, ls.tm_mday, g_extRtcValid ? " RTC" : "");
  display.setCursor(brandX0, 446);   // "Designed by" 와 같은 시작점
  display.print(buf);
  if (!lastSyncOk) {                  // 재설정 방법 안내
    display.setCursor(brandX0, 458);
    display.print("Hold button 3 s: Wi-Fi setup");
  }
}

// ============================================================
// 디스플레이 전원 / 초기화
// ============================================================
static void epdPower(bool on) {
#if PIN_EPD_PWR >= 0
  gpio_hold_dis((gpio_num_t)PIN_EPD_PWR);
  pinMode(PIN_EPD_PWR, OUTPUT);
  digitalWrite(PIN_EPD_PWR, on ? HIGH : LOW);
  if (on) delay(10);
#endif
}

static void epdBegin() {
  epdPower(true);
  SPI.begin(PIN_EPD_SCK, -1, PIN_EPD_MOSI, PIN_EPD_CS);
  display.epd2.selectSPI(SPI, SPISettings(4000000, MSBFIRST, SPI_MODE0));
  // Waveshare HAT은 리셋 펄스를 짧게(2ms) 주는 것이 권장됨
  display.init(DEBUG_SERIAL ? 115200 : 0, true, 2, false);
  display.setRotation(0);
}

static void epdEnd() {
  display.hibernate();   // 패널 deep sleep
  SPI.end();
  // HAT 전원을 끄기 전에 신호선을 high-Z(입력)로 풀어 둔다.
  // CS·RST 등이 HIGH로 남아 있으면 신호선을 통해 꺼진 HAT으로 전류가 새어 들어간다.
  const int sig[] = {PIN_EPD_SCK, PIN_EPD_MOSI, PIN_EPD_CS, PIN_EPD_DC, PIN_EPD_RST, PIN_EPD_BUSY};
  for (int p : sig) pinMode(p, INPUT);
  epdPower(false);
}

#if CAL_STYLE == 1
#include "face_dot.h"   // 도트 매트릭스 화면 (drawFace/drawSidePanel 대신)
#elif CAL_STYLE == 2
#include "face_square.h"   // 사각 다이얼 (왼쪽만 교체, 오른쪽은 drawSidePanel)
#endif

static void renderCalendar(const struct tm& t, bool lastSyncOk) {
  epdBegin();
  display.setFullWindow();
  display.firstPage();
  do {
    display.fillScreen(C_WHITE);
#if CAL_STYLE == 1
    if (!dotface::drawAll(t, lastSyncOk)) {   // 힙 부족 시 기존 스타일로
      drawFace(t);
      drawSidePanel(t, lastSyncOk);
    }
#elif CAL_STYLE == 2
    sqface::drawFace(t);
    drawSidePanel(t, lastSyncOk);
#else
    drawFace(t);
    drawSidePanel(t, lastSyncOk);
#endif
  } while (display.nextPage());
  epdEnd();
}

// 버튼으로 깨어났을 때 먼저 보여 주는 "업데이트 중" 화면 (3색 패널이라 전체 갱신 1회 추가)
static void renderBusy() {
#if CAL_STYLE == 1
  epdBegin();
  display.setFullWindow();
  display.firstPage();
  do {
    display.fillScreen(C_WHITE);
    dotface::drawBusy();
  } while (display.nextPage());
  epdEnd();
#else
  renderNotice("Updating...", "Syncing time over Wi-Fi.", "Please wait about 30 seconds.");
#endif
}

// 제목 + 안내 2줄 + 로고만 있는 단순 안내 화면
static void renderNotice(const char* title, const char* l1, const char* l2) {
  epdBegin();
  display.setFullWindow();
  display.firstPage();
  do {
    display.fillScreen(C_WHITE);
    const int XC = display.width() / 2;
    drawCentered(title, XC, 180, &FreeSansBold18pt7b, C_RED);
    drawCentered(l1, XC, 240, &FreeSansBold12pt7b, C_BLACK);
    drawCentered(l2, XC, 275, &FreeSansBold12pt7b, C_BLACK);
    display.drawBitmap(XC - LOGO_MANTIS_W / 2, display.height() - 40, LOGO_MANTIS,
                       LOGO_MANTIS_W, LOGO_MANTIS_H, C_BLACK);
  } while (display.nextPage());
  epdEnd();
}

// ============================================================
// Wi-Fi 설정 모드 (스마트폰 + QR 코드)
// ============================================================
static void drawQr(const char* text, int cx, int cy, int scale) {
  QRCode qr;
  uint8_t buf[qrcode_getBufferSize(4)];
  qrcode_initText(&qr, buf, 4, ECC_MEDIUM, text);     // 버전 4 = 33x33 모듈
  const int sz = qr.size * scale, x0 = cx - sz / 2, y0 = cy - sz / 2;
  display.fillRect(x0 - 4 * scale, y0 - 4 * scale, sz + 8 * scale, sz + 8 * scale, C_WHITE); // quiet zone
  for (uint8_t y = 0; y < qr.size; y++)
    for (uint8_t x = 0; x < qr.size; x++)
      if (qrcode_getModule(&qr, x, y)) display.fillRect(x0 + x * scale, y0 + y * scale, scale, scale, C_BLACK);
}

static void renderSetupScreen(const String& ap, const String& pw) {
  String qrText = "WIFI:T:WPA;S:" + ap + ";P:" + pw + ";;";   // 휴대폰 카메라용 Wi-Fi QR 형식
  epdBegin();
  display.setFullWindow();
  display.firstPage();
  do {
    display.fillScreen(C_WHITE);
    // 왼쪽: QR + 접속 정보
    drawQr(qrText.c_str(), 200, 205, 9);
    display.drawRect(32, 37, 336, 336, C_BLACK);
    drawCentered(ap.c_str(), 200, 410, &FreeSansBold12pt7b, C_BLACK);
    String pwLine = "PW  " + pw;
    drawCentered(pwLine.c_str(), 200, 444, &FreeSansBold12pt7b, C_BLACK);
    // 오른쪽: 안내문
    const int X = 410;
    display.setFont(&FreeSansBold18pt7b);
    display.setTextColor(C_RED);
    display.setCursor(X, 62);
    display.print("Wi-Fi Setup");

    static const char* const STEPS[4][2] = {
      {"Scan the QR code with your phone",   "camera to join the setup Wi-Fi."},
      {"The setup page opens and sets the",  "clock from your phone. (Or 192.168.4.1)"},
      {"Tap [Configure WiFi], pick your Wi-Fi,", "enter the password and tap [Save]."},
      {"No Wi-Fi? Tap [Exit] after the page", "shows \"Clock set\"."},
    };
    int y = 112;
    for (int i = 0; i < 4; i++) {
      char num[4]; snprintf(num, sizeof num, "%d.", i + 1);
      display.setFont(&FreeSansBold12pt7b);
      display.setTextColor(C_BLACK);
      display.setCursor(X, y);
      display.print(num);
      display.setFont(&FreeSans9pt7b);
      display.setCursor(X + 28, y - 2);
      display.print(STEPS[i][0]);
      if (STEPS[i][1][0]) {
        display.setCursor(X + 28, y + 20);
        display.print(STEPS[i][1]);
      }
      y += 62;
    }

    display.fillRect(X, 372, 370, 1, C_BLACK);
    display.setFont(nullptr);
    display.setTextSize(1);
    display.setTextColor(C_BLACK);
    display.setCursor(X, 384); display.print("No input for 3 minutes -> calendar screen.");
    display.setCursor(X, 398); display.print("To set up again: hold the side button");
    display.setCursor(X, 412); display.print("for 3 seconds.");
    display.drawBitmap(800 - 20 - LOGO_MANTIS_W, 458, LOGO_MANTIS, LOGO_MANTIS_W, LOGO_MANTIS_H, C_BLACK);
  } while (display.nextPage());
  epdEnd();
}

// 설정 포털 실행. 사용자가 Wi-Fi 정보를 [Save] 했으면 true
//  - 대기 중에는 절전하지 않음 (CPU 상시 동작 + Wi-Fi 모뎀 절전 끔)
//  - 입력 없이 SETUP_PORTAL_TIMEOUT_SEC 지나면 false (저장된 정보는 그대로 유지)
//  - [Save] 하면 공유기 접속 성공 여부와 관계없이 바로 NVS에 저장
static bool s_portalSaved = false;

#if PHONE_TIME_SET
// ---- v1.4: 휴대폰 시각으로 시계 맞추기 ----
// 설정 페이지(첫 화면)가 열리면 휴대폰 브라우저가 JS 로 /settime?t=<epoch ms>&z=<UTC 기준 분> 을 보낸다.
static WiFiManager* s_wm = nullptr;
static bool s_phoneTimeSet = false;

#include "phone_time_js.h"   // PHONE_TIME_JS: 설정 페이지에 넣는 스크립트

// 분 단위 UTC 오프셋(동쪽 +) → POSIX TZ 문자열 (예: +540 → "KST-9", +330 → "LOC-5:30")
static String tzFromOffset(long z) {
  if (z == 540) return String("KST-9");
  const long a = z < 0 ? -z : z;
  char buf[16];
  if (a % 60) snprintf(buf, sizeof buf, "LOC%c%ld:%02ld", z >= 0 ? '-' : '+', a / 60, a % 60);
  else        snprintf(buf, sizeof buf, "LOC%c%ld", z >= 0 ? '-' : '+', a / 60);
  return String(buf);
}

static void handleSetTime() {
  auto& srv = *s_wm->server;
  const int64_t ms = strtoll(srv.arg("t").c_str(), nullptr, 10);
  if (ms < 1704067200000LL || ms > 4102444800000LL) {   // 2024 ~ 2100
    srv.send(400, "text/plain", "Invalid time from phone.");
    return;
  }
  if (srv.hasArg("z")) {
    const long z = strtol(srv.arg("z").c_str(), nullptr, 10);
    if (z >= -720 && z <= 840) {
      String tz = tzFromOffset(z);
      if (tz != String(cfgTz())) cfgSaveTz(tz);
      setenv("TZ", cfgTz(), 1); tzset();
    }
  }
  const int64_t realUs = ms * 1000LL;
  learnClockRatio(realUs, nowUs());
  setNowUs(realUs);
  lastSyncEpoch = (time_t)(ms / 1000);
  lastSetSrc = 1;
  extRtcWrite(lastSyncEpoch);
  s_phoneTimeSet = true;
  time_t now = time(nullptr); struct tm t; localtime_r(&now, &t);
  char msg[96];
  snprintf(msg, sizeof msg, "Clock set: %04d-%02d-%02d %02d:%02d (%s)%s",
           t.tm_year + 1900, t.tm_mon + 1, t.tm_mday, t.tm_hour, t.tm_min, cfgTz(),
           g_extRtcValid ? " + DS3231" : "");
  LOG("[PHONE] %s\n", msg);
  srv.send(200, "text/plain", msg);
}
#endif

static bool runSetupPortal() {
  const String ap = setupApName(), pw = setupApPass();
  LOG("[SETUP] portal %s / %s (timeout %d s)\n", ap.c_str(), pw.c_str(), SETUP_PORTAL_TIMEOUT_SEC);
  renderSetupScreen(ap, pw);

  s_portalSaved = false;
  WiFiManager wm;
  wm.setDebugOutput(DEBUG_SERIAL);
#if PHONE_TIME_SET
  s_wm = &wm;
  s_phoneTimeSet = false;
  wm.setCustomHeadElement(PHONE_TIME_JS);
  wm.setWebServerCallback([]() { s_wm->server->on("/settime", handleSetTime); });
#endif
  wm.setTitle("MANTIS Calendar");
  wm.setConfigPortalTimeout(SETUP_PORTAL_TIMEOUT_SEC);   // 페이지 조작이 있으면 타이머 재시작
  wm.setConnectTimeout(20);
  wm.setCaptivePortalEnable(true);
  wm.setBreakAfterConfig(true);                          // 접속 실패해도 [Save] 하면 빠져나옴
  wm.setAPCallback([](WiFiManager*) {
    WiFi.setSleep(false);                                // 설정 대기 중 Wi-Fi 모뎀 절전 끔
    LOG("[SETUP] AP started, modem sleep off\n");
  });
  wm.setSaveConfigCallback([]() { s_portalSaved = true; });
  std::vector<const char*> menu = {"wifi", "exit"};
  wm.setMenu(menu);
  WiFiManagerParameter pKey("apikey", "Holiday API key (optional, data.go.kr encoding key)",
                            g_apiKey.c_str(), 200);
  wm.addParameter(&pKey);

  bool connected = wm.startConfigPortal(ap.c_str(), pw.c_str());
  bool ok = false;
  if (connected && WiFi.status() == WL_CONNECTED) {
    cfgSave(WiFi.SSID(), WiFi.psk(), String(pKey.getValue()));
    ok = true;
    LOG("[SETUP] connected, saved SSID %s\n", WiFi.SSID().c_str());
  } else if (s_portalSaved) {
    // 입력은 했지만 이번에 접속 실패 → 그래도 저장해 두고 다음 동기화 때 다시 시도
    String ssid = wm.getWiFiSSID(), pass = wm.getWiFiPass();
    if (ssid.length()) {
      cfgSave(ssid, pass, String(pKey.getValue()));
      ok = true;
      LOG("[SETUP] connect failed, but saved SSID %s\n", ssid.c_str());
    }
  }
  if (!ok) LOG("[SETUP] no input for %d s -> keep saved Wi-Fi (%s)\n",
               SETUP_PORTAL_TIMEOUT_SEC, cfgHaveWifi() ? g_wifiSsid.c_str() : "none");
  WiFi.disconnect(true, false);                          // 저장된 접속 정보는 지우지 않음
  WiFi.mode(WIFI_OFF);
#if PHONE_TIME_SET
  s_wm = nullptr;
#endif
  return ok;
}

// RESET 직후 3초 안에 BOOT 버튼을 1초간 누르면 true (온보드 LED가 켜진 동안 대기)
static bool bootButtonRequested() {
  pinMode(PIN_BOOT_BTN, INPUT_PULLUP);
#if PIN_LED >= 0
  pinMode(PIN_LED, OUTPUT);
  digitalWrite(PIN_LED, LED_ACTIVE_LOW ? LOW : HIGH);
#endif
  bool req = false;
  uint32_t start = millis(), pressedAt = 0;
  while (millis() - start < 3000 || pressedAt) {
    if (digitalRead(PIN_BOOT_BTN) == LOW) {
      if (!pressedAt) pressedAt = millis();
      if (millis() - pressedAt >= 1000) { req = true; break; }
    } else {
      pressedAt = 0;
    }
    delay(20);
  }
#if PIN_LED >= 0
  digitalWrite(PIN_LED, LED_ACTIVE_LOW ? HIGH : LOW);
  pinMode(PIN_LED, INPUT);
#endif
  return req;
}

// 사용자 버튼(GPIO5)으로 깨어났을 때: 3초 이상 누르고 있으면 true (= Wi-Fi 설정)
static bool userButtonLongPress() {
  pinMode(PIN_USER_BTN, INPUT_PULLUP);
  uint32_t start = millis();
  while (digitalRead(PIN_USER_BTN) == LOW) {
    if (millis() - start >= USER_BTN_LONG_MS) return true;
    delay(20);
  }
  return false;
}

// 잠들기 전 공통 처리: 버튼에서 손을 뗄 때까지 기다리고, 버튼 기상 + 패널 전원 OFF 유지 설정
static void prepareDeepSleep() {
#if PIN_USER_BTN >= 0
  pinMode(PIN_USER_BTN, INPUT_PULLUP);
  uint32_t t0 = millis();
  while (digitalRead(PIN_USER_BTN) == LOW && millis() - t0 < 10000) delay(20);
  esp_deep_sleep_enable_gpio_wakeup(1ULL << PIN_USER_BTN, ESP_GPIO_WAKEUP_GPIO_LOW);
#endif
#if DEBUG_SERIAL
  Serial.flush();
#endif
#if PIN_EPD_PWR >= 0
  gpio_hold_en((gpio_num_t)PIN_EPD_PWR);   // sleep 중 패널 전원 OFF 유지
  gpio_deep_sleep_hold_en();
#endif
  sleepStartUs = nowUs();
}

// ============================================================
// Deep sleep
// ============================================================
static void deepSleepRealSeconds(double realSec) {
  if (realSec < 5) realSec = 5;
  // RTC가 느리면(ratio>1) 타이머를 덜 걸어야 실제로 realSec 만큼 잔다
  plannedSleepUs = (int64_t)(realSec * 1e6 / clockRatio);
  LOG("[SLEEP] %.0f s real (timer %lld s)\n", realSec, (long long)(plannedSleepUs / 1000000LL));
  prepareDeepSleep();
  esp_sleep_enable_timer_wakeup((uint64_t)plannedSleepUs);
  esp_deep_sleep_start();
}

// 타이머 없이 잠듦 → 사용자 버튼 또는 RESET 으로만 깨어남
static void deepSleepForever() {
  plannedSleepUs = 0;
  LOG("[SLEEP] forever (button / RESET to wake)\n");
  prepareDeepSleep();
  esp_deep_sleep_start();
}

// ============================================================
// v1.4: USB 연결 중 깨어 있기
// ============================================================
static bool    g_stayAwake   = false;   // loop() 에서 깨어 있는 중
static bool    g_waitForever = false;   // 타이머 없음 (버튼만)
static int64_t g_nextCycleUs = 0;       // 다음 갱신 시각 (시스템 시각 us)

static bool usbHostConnected() {
#if USB_STAY_AWAKE
  for (int i = 0; i < 10; i++) {        // 약 0.1초 안에 한 번이라도 연결로 보이면 연결
    if (HWCDC::isPlugged()) return true;
    delay(10);
  }
#endif
  return false;
}

// 잠들기: USB 호스트에 연결돼 있으면 잠들지 않고 loop() 에서 기다림 (realSec < 0 = 타이머 없음)
static void sleepOrStay(double realSec) {
  if (usbHostConnected()) {
    g_stayAwake   = true;
    g_waitForever = realSec < 0;
    g_nextCycleUs = g_waitForever ? 0 : nowUs() + (int64_t)(realSec * 1e6);
    skipRatioLearn = true;              // 깨어 있는 동안은 내부 RTC 저속 클럭을 쓰지 않음
#if PIN_USER_BTN >= 0
    pinMode(PIN_USER_BTN, INPUT_PULLUP);
#endif
    if (g_waitForever) LOG("[USB] connected -> stay awake (button only)\n");
    else LOG("[USB] connected -> stay awake, next update in %.0f s\n", realSec);
    return;
  }
  g_stayAwake = false;
  if (realSec < 0) deepSleepForever();
  else deepSleepRealSeconds(realSec);
}

static void sleepUntilNextMidnight(const struct tm& today) {
  struct tm n = today;
  n.tm_mday += 1;
  n.tm_hour = 0; n.tm_min = 0; n.tm_sec = WAKE_MARGIN_SEC;
  n.tm_isdst = -1;
  time_t target = mktime(&n);
  double sec = (double)target - (double)nowUs() / 1e6;
  sleepOrStay(sec < 5 ? 5 : sec);
}

// ============================================================
// 한 번 깨어난 동안의 일 (deep sleep 기상 / USB 로 깨어 있을 때의 타이머·버튼 모두 여기서)
// ============================================================
static void runCycle(bool coldBoot, bool buttonWake) {
  // ---- 0) 외부 RTC (DS3231) ----
  time_t ext = 0;
#if !OFFLINE_TEST
  ext = extRtcRead();
#endif
  if (ext > 0) {
    setNowUs((int64_t)ext * 1000000LL + 500000LL);   // 초 단위 값이라 평균 0.5초를 더함
    sleepStartUs = 0; plannedSleepUs = 0;            // 내부 RTC 오차 보정은 필요 없음
    LOG("[DS3231] clock set from RTC\n");
  } else if (!coldBoot) {
    applySleepDriftCorrection();                     // RTC 없음: 기존 방식 (학습된 오차율)
  }

  // ---- 1) Wi-Fi 설정 확인 ----
  cfgLoad();
  setenv("TZ", cfgTz(), 1);
  tzset();
  const bool timeKnown = timeLooksValid(time(nullptr)) && (lastSyncEpoch > 0 || g_extRtcValid);
  bool wantSetup = !cfgHaveWifi() && !timeKnown;         // Wi-Fi 도 시각도 없음 → 설정 모드
  bool manualRefresh = false;
  if (!wantSetup && buttonWake) {                        // 사용자 버튼: 3초 = 설정, 짧게 = 새로고침
    wantSetup = userButtonLongPress();
    manualRefresh = !wantSetup;
    LOG("[BTN] %s\n", wantSetup ? "long press -> setup (Wi-Fi / phone clock)" : "short press -> refresh");
#if BUTTON_BUSY_SCREEN && !OFFLINE_TEST
    if (manualRefresh && cfgHaveWifi()) renderBusy();   // 버튼 기상 + Wi-Fi 있음: 동작 중 안내
#endif
  }
  if (!wantSetup && coldBoot)
    wantSetup = bootButtonRequested();                   // 예비: RESET 후 BOOT 버튼 → 재설정
#if OFFLINE_TEST
  if (wantSetup) LOG("[TEST] offline mode: Wi-Fi setup skipped\n");
  wantSetup = false;                                     // 테스트 모드: 설정 화면 건너뜀
#endif
  bool forceRedraw = false;                               // 설정 화면을 달력으로 덮어써야 함
  bool forceSync = false;
  if (wantSetup) {
    if (runSetupPortal()) {
      forceSync = true;                                  // 새 Wi-Fi로 바로 시간 동기화
    } else if (!timeLooksValid(time(nullptr))) {
      // 저장된 Wi-Fi도, 알고 있는 시각도 없음 → 날짜를 알 수 없어 달력을 그릴 수 없음
      renderNotice("Clock not set", "Set up Wi-Fi, or set the clock from your phone.",
                   "Hold the button 3 s, scan the QR, open the page.");
      sleepOrStay(-1);
      return;
    }
    // 입력 없이 시간 초과 / [Exit] → 저장된 Wi-Fi / 현재 시각으로 달력 화면 표시
    lastDrawnYmd = 0;
    forceRedraw = true;
  }
  cfgLoad();                                             // 휴대폰 시간대가 바뀌었을 수 있음
  setenv("TZ", cfgTz(), 1);
  tzset();
  holidaySrvLoad();   // NVS에 저장된 서버 공휴일 불러오기

  // ---- 2) 필요하면 NTP 동기화 (Wi-Fi 있을 때만: 최초 / 7일 경과 / 버튼 / 지난번 실패) ----
  time_t now = time(nullptr);
  bool haveTime = timeLooksValid(now) && (lastSyncEpoch > 0 || g_extRtcValid);
  bool syncDue  = cfgHaveWifi() &&
                  (!haveTime || manualRefresh || forceSync || lastSyncEpoch == 0 ||
                   (now - lastSyncEpoch >= (time_t)SYNC_INTERVAL_SEC));
  if (!cfgHaveWifi()) syncFailCount = 0;                 // Wi-Fi 없음: 실패로 표시하지 않음
  bool lastSyncOk = (syncFailCount == 0);
#if OFFLINE_TEST
  syncDue = false;                                       // 테스트 모드: NTP 시도 안 함
#endif

  if (syncDue) {
    if (syncTimeWithNtp()) { syncFailCount = 0; lastSyncOk = true; }
    else                   { syncFailCount++;   lastSyncOk = false; }
    now = time(nullptr);
    haveTime = timeLooksValid(now) && (lastSyncEpoch > 0 || g_extRtcValid);
  }

  // ---- 3) 시간을 한 번도 못 얻었으면 안내 화면 후 재시도 ----
  if (!haveTime) {
    if (!errorShown || manualRefresh || forceRedraw) {   // UPDATING / 설정 화면을 안내로 덮어씀
      renderNotice("Wi-Fi / time sync failed", "Retrying every 30 minutes.",
                   "Hold button 3 s: Wi-Fi setup or phone clock.");
      errorShown = true;
    }
    sleepOrStay(FIRST_SYNC_RETRY_SEC);
    return;
  }
  errorShown = false;

  // ---- 4) 날짜가 바뀌었으면 화면 갱신 ----
  struct tm t;
  localtime_r(&now, &t);
  int32_t ymd = (t.tm_year + 1900) * 10000 + (t.tm_mon + 1) * 100 + t.tm_mday;
  LOG("[TIME] %04d-%02d-%02d %02d:%02d:%02d\n",
      t.tm_year + 1900, t.tm_mon + 1, t.tm_mday, t.tm_hour, t.tm_min, t.tm_sec);

  // 날짜가 바뀌었거나, 동기화 성공/실패 표시가 바뀌었을 때만 갱신 (3색 패널 1회 ≈ 20초)
  if (ymd != lastDrawnYmd || lastSyncOk != lastDrawnSyncOk || manualRefresh || forceRedraw) {
    renderCalendar(t, lastSyncOk);
    lastDrawnYmd = ymd;
    lastDrawnSyncOk = lastSyncOk;
  } else {
    LOG("[EPD] same date (early wake) - skip refresh\n");
  }

  // ---- 5) 다음 자정까지 deep sleep (USB 연결 중이면 깨어서 기다림) ----
  // 자정 직전(23:59:xx)에 일찍 깼다면 남은 수십 초만 더 잔다.
  sleepUntilNextMidnight(t);
}

// ============================================================
// main
// ============================================================
void setup() {
#if DEBUG_SERIAL
  Serial.begin(115200);
  delay(200);
#endif
  const bool coldBoot = (esp_reset_reason() != ESP_RST_DEEPSLEEP) || (rtcMagic != RTC_MAGIC);
  if (coldBoot) {
    rtcMagic = RTC_MAGIC;
    lastSyncEpoch = 0; clockRatio = 1.0; plannedSleepUs = 0; sleepStartUs = 0;
    lastDrawnYmd = 0; syncFailCount = 0; errorShown = false; lastDrawnSyncOk = true;
    lastSetSrc = 0; skipRatioLearn = false;
    LOG("\n[BOOT] cold boot, firmware v%s\n", FW_VERSION);
#if OFFLINE_TEST
    setNowUs((int64_t)TEST_EPOCH_UTC * 1000000LL);   // 테스트용 시각 (빌드 시각)
    lastSyncEpoch = (time_t)TEST_EPOCH_UTC;          // "시간 있음"으로 취급
    LOG("[TEST] offline mode: clock set to build time %ld (UTC)\n", (long)TEST_EPOCH_UTC);
#endif
  } else {
    LOG("\n[BOOT] wake from deep sleep\n");
  }
  runCycle(coldBoot, esp_sleep_get_wakeup_cause() == ESP_SLEEP_WAKEUP_GPIO);
}

// deep sleep 하지 않고 깨어 있을 때만 (USB 연결 중) 여기로 온다
void loop() {
  if (!g_stayAwake) { delay(1000); return; }
  static uint8_t unplugged = 0;
  if (!usbHostConnected()) {
    if (++unplugged >= 10) {                             // 약 1초 이상 끊김 → 남은 시간만큼 잠듦
      unplugged = 0;
      g_stayAwake = false;
      LOG("[USB] unplugged -> deep sleep\n");
      if (g_waitForever) deepSleepForever();
      deepSleepRealSeconds((double)(g_nextCycleUs - nowUs()) / 1e6);
    }
    return;
  }
  unplugged = 0;
#if PIN_USER_BTN >= 0
  if (digitalRead(PIN_USER_BTN) == LOW) {
    delay(30);
    if (digitalRead(PIN_USER_BTN) == LOW) {
      LOG("[USB] button while awake\n");
      g_stayAwake = false;
      runCycle(false, true);
      return;
    }
  }
#endif
  if (!g_waitForever && nowUs() >= g_nextCycleUs) {
    g_stayAwake = false;
    runCycle(false, false);
    return;
  }
  delay(50);
}
