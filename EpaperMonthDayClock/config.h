// SPDX-License-Identifier: GPL-3.0-or-later
// Copyright (c) 2026 MANTIS — MANTIS e-Paper Calendar

#pragma once
#define FW_VERSION "1.5"
// ============================================================
//  사용자 설정
// ============================================================

// ---- Wi-Fi (2.4 GHz 전용, ESP32-C3는 5 GHz 미지원) ----
// 비워 두면 처음 켤 때 화면에 QR 코드가 뜨고 스마트폰으로 설정한다 (권장).
// 여기에 적으면 스마트폰 설정값이 없을 때의 기본값으로 쓰인다.
#define WIFI_SSID      ""
#define WIFI_PASS      ""

// ---- Wi-Fi 설정 모드 ----
#define SETUP_PORTAL_TIMEOUT_SEC  180   // 3분 동안 입력 없으면 달력 화면으로 전환 (대기 중에는 절전 안 함)
#define PIN_USER_BTN   5                // 사용자 버튼 (GPIO5 ─ 스위치 ─ GND, 1MΩ 풀업). -1 = 없음
                                        //   짧게: 시간 동기화 + 화면 갱신 / 3초: Wi-Fi 설정
#define USER_BTN_LONG_MS 3000
#define PIN_BOOT_BTN   9                // 예비: RESET 후 3초 안에 BOOT 1초 → Wi-Fi 설정
#define PIN_LED        8                // SuperMini 온보드 LED (-1 = 사용 안 함)
#define LED_ACTIVE_LOW 1

// ---- 시간대 / NTP ----
#define TZ_INFO        "KST-9"            // 한국 표준시 (UTC+9, 서머타임 없음)
// 상용 제품: pool.ntp.org 계열은 기본값으로 쓰지 말 것 (NTP Pool 벤더 정책)
#define NTP_SERVER_1   "time.google.com"
#define NTP_SERVER_2   "time.cloudflare.com"
#define NTP_SERVER_3   "time.windows.com"

// ---- 서버 공휴일 (선택) ----
// 공공데이터포털 "한국천문연구원_특일 정보" 활용신청 후 받은 "인코딩(Encoding)" 인증키.
// Wi-Fi 설정 화면에서도 입력할 수 있다. 둘 다 비면 내장 공휴일 표(holidays_kr.h)만 사용.
#define HOLIDAY_API_KEY ""

// ---- 동작 주기 ----
#define SYNC_INTERVAL_SEC   (7UL * 24UL * 3600UL)  // NTP 동기화 주기: 1주일
#define WAKE_MARGIN_SEC     30                     // 00:00:30 에 깨어남 (자정 직전 조기 기상 방지 여유)
#define FIRST_SYNC_RETRY_SEC (30UL * 60UL)         // 최초 시간 확보 실패 시 재시도 간격
#define WIFI_TIMEOUT_MS     15000
#define NTP_TIMEOUT_MS      15000

// ---- 패널 선택 ----
// 1 : 7.5inch e-Paper HAT (B) V2/V3  800x480  (현재 판매품, GxEPD2_750c_Z08)
// 0 : 7.5inch e-Paper HAT (B) V1     640x384  (구형, GxEPD2_750c)
#define EPD_PANEL_V2   1

// ---- 배선 (ESP32-C3 SuperMini → Waveshare HAT) ----
//  HAT 핀   SuperMini
//  VCC   -> 3V3
//  GND   -> GND
//  DIN   -> GPIO6   (MOSI)
//  CLK   -> GPIO4   (SCK)
//  CS    -> GPIO7
//  DC    -> GPIO1
//  RST   -> GPIO10
//  BUSY  -> GPIO3
//  PWR   -> GPIO0   (HAT Rev2.2 이상에만 있는 핀. 없으면 -1 로)
//  [버튼] GPIO5 ─ 스위치 ─ GND,  GPIO5 ─ 1MΩ ─ 3V3 (deep sleep 기상은 GPIO0~5만 가능)
//  [RTC DS3231 / ZS-042] VCC -> GPIO0 (HAT PWR와 공용: 깨어 있을 때만 전원), GND -> GND,
//                        SDA -> GPIO20, SCL -> GPIO21, CR2032 백업 필수 (충전 저항·LED 제거)
//  [전원] CR123A → LM66100(CE→VOUT, ST→GND) → 커패시터 → SuperMini 3V3 (5V 핀 아님)
// 피한 핀: GPIO2/8/9 (부트 스트래핑), GPIO8(온보드 LED)
#define PIN_EPD_SCK    4
#define PIN_EPD_MOSI   6
#define PIN_EPD_CS     7
#define PIN_EPD_DC     1
#define PIN_EPD_RST    10
#define PIN_EPD_BUSY   3
#define PIN_EPD_PWR    0      // -1 = 사용 안 함

