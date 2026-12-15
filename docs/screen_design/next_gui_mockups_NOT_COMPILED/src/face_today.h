// SPDX-License-Identifier: GPL-3.0-or-later
// Copyright (c) 2026 MANTIS — MANTIS e-Paper Calendar
//
// CAL_STYLE 2 : "사각 다이얼" (v1.3, 2026-12 시안 R4 / v1.4: 다른 달 숫자 외곽선, 시안 M1)
//   - 왼쪽: 직사각형 둘레(중심 240,240, 반폭 212)에 일 숫자 31개를 둘레 길이 기준 같은 간격으로 배치
//       · 테두리 선 없음. 날짜 사이 짧은 구분선(중심에서 뻗는 방향)
//       · 오늘 칸: 숫자 중심 기준 점대칭 평행사변형으로 채움 (토·일·공휴일이면 빨강) + 흰 숫자
//         윗변·아랫변은 둘레와 평행, 옆변은 중심→숫자 방향과 평행. 오늘 칸 양옆 구분선은 생략
//       · 토요일(공휴일 아님): 속 빈 빨강 외곽선 숫자 / 일요일·공휴일: 빨강 / 평일: 검정
//       · 월 숫자 1~12: 안쪽 직사각형(반폭 212-80) 위 m*30° 방향, 굵은 52px
//         v1.4: 이번 달은 채움, 나머지 달은 약 1.5px 검정 외곽선만 (MONTH_OUTLINE_OTHERS 1)
//         v1.5: 나머지 달은 47px 작은 숫자로 25% 옅은 점 (MONTH_OUTLINE_OTHERS 3, 기본, 시안 L2)
//               (2 = 52px 50% 회색, 시안 G2)
//       · 칼 모양 바늘 2개 (월침 → 월 숫자, 일침 → 오늘 칸)
//   - 오른쪽 패널: 기존 drawSidePanel 배치 그대로, 요일 글자만 약 30% 크게,
//     토요일이면 큰 날짜를 속 빈 빨강 외곽선으로
//   - 글꼴: SquareFonts.h (tools/gen_square_fonts.py 로 생성)
//   - PC 미리보기: tools/preview_square/ (이 파일을 그대로 컴파일해서 PNG 생성)
#pragma once
#include "SquareFonts.h"

