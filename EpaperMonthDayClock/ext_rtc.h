// SPDX-License-Identifier: GPL-3.0-or-later
// Copyright (c) 2026 MANTIS — MANTIS e-Paper Calendar

#pragma once
// ============================================================
//  외부 RTC DS3231 (ZS-042 모듈) — v1.4
//
//  - VCC 는 GPIO0(HAT PWR 와 공용). 깨어 있을 때만 전원이 들어가고, 잠든 동안은 CR2032 로 시간을 지킨다.
//  - I2C: SDA GPIO20 / SCL GPIO21 (모듈의 4.7k 풀업도 VCC 에서 받으므로 잠든 동안은 꺼짐)
//  - 시각은 UTC 로 저장한다 (시간대는 화면 표시 때만 적용).
//  - 상태 레지스터 OSF(발진 정지) 가 1 이면 시간이 무효 → 쓰지 않음. 새로 기록하면 OSF 를 지움.
//  - 라이브러리 없이 Wire 만 사용.
// ============================================================
#include <Wire.h>

static bool g_extRtcPresent = false;   // 이번에 깨어났을 때 응답했는가
static bool g_extRtcValid   = false;   // 시간이 유효했는가 (OSF=0, 2024년 이후)

#if RTC_DS3231 && PIN_EPD_PWR >= 0
#define DS3231_ADDR 0x68

static void epdPower(bool on);   // 본문에 정의 (GPIO0 = HAT PWR = RTC VCC)

static uint8_t bcd2bin(uint8_t v) { return (v >> 4) * 10 + (v & 0x0F); }
static uint8_t bin2bcd(uint8_t v) { return ((v / 10) << 4) | (v % 10); }

// 1970-01-01 부터의 날 수 (그레고리력, H. Hinnant 알고리즘) — TZ 와 무관한 UTC 계산
static int32_t daysFromCivil(int y, int m, int d) {
  y -= m <= 2;
  const int era = (y >= 0 ? y : y - 399) / 400;
  const unsigned yoe = (unsigned)(y - era * 400);
  const unsigned doy = (153 * (m + (m > 2 ? -3 : 9)) + 2) / 5 + d - 1;
  const unsigned doe = yoe * 365 + yoe / 4 - yoe / 100 + doy;
  return era * 146097 + (int32_t)doe - 719468;
}

static bool rtcBusBegin() {
  epdPower(true);                       // RTC VCC ON (HAT 도 함께 켜짐)
  delay(5);
  Wire.begin(PIN_RTC_SDA, PIN_RTC_SCL, 100000);
  Wire.setTimeOut(20);
  Wire.beginTransmission(DS3231_ADDR);
  return Wire.endTransmission() == 0;
}

// 잠들기 전에 I2C 핀을 입력으로 풀어 꺼진 RTC 로 전류가 새지 않게 한다
static void rtcBusEnd() {
  Wire.end();
  pinMode(PIN_RTC_SDA, INPUT);
  pinMode(PIN_RTC_SCL, INPUT);
}

static bool rtcReadRegs(uint8_t reg, uint8_t* buf, uint8_t n) {
  Wire.beginTransmission(DS3231_ADDR);
  Wire.write(reg);
  if (Wire.endTransmission(false) != 0) return false;
  if (Wire.requestFrom((uint8_t)DS3231_ADDR, n) != n) return false;
  for (uint8_t i = 0; i < n; i++) buf[i] = Wire.read();
  return true;
}

// DS3231 시각을 읽어 epoch(UTC 초)로. 실패·무효면 0
static time_t extRtcRead() {
  g_extRtcPresent = g_extRtcValid = false;
  time_t out = 0;
  if (rtcBusBegin()) {
    g_extRtcPresent = true;
    uint8_t st, r[7];
    if (rtcReadRegs(0x0F, &st, 1) && !(st & 0x80) && rtcReadRegs(0x00, r, 7)) {
      const int sec = bcd2bin(r[0] & 0x7F), mi = bcd2bin(r[1] & 0x7F), hr = bcd2bin(r[2] & 0x3F);
      const int d = bcd2bin(r[4] & 0x3F), m = bcd2bin(r[5] & 0x1F);
      const int y = 2000 + bcd2bin(r[6]) + ((r[5] & 0x80) ? 100 : 0);
      if (m >= 1 && m <= 12 && d >= 1 && d <= 31 && hr < 24 && mi < 60 && sec < 60)
        out = (time_t)daysFromCivil(y, m, d) * 86400 + hr * 3600 + mi * 60 + sec;   // UTC
      if (out < 1704067200) out = 0;                 // 2024-01-01 이전은 무효
    }
    g_extRtcValid = out > 0;
    LOG("[DS3231] present, %s\n", g_extRtcValid ? "time valid" : "time INVALID (OSF / not set)");
  } else {
    LOG("[DS3231] not found\n");
  }
  rtcBusEnd();
  epdPower(false);
  return out;
}

// epoch(UTC 초)를 DS3231 에 기록하고 OSF 를 지움
static bool extRtcWrite(time_t utc) {
  bool ok = false;
  if (rtcBusBegin()) {
    struct tm t; gmtime_r(&utc, &t);
    const int yy = t.tm_year + 1900;
    Wire.beginTransmission(DS3231_ADDR);
    Wire.write(0x00);
    Wire.write(bin2bcd(t.tm_sec));
    Wire.write(bin2bcd(t.tm_min));
    Wire.write(bin2bcd(t.tm_hour));
    Wire.write(t.tm_wday + 1);
    Wire.write(bin2bcd(t.tm_mday));
    Wire.write(bin2bcd(t.tm_mon + 1) | (yy >= 2100 ? 0x80 : 0));
    Wire.write(bin2bcd(yy % 100));
    ok = Wire.endTransmission() == 0;
    Wire.beginTransmission(DS3231_ADDR);       // 제어: 발진 ON(EOSC=0), 사각파 끔(INTCN=1)
    Wire.write(0x0E); Wire.write(0x1C);
    Wire.write(0x00);                          // 상태: OSF 지움, 32kHz 출력 끔(전지 절약)
    ok = (Wire.endTransmission() == 0) && ok;
    g_extRtcPresent = true;
    g_extRtcValid = ok;
  }
  LOG("[DS3231] write %s\n", ok ? "ok" : "failed (not found)");
  rtcBusEnd();
  epdPower(false);
  return ok;
}
#else
static time_t extRtcRead() { return 0; }
static bool   extRtcWrite(time_t) { return false; }
#endif