// ---- 외부 RTC (v1.4) ----
// 1: DS3231 을 깨어날 때마다 읽어 시계를 맞추고, NTP·휴대폰으로 시간을 받을 때 DS3231 에 기록한다.
//    RTC 가 없거나(응답 없음) 시간이 무효(전지 빠짐, OSF)면 내부 시계로 기존처럼 동작한다.
//    RTC 전원은 PIN_EPD_PWR(GPIO0) 에서 받으므로 PIN_EPD_PWR 가 -1 이면 RTC 도 쓸 수 없다.
#define RTC_DS3231     1
#define PIN_RTC_SDA    20
#define PIN_RTC_SCL    21

// ---- USB 연결 중 깨어 있기 (v1.4) ----
// 1: PC 등 USB 호스트에 연결돼 있으면 deep sleep 하지 않고 깨어 있다가 (자정 갱신·버튼은 그대로 동작)
//    USB 를 빼면 남은 시간만큼 원래대로 deep sleep 한다.
//    판단 기준은 USB 데이터 신호(SOF)라서 충전 전용 어댑터에 꽂으면 "연결 안 됨"으로 보고 평소처럼 잔다.
#define USB_STAY_AWAKE 1

// ---- 휴대폰으로 시계 맞추기 (v1.4) ----
// 1: 설정 화면(QR)으로 휴대폰이 설정 페이지에 들어오면 휴대폰의 현재 시각·시간대를 받아 시계를 맞춘다.
//    Wi-Fi 가 없어도 버튼 3초 → QR → 페이지 열기 → [Exit] 로 언제든 다시 맞출 수 있다.
#define PHONE_TIME_SET 1

// ---- 시계면 옵션 ----
// 다이얼: 바깥 트랙 = 일 눈금(31칸), 안쪽 = 월 숫자(12칸). 일 각도 day*360/31 → 31일이 맨 위.
// 월침 각도: 해당 월 숫자에 고정 (12월이 맨 위).
#define MONTH_INVERT_CURRENT 0   // 1: 이번 달 숫자를 검정 원으로 반전 표시
#define MONTH_HAND_SMOOTH 0   // 0: 월침을 해당 월 숫자에 고정 (1이면 날짜 진행에 따라 다음 달 쪽으로 이동)

// ---- 화면 스타일 ----
// 0 : 기존 원형 다이얼 (FreeSans 글꼴, 매끈한 선)
// 1 : 도트 매트릭스 (200x120 논리 화면을 4px 둥근 점으로, 선·글자 2점 굵기)
// 2 : 사각 다이얼 (v1.3) — 직사각형 둘레 날짜 + 평행사변형 오늘 칸 + 큰 굵은 월 숫자,
//     토요일은 속 빈 빨강 외곽선 숫자, 오른쪽 요일 글자 약 30% 확대  ← 기본
#define CAL_STYLE 2

// 사각 다이얼(CAL_STYLE 2)에서 이번 달이 아닌 월 숫자 (이번 달은 항상 검정으로 채움)
//   0 = 모두 검정으로 채움 (v1.3)
//   1 = 약 1.5px 검정 외곽선만 (v1.4, 시안 M1)
//   2 = 외곽선 없이 50% 회색 (검정 점 바둑판 디더링) (시안 G2)
//   3 = 10% 작은 숫자, 25% 옅은 회색 (한 점 찍고 한 점 비움, 줄마다 엇갈림) (v1.5 기본, 시안 L2)
#define MONTH_OUTLINE_OTHERS 3

// 오른쪽 큰 날짜 숫자: 1 = 고해상도 전용 글꼴(BigDigits.h, 매끈함), 0 = 24pt 글꼴 3배 확대(계단 보임)
#define BIG_DATE_HIRES 1

// ---- 버튼 기상 안내 ----
// 1 : 사이드 버튼을 짧게 눌러 깨우면 "UPDATING" 화면을 먼저 띄우고, 동기화 후 캘린더로 다시 그림
//     (3색 패널은 부분 갱신이 없어 전체 갱신이 1번 더 들어감: 버튼 1회 ≈ 35~45초)
// 0 : 바로 동기화 + 캘린더 갱신 (기존 동작)
// 자정 타이머 기상에는 영향 없음
#define BUTTON_BUSY_SCREEN 1

// 시리얼 로그
#define DEBUG_SERIAL   1

// ---- Wi-Fi 없는 테스트 모드 ----
// 1: Wi-Fi 설정 화면과 NTP 동기화를 모두 건너뛰고, 전원을 처음 켜거나 RESET 할 때
//    test_time.h 의 TEST_EPOCH_UTC(빌드할 때 PC 시각으로 생성)로 시계를 맞춘다.
//    deep sleep 동안은 내부 RTC로 시간이 계속 흐른다. RESET 하면 빌드 시각으로 되돌아간다.
// 0: 원래 동작 (제품용)
#define OFFLINE_TEST   0