#ifndef T_PADA
#define T_PADA 6
#endif
#ifndef T_PADP
#define T_PADP 6
#endif
#ifndef T_EDGE
#define T_EDGE 3
#endif
#ifndef T_XMAX
#define T_XMAX 505
#endif
#ifndef D_DIM
#define D_DIM 0
#endif
#ifndef T_PUSH
#define T_PUSH 0
#endif
#ifndef T_SLANT
#define T_SLANT 9.0f
#endif
#ifndef T_RING
#define T_RING 0
#endif
namespace sqface {

static const int   CX = 240, CY = 240;
static const float A = 212.0f, B = 212.0f;   // 일 숫자 중심이 놓이는 직사각형 (반폭, 반높이)
static const float DIV = 11.0f;    // 구분선: 둘레 ±11px
static const float PW = 52.0f;     // 오늘 칸 평행사변형 폭 (둘레 방향)
static const float PH = 18.0f;     // 오늘 칸 반높이 (둘레에 수직)
static const float M_IN = 80.0f; 
  // 월 숫자: 둘레에서 안쪽으로 80px
static const float HAND_K = 0.85f; // 바늘 길이 비율

// 방향 phi(도, 12시=0, 시계방향)로 중심에서 나간 반직선이 직사각형(a,b)과 만나는 점
static void rp(float a, float b, float phi, float& x, float& y) {
  float r = deg2rad(phi), s = sinf(r), c = cosf(r);
  float ks = fabsf(s) > 1e-6f ? a / fabsf(s) : 1e9f;
  float kc = fabsf(c) > 1e-6f ? b / fabsf(c) : 1e9f;
  float k = ks < kc ? ks : kc;
  x = CX + k * s;
  y = CY - k * c;
}

// 둘레 길이 표 (둘레를 31등분해서 날짜를 같은 간격으로)
static const int NT = 1440;
static float arcLen[NT + 1];
static void buildArc() {
  float px, py; rp(A, B, 0, px, py);
  arcLen[0] = 0;
  for (int i = 1; i <= NT; i++) {
    float x, y; rp(A, B, 360.0f * i / NT, x, y);
    arcLen[i] = arcLen[i - 1] + sqrtf((x - px) * (x - px) + (y - py) * (y - py));
    px = x; py = y;
  }
}
// 둘레 비율 f(0~1, 12시부터 시계방향) → 방향 각도
static float phiAt(float f) {
  f -= floorf(f);
  float t = f * arcLen[NT];
  int lo = 0, hi = NT;
  while (hi - lo > 1) { int mid = (lo + hi) / 2; if (arcLen[mid] < t) lo = mid; else hi = mid; }
  float seg = arcLen[hi] - arcLen[lo];
  float u = seg > 1e-6f ? (t - arcLen[lo]) / seg : 0;
  return 360.0f * (lo + u) / NT;
}

// 칼 모양 바늘 (볼록 육각형 → 삼각형 부채로 채움)
static void sword(float deg, float len, float tail, float hw, uint16_t c) {
  float r = deg2rad(deg), ux = sinf(r), uy = -cosf(r), px = -uy, py = ux;
  const float T[6]  = {-tail, -tail * 0.55f, len * 0.18f, len, len * 0.18f, -tail * 0.55f};
  const float Wd[6] = {0, hw * 0.55f, hw, 0, -hw, -hw * 0.55f};
  int X[6], Y[6];
  for (int i = 0; i < 6; i++) {
    X[i] = lroundf(CX + ux * T[i] + px * Wd[i]);
    Y[i] = lroundf(CY + uy * T[i] + py * Wd[i]);
  }
  for (int i = 1; i < 5; i++) display.fillTriangle(X[0], Y[0], X[i], Y[i], X[i + 1], Y[i + 1], c);
}


// ---- 시안: 다이아몬드 단면 도핀 바늘 (한쪽 면 검정, 반대쪽 면 흰색+테두리 = 빛 받은 면) ----
#ifndef H_HWM
#define H_HWM 15.0f
#endif
#ifndef H_HWD
#define H_HWD 11.0f
#endif
#ifndef H_WPM
#define H_WPM 0.22f
#endif
#ifndef H_WPD
#define H_WPD 0.16f
#endif
#ifndef H_TAIL
#define H_TAIL 14
#endif
#ifndef H_STYLE
#define H_STYLE 0
#endif
static void thickLine(float x0, float y0, float x1, float y1, float w, uint16_t c) {
  float dx = x1 - x0, dy = y1 - y0, l = sqrtf(dx * dx + dy * dy); if (l < 0.01f) return;
  float nx = -dy / l * w / 2, ny = dx / l * w / 2;
  int ax = lroundf(x0 + nx), ay = lroundf(y0 + ny), bx = lroundf(x1 + nx), by = lroundf(y1 + ny);
  int cx = lroundf(x1 - nx), cy = lroundf(y1 - ny), ex = lroundf(x0 - nx), ey = lroundf(y0 - ny);
  display.fillTriangle(ax, ay, bx, by, cx, cy, c); display.fillTriangle(ax, ay, cx, cy, ex, ey, c);
}
// shape 0: 도핀(마름모 칼날, 가장 넓은 곳 = 길이의 wpos), 1: 평행한 옆면 + 뾰족한 끝 (넓은 칼)
// face 0: 양면 검정 + 가운데 흰 능선, 1: 한 면 검정 / 한 면 흰색+테두리, 2: 한 면 검정 / 한 면 빨강
static void gsHand(float deg, float len, float tail, float hw, int shape, int face, float wpos = 0.12f) {
  float r = deg2rad(deg), ux = sinf(r), uy = -cosf(r), px = -uy, py = ux;
  auto P = [&](float t, float w, float& X, float& Y) { X = CX + ux * t + px * w; Y = CY + uy * t + py * w; };
  float T[5], W[5]; int n;
  // 한쪽 절반 (w>=0) 의 꼭짓점: 능선 꼬리 → 바깥 → 끝
  if (shape == 0) { n = 3; T[0] = -tail; W[0] = 0; T[1] = len * wpos; W[1] = hw; T[2] = len; W[2] = 0; }
  else { n = 4; T[0] = -tail; W[0] = 0; T[1] = -tail; W[1] = hw * 0.85f; T[2] = len * 0.78f; W[2] = hw; T[3] = len; W[3] = 0; }
  for (int s = 1; s >= -1; s -= 2) {
    float X[5], Y[5];
    for (int i = 0; i < n; i++) P(T[i], W[i] * s, X[i], Y[i]);
    uint16_t c = C_BLACK;
    if (s < 0 && face == 1) c = C_WHITE;
    if (s < 0 && face == 2) c = C_RED;
    for (int i = 1; i < n - 1; i++)
      display.fillTriangle(lroundf(X[0]), lroundf(Y[0]), lroundf(X[i]), lroundf(Y[i]), lroundf(X[i + 1]), lroundf(Y[i + 1]), c);
    if (s < 0 && face == 1) for (int i = 0; i < n - 1; i++) thickLine(X[i], Y[i], X[i + 1], Y[i + 1], 2.0f, C_BLACK);
  }
#ifndef H_NORIDGE
  if (face == 0) { float x0, y0, x1, y1; P(-tail * 0.3f, 0, x0, y0); P(len * 0.78f, 0, x1, y1); thickLine(x0, y0, x1, y1, 1.6f, C_WHITE); }
#endif
  if (face == 1) { float x0, y0, x1, y1; P(-tail, 0, x0, y0); P(len, 0, x1, y1); thickLine(x0, y0, x1, y1, 1.5f, C_BLACK); }
}

// 속 빈 외곽선 글자 (토요일 빨강 / v1.4 다른 달 검정): 외곽선 글꼴을 빨강으로 → 같은 자리에 원래 글꼴을 흰색으로 (글자 안 비우기)
static void drawOutlined(const char* s, int x, int y, const GFXfont* ring, const GFXfont* solid, uint16_t c) {
  // 두 글꼴은 같은 글자 폭(xAdvance)과 같은 중심을 가지도록 만들어져 있음
  int16_t x1, y1; uint16_t w, h;
  display.setFont(solid); display.setTextSize(1);
  display.getTextBounds(s, 0, 0, &x1, &y1, &w, &h);
  int cx = x - (int)w / 2 - x1, cy = y - (int)h / 2 - y1;   // 원래 글꼴 기준 커서
  display.setFont(ring);  display.setTextColor(c);       display.setCursor(cx, cy); display.print(s);
  display.setFont(solid); display.setTextColor(C_WHITE); display.setCursor(cx, cy); display.print(s);
}

// v1.5: 회색 흉내 (3색 패널이라 회색이 없음). 글자를 1비트 캔버스에 그린 뒤
// 글자 픽셀 중 바둑판 자리((x+y) 짝수)만 검정으로 찍는다 = 50% 회색. 위치는 drawCentered 와 같음
// faint=true (v1.5, 시안 L2): 25% 옅은 회색 = 짝수 줄에만, 한 점 찍고 한 점 비움, 줄마다 반 칸씩 엇갈림
static void drawGray(const char* s, int x, int y, const GFXfont* f, bool faint = false, uint16_t col = C_BLACK) {
  int16_t x1, y1; uint16_t w, h;
  display.setFont(f); display.setTextSize(1);
  display.getTextBounds(s, 0, 0, &x1, &y1, &w, &h);
  const int ox = x - (int)w / 2, oy = y - (int)h / 2;   // 글자 상자 왼쪽 위
  GFXcanvas1 cv(w, h);                                   // 52px 두 자리 ≈ 60x40 → 약 300바이트, 그릴 때만
  if (!cv.getBuffer()) { drawCentered(s, x, y, f, col); return; }   // 메모리 부족: 그냥 검정
  cv.fillScreen(0); cv.setFont(f); cv.setTextColor(1); cv.setCursor(-x1, -y1); cv.print(s);
  for (int j = 0; j < (int)h; j++)
    for (int i = 0; i < (int)w; i++)
      if (cv.getPixel(i, j)) {
        const int X = ox + i, Y = oy + j;
        const bool on = faint ? ((Y & 1) == 0 && ((X + (Y >> 1)) & 1) == 0)
                              : ((X + Y) & 1) == 0;
        if (on) display.drawPixel(X, Y, col);
      }
}

// 시안: 오늘 숫자가 커진 만큼 양옆 숫자를 조금씩 밀어냄 (1칸 T_PUSH px, 2칸 절반, 3칸 1/4)
static float dpos(int d, int today) {
  int k = ((d - today) % 31 + 31) % 31; if (k > 15) k -= 31;        // 원형 거리 (-15..15)
  float g = k == 0 ? 0 : (abs(k) == 1 ? 1.0f : abs(k) == 2 ? 0.5f : abs(k) == 3 ? 0.2f : 0);
  // 구분선용 (d-1, d) 중간점도 이 함수로 계산
  return d / 31.0f + (k > 0 ? 1 : -1) * g * T_PUSH / arcLen[NT];
}

static bool isSaturdayOnly(int y, int m, int d, int wd) {   // 공휴일이 아닌 토요일
  return wd == 6 && holidayIndex(y, m, d) < 0;
}

static void drawFace(const struct tm& t) {
  const int year = t.tm_year + 1900, month = t.tm_mon + 1, mday = t.tm_mday;
  const int dim = daysInMonth(year, month);
  buildArc();

  for (int d = 1; d <= 31; d++) {
    const float f0 = (dpos(d, mday) + dpos(d - 1, mday)) * 0.5f;
    const int wd = ((t.tm_wday - (mday - d)) % 7 + 7) % 7;
    const bool red = d <= dim && isRedDay(year, month, d, wd);
    float nx, ny; rp(A, B, phiAt(dpos(d, mday)), nx, ny);

    // d-1 과 d 사이 구분선 (오늘 칸 양옆은 생략)
    if (d != mday && d != mday % 31 + 1) {
      float q = phiAt(f0), x0, y0, x1, y1;
      rp(A + DIV, B + DIV, q, x0, y0);
      rp(A - DIV, B - DIV, q, x1, y1);
      display.drawLine(lroundf(x0), lroundf(y0), lroundf(x1), lroundf(y1), C_BLACK);
    }

    const int x = lroundf(nx), y = lroundf(ny);
    if (d > dim) {
      if (d == 31) display.drawBitmap(x - LOGO_ICON_W / 2, y - LOGO_ICON_H / 2, LOGO_ICON,
                                      LOGO_ICON_W, LOGO_ICON_H, C_BLACK);
      else display.fillCircle(x, y, 3, C_BLACK);
      continue;
    }
    char buf[3]; snprintf(buf, sizeof buf, "%d", d);
    if (d == mday) continue;                         // 오늘 칸은 맨 마지막에 크게
#if D_DIM
    // 시안: 오늘이 아닌 날짜는 흐리게 (1: 50% 바둑판, 2: 25% 엇갈린 점, 3: 50% 이되 빨간 날은 진하게)
    else if (D_DIM == 3 && red && !isSaturdayOnly(year, month, d, wd)) drawCentered(buf, x, y, &SqDayDigits, C_RED);
    else if (D_DIM == 3 && isSaturdayOnly(year, month, d, wd))         drawOutlined(buf, x, y, &SqDaySatDigits, &SqDayDigits, C_RED);
    else if (isSaturdayOnly(year, month, d, wd))     drawGray(buf, x, y, &SqDaySatDigits, D_DIM == 2, C_RED);
    else                                             drawGray(buf, x, y, &SqDayDigits, D_DIM == 2, red ? C_RED : C_BLACK);
#else
    else if (isSaturdayOnly(year, month, d, wd))     drawOutlined(buf, x, y, &SqDaySatDigits, &SqDayDigits, C_RED);
    else                                             drawCentered(buf, x, y, &SqDayDigits, red ? C_RED : C_BLACK);
#endif
  }

  // 오늘 칸 (시안): 기존 자리 그대로, 숫자만 크게(SqTodayDigits) + 칸도 글자에 맞춰 키움. 다른 숫자 위에 마지막으로 그림
  {
    const int d = mday;
    const int wd = t.tm_wday;
    const bool red = isRedDay(year, month, d, wd);
    float nx, ny; rp(A, B, phiAt(dpos(d, mday)), nx, ny);
    char buf[3]; snprintf(buf, sizeof buf, "%d", d);
    int16_t bx, by; uint16_t bw, bh;
    display.setFont(&SqTodayDigits); display.setTextSize(1);
    display.getTextBounds(buf, 0, 0, &bx, &by, &bw, &bh);
    float vx = nx - CX, vy = ny - CY, vl = sqrtf(vx * vx + vy * vy);
    float ux = vx / vl, uy = vy / vl;
    bool side = fabsf(fabsf(vx) - A) < 0.5f;
    float ex = side ? 0 : 1, ey = side ? 1 : 0;
    float un = side ? fabsf(ux) : fabsf(uy);
    float hw = (side ? bh : bw) / 2.0f + T_PADA;           // 둘레 방향 반폭
    float ph = (side ? bw : bh) / 2.0f + T_PADP;           // 둘레에 수직 반높이
    float al = (ux * ex + uy * ey) * ph / un;               // 둘레 방향 기울기 성분
    if (al >  T_SLANT * ph) al =  T_SLANT * ph;
    if (al < -T_SLANT * ph) al = -T_SLANT * ph;
    float nxs = side ? (ux > 0 ? 1 : -1) : 0, nys = side ? 0 : (uy > 0 ? 1 : -1);
    float sx = nxs * ph + ex * al, sy = nys * ph + ey * al;
    float px[4] = {nx - hw * ex + sx, nx + hw * ex + sx, nx + hw * ex - sx, nx - hw * ex - sx};
    float py[4] = {ny - hw * ey + sy, ny + hw * ey + sy, ny + hw * ey - sy, ny - hw * ey - sy};
    float mnx = 1e9, mxx = -1e9, mny = 1e9, mxy = -1e9;
    for (int i = 0; i < 4; i++) { mnx = fminf(mnx, px[i]); mxx = fmaxf(mxx, px[i]); mny = fminf(mny, py[i]); mxy = fmaxf(mxy, py[i]); }
    float dx = 0, dy = 0;                                   // 화면 밖으로 나가면 안쪽으로 밀기
    if (mnx < T_EDGE) dx = T_EDGE - mnx; if (mxx > T_XMAX) dx = T_XMAX - mxx;
    if (mny < T_EDGE) dy = T_EDGE - mny; if (mxy > 479 - T_EDGE) dy = 479 - T_EDGE - mxy;
    int X[4], Y[4];
    for (int i = 0; i < 4; i++) { X[i] = lroundf(px[i] + dx); Y[i] = lroundf(py[i] + dy); }
    uint16_t c = red ? C_RED : C_BLACK;
#if T_RING
    // 흰 테두리: 이웃 숫자와 겹쳐도 경계가 보이게 칸을 2px 크게 흰색으로 먼저 칠함
    for (int k = 0; k < 4; k++) {}
#endif
    display.fillTriangle(X[0], Y[0], X[1], Y[1], X[2], Y[2], c);
    display.fillTriangle(X[0], Y[0], X[2], Y[2], X[3], Y[3], c);
    drawCentered(buf, lroundf(nx + dx), lroundf(ny + dy), &SqTodayDigits, C_WHITE);
  }

  // 월 숫자
  for (int m = 1; m <= 12; m++) {
    float px, py; rp(A - M_IN, B - M_IN, m * 30.0f, px, py);
    char buf[3]; snprintf(buf, sizeof buf, "%d", m);
#if MONTH_OUTLINE_OTHERS == 1
    if (m != month) {   // v1.4: 이번 달이 아닌 달은 속 빈 검정 외곽선 (외곽선 글꼴 → 원래 글꼴을 흰색으로)
      drawOutlined(buf, lroundf(px), lroundf(py), &SqMonthRing, &SqMonthDigits, C_BLACK);
      continue;
    }
#elif MONTH_OUTLINE_OTHERS == 2
    if (m != month) {   // v1.5: 이번 달이 아닌 달은 외곽선 없이 50% 회색 (바둑판 디더링, 시안 G2)
      drawGray(buf, lroundf(px), lroundf(py), &SqMonthDigits);
      continue;
    }
#elif MONTH_OUTLINE_OTHERS == 3
    if (m != month) {   // v1.5: 이번 달이 아닌 달은 10% 작은 글꼴(47px)로 25% 옅은 회색, 외곽 보정 없음 (시안 L2)
      drawGray(buf, lroundf(px), lroundf(py), &SqMonthSmall, true);
      continue;
    }
#endif
    drawCentered(buf, lroundf(px), lroundf(py), &SqMonthDigits, C_BLACK);
  }

  // 바늘
#if MONTH_HAND_SMOOTH
  float monthDeg = (month + (mday - 1) / (float)dim) * 30.0f;
#else
  float monthDeg = month * 30.0f;
#endif
  float dayDeg = phiAt(mday / 31.0f);
  auto reach = [](float deg, float a, float b) {
    float x, y; rp(a, b, deg, x, y);
    return sqrtf((x - CX) * (x - CX) + (y - CY) * (y - CY));
  };
  const float mLen = reach(monthDeg, A - M_IN - 30, B - M_IN - 30) * HAND_K;
  const float dLen = reach(dayDeg,   A - 22,        B - 22)        * HAND_K;
#if H_STYLE == 0
  sword(monthDeg, mLen, 24, 8, C_BLACK);
  sword(dayDeg,   dLen, 26, 7, C_BLACK);
  display.fillCircle(CX, CY, 9, C_BLACK);
  display.fillCircle(CX, CY, 3, C_WHITE);
#else
  // H_STYLE 1: 도핀 한면 흰색 / 2: 도핀 검정+흰 능선 / 3: 넓은 칼(월) + 도핀(일), 한면 흰색 / 4: 1과 같고 일침 흰 면을 빨강
  int shM = H_STYLE == 3 ? 1 : 0;
  int fcM = H_STYLE == 2 ? 0 : 1, fcD = H_STYLE == 2 ? 0 : (H_STYLE == 4 ? 2 : 1);
#ifdef H_FM
  fcM = H_FM; fcD = H_FD;
#endif
  float hwM = H_STYLE == 3 ? 10.0f : H_HWM;
  gsHand(monthDeg, mLen * 1.02f, H_TAIL, hwM, shM, fcM, H_WPM);
  gsHand(dayDeg,   dLen,         H_TAIL + 2, H_HWD, 0, fcD, H_WPD);
  display.fillCircle(CX, CY, 8, C_BLACK);
  display.fillCircle(CX, CY, 3, C_WHITE);
#endif
}

}  // namespace sqface
