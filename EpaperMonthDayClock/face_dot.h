// SPDX-License-Identifier: GPL-3.0-or-later
// Copyright (c) 2026 MANTIS — MANTIS e-Paper Calendar
//
// CAL_STYLE 1 : "도트 매트릭스 (굵게)" 화면
//   - 200x120 논리 화면에 그린 뒤, 논리 픽셀 하나를 4x4 둥근 점 하나로 찍는다 (800x480).
//   - 선·글자는 점 2개 굵기(bold), 일 숫자(1~31)만 3x5 점 1개 굵기.
//   - 글자는 Adafruit GFX 기본 5x7 폰트 + 3x5 숫자 표만 사용 (추가 폰트 없음).
//   - PC 미리보기: tools/preview_dot/preview_dot.cpp (이 파일을 그대로 컴파일해서 그림)
#pragma once

namespace dotface {

static const int LW = 200, LH = 120, DOT = 4;   // 논리 해상도, 점 간격(px)
enum : uint8_t { CW = 0, CB = 1, CR = 2 };       // 흰 / 검 / 빨

// 논리 화면 (색 1바이트/픽셀, 24KB). 그리기 동안만 힙에 잡는다.
class Canvas : public Adafruit_GFX {
 public:
  uint8_t* buf = nullptr;
  Canvas() : Adafruit_GFX(LW, LH) {}
  void drawPixel(int16_t x, int16_t y, uint16_t c) override {
    if (buf && x >= 0 && x < LW && y >= 0 && y < LH) buf[y * LW + x] = (uint8_t)c;
  }
};

// 3x5 숫자 (일 칸 링용). 각 행 3비트, MSB가 왼쪽.
static const uint8_t DIG35[10][5] = {
  {7,5,5,5,7}, {2,6,2,2,7}, {7,1,7,4,7}, {7,1,7,1,7}, {5,5,7,1,1},
  {7,4,7,1,7}, {7,4,7,5,7}, {7,1,1,1,1}, {7,5,7,5,7}, {7,5,7,1,7}};

// 7x7 MANTIS 원형 심볼 (31일 칸이 비는 달). 각 행 7비트, MSB가 왼쪽.
static const uint8_t ICON7[7] = {0x1C, 0x3E, 0x7F, 0x77, 0x79, 0x38, 0x1C};

// 홀리데이 이름 짧게 (한 줄 12자). holidays_kr.h 의 HOLIDAY_NAMES 순서와 같아야 함
static const char* const HOL_SHORT[] = {
  "NEW YEAR'S", "SEOLLAL", "SAMILJEOL", "CHILDREN'S", "BUDDHA'S BD", "MEMORIAL DAY",
  "LIBERATION", "CHUSEOK", "GAECHEONJEOL", "HANGEUL DAY", "CHRISTMAS", "SUBSTITUTE", "ELECTION DAY"};

static void polarF(float cx, float cy, float r, float deg, float& x, float& y) {
  float a = deg * (float)M_PI / 180.0f;
  x = cx + r * sinf(a);
  y = cy - r * cosf(a);
}

// 5x7 글자 폭: (n*(5+gap) - gap) * scale  (bold 의 +1 은 가운데 정렬에 넣지 않음)
static int textW(const char* s, int scale, int gap) {
  int n = strlen(s);
  return n ? (n * (5 + gap) - gap) * scale : 0;
}

// 5x7 기본 폰트. bold 면 오른쪽으로 1점 겹쳐 그림
static void text57(Canvas& g, const char* s, int x, int y, int scale, int gap, bool bold, uint8_t c) {
  for (int i = 0; s[i]; i++) {
    int cx = x + i * (5 + gap) * scale;
    g.drawChar(cx, y, s[i], c, c, scale);
    if (bold) g.drawChar(cx + 1, y, s[i], c, c, scale);
  }
}
static void text57C(Canvas& g, const char* s, int xc, int y, int scale, int gap, bool bold, uint8_t c) {
  text57(g, s, (int)lroundf(xc - textW(s, scale, gap) / 2.0f), y, scale, gap, bold, c);
}

static void digits35(Canvas& g, const char* s, int x, int y, uint8_t c) {
  for (int i = 0; s[i]; i++) {
    const uint8_t* d = DIG35[s[i] - '0'];
    for (int ry = 0; ry < 5; ry++)
      for (int rx = 0; rx < 3; rx++)
        if (d[ry] & (4 >> rx)) g.drawPixel(x + i * 4 + rx, y + ry, c);
  }
}

// 2점 굵기 원 (반지름 R 바깥쪽 경계)
static void ring2(Canvas& g, int cx, int cy, int R, uint8_t c) {
  for (int y = cy - R - 1; y <= cy + R + 1; y++)
    for (int x = cx - R - 1; x <= cx + R + 1; x++) {
      float d = sqrtf((float)(x - cx) * (x - cx) + (float)(y - cy) * (y - cy));
      if (d > R - 1.5f && d <= R + 0.5f) g.drawPixel(x, y, c);
    }
}

static void hand(Canvas& g, int cx, int cy, float deg, float L, float tail, float hw, uint8_t c) {
  float tx, ty, lx, ly, bx, by, rx, ry;
  polarF(cx, cy, L,    deg,        tx, ty);
  polarF(cx, cy, hw,   deg - 90,   lx, ly);
  polarF(cx, cy, tail, deg + 180,  bx, by);
  polarF(cx, cy, hw,   deg + 90,   rx, ry);
  int TX = lroundf(tx), TY = lroundf(ty), LX = lroundf(lx), LY = lroundf(ly);
  int BX = lroundf(bx), BY = lroundf(by), RX = lroundf(rx), RY = lroundf(ry);
  g.fillTriangle(TX, TY, LX, LY, BX, BY, c);
  g.fillTriangle(TX, TY, BX, BY, RX, RY, c);
}

// 논리 화면 → 실제 화면: 픽셀 하나를 4x4(모서리 뺀) 점으로
static void blit(Canvas& g, int ox = 0, int oy = 0) {
  for (int y = 0; y < LH; y++)
    for (int x = 0; x < LW; x++) {
      uint8_t v = g.buf[y * LW + x];
      if (!v) continue;
      uint16_t col = v == CR ? C_RED : C_BLACK;
      int X = ox + x * DOT, Y = oy + y * DOT;
      display.fillRect(X, Y + 1, 4, 2, col);
      display.fillRect(X + 1, Y, 2, 4, col);
    }
}

static bool drawAll(const struct tm& t, bool lastSyncOk) {
  Canvas g;
  g.buf = (uint8_t*)calloc(LW * LH, 1);
  if (!g.buf) { LOG("[EPD] dot canvas alloc failed -> classic style\n"); return false; }

  const int year = t.tm_year + 1900, month = t.tm_mon + 1, mday = t.tm_mday;
  const int dim = daysInMonth(year, month);
  const bool todayRed = isRedDay(year, month, mday, t.tm_wday);
  const float ST = 360.0f / 31.0f;
  const int cx = 60, cy = 60, R = 59, RT = 45;
  const float RDN = (R + RT) / 2.0f;

  // ---- 다이얼: 테두리 2줄 ----
  ring2(g, cx, cy, R, CB);
  ring2(g, cx, cy, RT, CB);

  // ---- 오늘 칸 (반전) ----
  {
    float a0 = (mday - 0.5f) * ST, a1 = (mday + 0.5f) * ST;
    for (int y = 0; y < LH; y++)
      for (int x = 0; x < 2 * cx; x++) {
        float dx = x + 0.5f - cx, dy = y + 0.5f - cy, r = sqrtf(dx * dx + dy * dy);
        if (r > RT && r < R - 1.3f) {
          float ang = fmodf(atan2f(dx, -dy) * 180.0f / (float)M_PI + 360.0f, 360.0f);
          if (ang < a0) ang += 360.0f;   // 31일 칸은 360°를 넘어감 (354.2~365.8°)
          if (ang >= a0 && ang < a1) g.drawPixel(x, y, todayRed ? CR : CB);
        }
      }
  }

  // ---- 일 숫자 (3x5, 1점 굵기) ----
  for (int d = 1; d <= 31; d++) {
    float px, py; polarF(cx, cy, RDN, d * ST, px, py);
    if (d > dim) {
      if (d == 31) {
        int ix = lroundf(px) - 3, iy = lroundf(py) - 3;
        for (int ry = 0; ry < 7; ry++)
          for (int rx = 0; rx < 7; rx++)
            if (ICON7[ry] & (0x40 >> rx)) g.drawPixel(ix + rx, iy + ry, CB);
      } else {
        g.drawPixel(lroundf(px), lroundf(py), CB);
      }
      continue;
    }
    char buf[3]; snprintf(buf, sizeof buf, "%d", d);
    int w = strlen(buf) * 4 - 1;
    int wd = ((t.tm_wday - (mday - d)) % 7 + 7) % 7;
    uint8_t c = d == mday ? CW : (isRedDay(year, month, d, wd) ? CR : CB);
    digits35(g, buf, lroundf(px - w / 2.0f), lroundf(py - 2.5f), c);
  }

  // ---- 월 숫자 (5x7 굵게) ----
  for (int m = 1; m <= 12; m++) {
    float px, py; polarF(cx, cy, 35, m * 30.0f, px, py);
    char buf[3]; snprintf(buf, sizeof buf, "%d", m);
    text57(g, buf, lroundf(px - textW(buf, 1, 2) / 2.0f), lroundf(py - 3.5f), 1, 2, true, CB);
  }

  // ---- 바늘 ----
#if MONTH_HAND_SMOOTH
  float monthDeg = (month + (mday - 1) / (float)dim) * 30.0f;
#else
  float monthDeg = month * 30.0f;
#endif
  hand(g, cx, cy, monthDeg,  29, 5, 3.5f, CB);
  hand(g, cx, cy, mday * ST, RT - 3, 5, 3.5f, CB);
  g.fillRect(cx - 2, cy - 2, 5, 5, CB);
  g.drawPixel(cx, cy, CW);

  // ---- 오른쪽 패널 ----
  const int X0 = 126, X1 = 198, XC = (X0 + X1) / 2;
  char buf[40];
  snprintf(buf, sizeof buf, "%d", year);
  text57C(g, buf, XC, 10, 2, 2, true, CB);
  text57C(g, MONTH_NAMES[month - 1], XC, 30, 1, 2, true, CB);
  for (int x = X0 + 6; x < X1 - 5; x += 3) { g.fillRect(x, 42, 2, 2, CB); g.fillRect(x, 88, 2, 2, CB); }
  snprintf(buf, sizeof buf, "%d", mday);
  text57C(g, buf, XC, 48, 5, 1, false, todayRed ? CR : CB);
  text57C(g, WEEKDAY_NAMES[t.tm_wday], XC, 93, 1, 2, true, todayRed ? CR : CB);

  const int hol = holidayIndex(year, month, mday);
  if (hol >= 0) {
    const char* nm = holidayName(hol);
    const int nShort = sizeof(HOL_SHORT) / sizeof(HOL_SHORT[0]);
    if (strlen(nm) > 12) nm = (hol >= 0 && hol < nShort) ? HOL_SHORT[hol] : "HOLIDAY";
    text57C(g, nm, XC, 102, 1, 1, false, CR);
  }

  // 동기화 상태 (맨 아래 줄). 실패하면 빨강 + 버튼 안내
  if (lastSyncOk) {
    struct tm ls; time_t lse = lastSyncEpoch; localtime_r(&lse, &ls);
    snprintf(buf, sizeof buf, "SYNC %02d/%02d", ls.tm_mon + 1, ls.tm_mday);
    text57C(g, buf, XC, 112, 1, 1, false, CB);
  } else {
    if (hol < 0) text57C(g, "SYNC FAILED", XC, 102, 1, 1, false, CR);
    text57C(g, hol < 0 ? "HOLD BTN 3S" : "SYNC FAILED", XC, 112, 1, 1, false, CR);
  }

  blit(g);
  free(g.buf);
  return true;
}

// 버튼으로 깨웠을 때 잠깐 보여 주는 "업데이트 중" 화면
static void drawBusy() {
  Canvas g;
  g.buf = (uint8_t*)calloc(LW * LH, 1);
  if (!g.buf) return;
  const int XC = LW / 2;
  text57C(g, "UPDATING", XC, 26, 3, 2, true, CR);
  for (int x = 30; x < LW - 30; x += 3) g.fillRect(x, 56, 2, 2, CB);
  text57C(g, "SYNCING TIME", XC, 64, 1, 2, true, CB);
  text57C(g, "PLEASE WAIT ABOUT 30 S", XC, 76, 1, 1, false, CB);
  for (int ry = 0; ry < 7; ry++)
    for (int rx = 0; rx < 7; rx++)
      if (ICON7[ry] & (0x40 >> rx)) g.drawPixel(XC - 3 + rx, 100 + ry, CB);
  blit(g);
  free(g.buf);
}

}  // namespace dotface
