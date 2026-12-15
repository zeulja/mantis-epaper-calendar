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

namespace sqface {

#ifndef V_WH
#define V_WH 1.0f
#endif
#ifndef V_CX
#define V_CX 240
#define V_CY 240
#define V_A 212.0f
#define V_B 212.0f
#define V_DIV 11.0f
#define V_PW 52.0f
#define V_PH 18.0f
#define V_MR 132.0f
#define V_HR 22.0f
#endif
static const int   CX = V_CX, CY = V_CY;
static const float A = V_A, B = V_B;   // 일 숫자 중심이 놓이는 직사각형 (반폭, 반높이)
static const float DIV = V_DIV;    // 구분선: 둘레 ±11px
static const float PW = V_PW;     // 오늘 칸 평행사변형 폭 (둘레 방향)
static const float PH = V_PH;     // 오늘 칸 반높이 (둘레에 수직)
static const float M_IN = 80.0f;   // 월 숫자: 둘레에서 안쪽으로 80px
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
    arcLen[i] = arcLen[i - 1] + sqrtf(V_WH * V_WH * (x - px) * (x - px) + (y - py) * (y - py));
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
static void drawGray(const char* s, int x, int y, const GFXfont* f, bool faint = false) {
  int16_t x1, y1; uint16_t w, h;
  display.setFont(f); display.setTextSize(1);
  display.getTextBounds(s, 0, 0, &x1, &y1, &w, &h);
  const int ox = x - (int)w / 2, oy = y - (int)h / 2;   // 글자 상자 왼쪽 위
  GFXcanvas1 cv(w, h);                                   // 52px 두 자리 ≈ 60x40 → 약 300바이트, 그릴 때만
  if (!cv.getBuffer()) { drawCentered(s, x, y, f, C_BLACK); return; }   // 메모리 부족: 그냥 검정
  cv.fillScreen(0); cv.setFont(f); cv.setTextColor(1); cv.setCursor(-x1, -y1); cv.print(s);
  for (int j = 0; j < (int)h; j++)
    for (int i = 0; i < (int)w; i++)
      if (cv.getPixel(i, j)) {
        const int X = ox + i, Y = oy + j;
        const bool on = faint ? ((Y & 1) == 0 && ((X + (Y >> 1)) & 1) == 0)
                              : ((X + Y) & 1) == 0;
        if (on) display.drawPixel(X, Y, C_BLACK);
      }
}

static bool isSaturdayOnly(int y, int m, int d, int wd) {   // 공휴일이 아닌 토요일
  return wd == 6 && holidayIndex(y, m, d) < 0;
}

static void drawFace(const struct tm& t) {
  const int year = t.tm_year + 1900, month = t.tm_mon + 1, mday = t.tm_mday;
  const int dim = daysInMonth(year, month);
  buildArc();

  for (int d = 1; d <= 31; d++) {
    const float f0 = (d - 0.5f) / 31.0f;
    const int wd = ((t.tm_wday - (mday - d)) % 7 + 7) % 7;
    const bool red = d <= dim && isRedDay(year, month, d, wd);
    float nx, ny; rp(A, B, phiAt(d / 31.0f), nx, ny);

    if (d == mday) {   // 오늘 칸: 점대칭 평행사변형
      float vx = nx - CX, vy = ny - CY, vl = sqrtf(vx * vx + vy * vy);
      float ux = vx / vl, uy = vy / vl;
      bool side = fabsf(fabsf(vx) - A) < 0.5f;            // 왼쪽/오른쪽 변 위
      float ex = side ? 0 : 1, ey = side ? 1 : 0;         // 둘레 방향
      float un = side ? fabsf(ux) : fabsf(uy);
      float hw = PW / 2, sx = ux * PH / un, sy = uy * PH / un;
      int X0 = lroundf(nx - hw * ex + sx), Y0 = lroundf(ny - hw * ey + sy);
      int X1 = lroundf(nx + hw * ex + sx), Y1 = lroundf(ny + hw * ey + sy);
      int X2 = lroundf(nx + hw * ex - sx), Y2 = lroundf(ny + hw * ey - sy);
      int X3 = lroundf(nx - hw * ex - sx), Y3 = lroundf(ny - hw * ey - sy);
      uint16_t c = red ? C_RED : C_BLACK;
      display.fillTriangle(X0, Y0, X1, Y1, X2, Y2, c);
      display.fillTriangle(X0, Y0, X2, Y2, X3, Y3, c);
    }
    // d-1 과 d 사이 구분선 (오늘 칸 양옆은 생략)
    if (V_DIV > 0 && d != mday && d != mday % 31 + 1) {
      float q = phiAt(f0), x0, y0, x1, y1;
      rp(A + DIV, B + DIV, q, x0, y0);
      rp(A - DIV, B - DIV, q, x1, y1);
#ifdef V_DIVSIDE
      float mx, my; rp(A, B, q, mx, my);
      if (fabsf(fabsf(my - CY) - B) > 0.5f)
#endif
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
    if (d == mday)                                   drawCentered(buf, x, y, &SqDayDigits, C_WHITE);
    else if (isSaturdayOnly(year, month, d, wd))     drawOutlined(buf, x, y, &SqDaySatDigits, &SqDayDigits, C_RED);
    else                                             drawCentered(buf, x, y, &SqDayDigits, red ? C_RED : C_BLACK);
  }

  // 월 숫자
  for (int m = 1; m <= 12; m++) {
    float px, py; rp(V_MR, V_MR, m * 30.0f, px, py);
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
  sword(monthDeg, reach(monthDeg, V_MR - 30, V_MR - 30) * HAND_K, 24, 8, C_BLACK);
  sword(dayDeg,   reach(dayDeg,   A - V_HR,      B - V_HR)        * HAND_K, 26, 7, C_BLACK);
  display.fillCircle(CX, CY, 9, C_BLACK);
  display.fillCircle(CX, CY, 3, C_WHITE);
}

}  // namespace sqface
