# MANTIS 월침·일침 e-Paper 캘린더

ESP32-C3 SuperMini + Waveshare 7.5" e-Paper HAT (B) 로 만든 저전력 아날로그 캘린더입니다.
시계의 **시침 → 월침**, **분침 → 일침** 으로 바꿔 날짜를 보여 주고, 하루 한 번만 깨어나 CR123A 전지 하나로 오래 동작하도록 만들었습니다.

*A low-power analog-style calendar for ESP32-C3 + 7.5" 3-color e-paper: a month hand and a day hand instead of hour/minute hands.*

> **최종 릴리스 v1.8n** (2026-12-15) · 펌웨어 **v1.5** (보드에서 동작 확인) · ESP32 Arduino core **3.3.x** 에서 빌드 (4.0은 빌드 안 됨)
> 하드웨어: **CR123A → 커패시터 → SuperMini 3V3** (역류 방지 없음, USB는 배터리를 뺀 뒤에만), **DS3231 RTC(선택)**, 케이스 **v1.8n A형·B형** (18650·TP4056·전원 스위치 없음)

![캘린더 화면 미리보기](docs/images/preview_v1.5_2026-12-07.png)

| A형 (얇은 베젤) | B형 (두꺼운 프레임) |
|---|---|
| ![A형](hardware/enclosure_v1.8n/images/A_front.png) | ![B형](hardware/enclosure_v1.8n/images/B_front.png) |

| 문서 | 내용 |
|---|---|
| [케이스 v1.8n](hardware/enclosure_v1.8n/README.md) | A형·B형·금속 CNC 앞판 STL/STEP, CadQuery 원본, 출력할 부품 |
| [조립 설명서](hardware/enclosure_v1.8n/manual/index.html) | 10단계 (A·B·금속 앞판 공통, 내려받아 브라우저로 열기) |
| [제작 가이드 PPT](docs/MANTIS_ePaper_Calendar_Guide.pptx) | 스펙 · 부품 · 배선 · 소스 구조 흐름도 · 업로드 · 문제 해결 (케이스 슬라이드는 v1.7 기준) |
| [배선도](docs/images/wiring.png) | SuperMini · e-Paper HAT · 버튼 · RTC · 전원부 |
| [화면 시안](docs/screen_design/) | 펌웨어에 들어간 시안 + 다음 화면 시안(`next_gui_mockups_NOT_COMPILED`, 펌웨어 미반영) |
| [케이스 색 시안](docs/case_color/) | PLA Matte 색 조합, A형 금속·노랑 렌더 |
| [오픈소스 고지](THIRD_PARTY_NOTICES.md) | 포함된 라이브러리와 라이선스 |

## 저장소 구조

```
EpaperMonthDayClock/    펌웨어 v1.5 (Arduino 스케치)
tools/                  화면 미리보기·글꼴·공휴일 표·PPT 생성 도구
platformio.ini          PlatformIO 빌드 설정 (선택)
docs/                   가이드 PPT, 이미지, 변경 이력(changes/), 화면 시안, 색 시안
hardware/enclosure_v1.8n/
  A_thin_bezel/         A형 STL·STEP, cnc/ (금속 앞판 STEP + 전용 뒤판)
  B_thick_frame/        B형 STL·STEP (insert_option/ 포함)
  src/                  CadQuery 원본 (MANTIS_VARIANT=A|B, MANTIS_CNC=1)
  manual/               조립 설명서
```

## 버전 이력

| 버전 | 날짜 | 내용 |
|---|---|---|
| v1.0 | 2026-11-24 | 기본 기능: 월침·일침 다이얼, 자정 갱신 + 주 1회 NTP, RTC 오차 학습, QR Wi-Fi 설정, 서버 공휴일, GPL 고지 |
| v1.1 | 2026-11-30 | 도트 매트릭스 스타일 추가(`CAL_STYLE 1`, 옵션), 버튼 기상 시 "Updating..." 안내 화면, 31일 칸 래핑·동기화 실패 시 안내 화면 멈춤·메모리 부족 시 폴백 버그 수정. 기본 화면은 기존 스타일(`CAL_STYLE 0`)로 되돌림 |
| v1.1 hires | 2026-12-03 | 큰 날짜 숫자를 **고해상도 전용 글꼴**(`BigDigits.h`, 숫자 높이 약 102 px)로 교체(`BIG_DATE_HIRES 1`). Wi-Fi 없는 테스트 모드(`OFFLINE_TEST`) 추가, 배포 빌드는 정상 모드(`OFFLINE_TEST 0`) |
| v1.2 | 2026-12-04 | Wi-Fi 설정 화면 개선: 설정 대기 중 절전 안 함(deep sleep·모뎀 절전 끔), 대기 3분(조작하면 다시 3분) 후 달력 화면으로 전환, Wi-Fi 접속 정보는 항상 저장하고 지우지 않음 |
| v1.3 | 2026-12-06 | **사각 다이얼 화면**(`CAL_STYLE 2`, 기본): 직사각형 둘레 날짜 + 평행사변형 오늘 칸 + 큰 굵은 숫자, 토요일은 속 빈 빨강 외곽선(오른쪽 큰 날짜 포함), 요일 글자 약 30% 확대 |
| v1.4 | 2026-12-06 | 통합판: USB 연결 중 깨어 있기, 이번 달이 아닌 월 숫자 외곽선(시안 M1), **외부 RTC DS3231** 지원(없어도 동작), **Wi-Fi 없이 휴대폰 시각으로 시계 맞추기**. 전원 기준을 CR123A + LM66100으로 변경 |
| **v1.5** | **2026-12-07** | **최종 통합판**: 이번 달이 아닌 월 숫자를 외곽선 대신 **10% 작은 숫자(47 px) + 25% 옅은 점**(줄마다 엇갈린 디더링, 시안 L2)으로. 케이스 v1.5(배터리 칸 3 mm 보강)와 함께 배포 |
| 릴리스 v1.7 | 2026-12-09 | **펌웨어는 v1.5 그대로**. 하드웨어만 변경: LM66100 삭제(CR123A → 커패시터 → 3V3, USB는 배터리를 빼고 사용), 케이스 v1.7(얇은 베젤 좌우 4.6·위아래 13.2 mm, 175 × 127.5 × 32 mm, 탁상 받침대, USB-C 마개, RTC 딸깍 뚜껑, PBS-110 버튼, 분리형 배터리 칸) |
| **릴리스 v1.8n** | **2026-12-15** | **펌웨어는 v1.5 그대로**. 케이스 v1.8n: A형(얇은 베젤 175.2 × 118.7 × 32 mm) + A형 금속 CNC 앞판 옵션 + B형(두꺼운 프레임 192.5 × 127.5 × 32 mm, 뒤에서 M3 나사). 수납함·배터리 칸·받침대 공통. [hardware/enclosure_v1.8n](hardware/enclosure_v1.8n/README.md) |

자세한 변경 내용: [docs/changes/CHANGES_v1.5.txt](docs/changes/CHANGES_v1.5.txt) (이전: [v1.4](docs/changes/CHANGES_v1.4.txt), [v1.3](docs/changes/CHANGES_v1.3.txt), [v1.2](docs/changes/CHANGES_v1.2.txt))

### 기본 화면 (v1.5, `CAL_STYLE 2` 사각 다이얼, `face_square.h`)

미리보기: [preview_v1.5_2026-12-07.png](docs/images/preview_v1.5_2026-12-07.png), 토요일 예: [preview_v1.5_saturday.png](docs/images/preview_v1.5_saturday.png), 설정 화면: [preview_setup.png](docs/images/preview_setup.png) (펌웨어 코드를 PC에서 그대로 컴파일해서 그린 것, 실제 화면과 같음)

- **왼쪽 (480×480)**: 테두리 선 없는 직사각형 다이얼 (중심 240,240, 날짜 중심선 반폭 212 px)
  - 일 숫자 1~31: 직사각형 둘레를 31등분해 같은 간격으로 배치 (31일이 12시 자리, 1일부터 시계방향). FreeSansBold 27 px
  - 날짜 사이 짧은 구분선 (중심에서 뻗는 방향, 둘레 ±11 px)
  - **오늘 칸**: 숫자 중심 기준 **점대칭 평행사변형**(폭 52 px, 높이 36 px)을 채우고 흰 숫자. 윗변·아랫변은 둘레와 평행, 옆변은 중심→숫자 방향과 평행. 평일 검정, 토·일·공휴일 빨강. 오늘 칸 양옆 구분선은 생략
  - 월 숫자 1~12: 안쪽 직사각형(둘레에서 80 px 안쪽)의 m×30° 방향, FreeSansBold 52 px. **이번 달은 52 px 검정으로 채움, 나머지 달은 10% 작은 47 px 숫자를 25% 옅은 점으로** (v1.5, `MONTH_OUTLINE_OTHERS 3`, 글꼴 `SqMonthSmall`). 3색 패널에는 회색이 없어서 글자 안 픽셀 중 짝수 줄에서 한 점 찍고 한 점 비우고, 줄마다 반 칸씩 엇갈리게 찍음(외곽 보정 없음). 설정값 0 = 모두 채움(v1.3), 1 = 외곽선(v1.4), 2 = 50% 회색(시안 G2)
  - 바늘: 칼 모양 2개 (월침 → 월 숫자, 일침 → 오늘 칸), 모두 검정
  - 31일이 없는 달의 31일 자리에는 MANTIS 원형 심볼, 2월 29·30일 자리는 점
- **색**: 일요일·공휴일 빨강, **토요일(공휴일 아님)은 속 빈 빨강 외곽선 숫자**, 평일 검정. 토요일이 공휴일이면 빨강
  - 외곽선 그리기: 외곽선 글꼴을 빨강으로 그린 뒤 같은 자리에 원래 글꼴을 흰색으로 덮어 글자 속을 비움
- **오른쪽 패널**: 배치는 v1.2와 같음. 요일 글자만 약 30% 크게(FreeSansBold 31 px), 토요일이면 큰 날짜도 속 빈 빨강 외곽선(4 px)
- 글꼴은 `SquareFonts.h` (`tools/gen_square_fonts.py`로 생성, 숫자·대문자만이라 Flash 약 14 KB)

### 기존 원형 다이얼 (`CAL_STYLE 0`)

- **하나의 다이얼** (가는 선·일반 굵기 숫자, 바깥 → 안쪽): 일 칸 링(31칸, 칸마다 일 숫자) → 큰 월 숫자(1~12)
  - 31일 칸(12시 위)이 비는 달은 그 칸에 MANTIS 원형 심볼, 그 밖의 없는 날짜(2월 29·30일)는 빈 점
  - 월 숫자는 FreeSans 14.4pt (18pt의 80%, `FreeSans14pt_digits.h`, `tools/make_gfx_font.py`로 생성)
  - **오늘 칸은 반전 표시**: 검정 바탕 + 흰 숫자, 토·일·공휴일이면 빨강 바탕 + 흰 숫자 
- **바늘은 모두 검정**: 월침은 짧고 굵게(월 숫자를 가리킴, 해당 월에 고정), 일침은 월침과 같은 폭으로 길게(일 칸 링 바로 앞까지)
- **빨강 = 토요일·일요일·공휴일** (일 숫자, 큰 날짜, 요일). 시계의 선(테두리·눈금·바늘)은 모두 검정
  - 공휴일 표 `holidays_kr.h`: 2026~2040년, 음력(설·부처님오신날·추석) + 대체공휴일(2023 개정 규칙) 포함
  - 2026-06-03 지방선거일 포함. 이후 선거일·임시공휴일은 `tools/gen_holidays.py`의 `EXTRA`에 넣고 다시 생성
  - 표 범위 밖 연도는 양력 고정 공휴일만 표시
- 이번 달 숫자 반전은 기본 꺼짐 (`config.h`의 `MONTH_INVERT_CURRENT 1`로 켜기)
- 오른쪽 요일 아래에 한 줄로 작게 "Designed by" + MANTIS 로고(56px) (`logo_mantis.h`, 원본 `assets/mantis_logo.png`)
- 오른쪽: 연도 / 월 / 큰 날짜 / 요일 / 공휴일 이름 / Designed by MANTIS / 동기화 상태
- **큰 날짜 숫자 (v1.1 hires~)**: 고해상도 전용 비트맵 글꼴 `BigDigits.h` (Arial Bold 140 px 기준, 실제 숫자 높이 약 102 px, 숫자 0~9만). 24pt 글꼴을 3배 확대할 때 생기던 계단이 없음
  - `config.h` 의 `BIG_DATE_HIRES 1` (기본). `0`이면 예전 방식(FreeSansBold24pt × 3)
  - 글꼴을 바꾸려면 Windows에서 `tools/make_big_digits.ps1 -Font "Arial" -Px 140` 로 다시 생성 (Flash 약 8 KB)

## 화면 스타일 (`config.h` 의 `CAL_STYLE`)

| 값 | 스타일 | 미리보기 |
|---|---|---|
| 0 | 기존 원형 다이얼: FreeSans 글꼴, 매끈한 선, 고해상도 큰 날짜 | `preview_2026-11-21.png` |
| 1 | 도트 매트릭스: 200×120 논리 화면을 4px 둥근 점으로 찍음. 선·글자는 점 2개 굵기, 일 숫자(1~31)는 3×5 점 숫자. 글꼴은 GFX 기본 5×7만 사용 (`face_dot.h`) | `preview_dot_2026-11-21.png` |
| **2 (기본, v1.3~)** | **사각 다이얼**: 위 "기본 화면" 설명 (`face_square.h`, `SquareFonts.h`) | `preview_v1.5_2026-12-07.png` |

- 도트 스타일에서는 공휴일 이름이 12자를 넘으면 짧은 이름(`HOL_SHORT`)으로, 하단은 `SYNC MM/DD` 한 줄(실패 시 빨간 `SYNC FAILED` + `HOLD BTN 3S`)
- 다이얼 구성(일 칸 링 → 월 숫자, 월침·일침, 오늘 칸 반전, 31일 칸 MANTIS 심볼)은 0·1 스타일 공통. 토요일 외곽선과 요일 확대는 스타일 2에서만

## 동작

| 시점 | 동작 |
|---|---|
| 처음 전원 | Wi-Fi + NTP로 시간 확보 → 화면 그림 → 다음 자정까지 deep sleep (실패하면 30분마다 재시도) |
| 매일 00:00:30 | 깨어남 → 날짜 바뀌었으면 화면 갱신(약 20초) → 다음 자정까지 deep sleep |
| 마지막 동기화 후 7일 경과 | 그날 자정 기상 때 NTP 동기화 먼저 (실패하면 다음 날 자정 재시도, 화면 하단에 빨간 표시) |
| Wi-Fi 설정 화면 (v1.2) | 절전 없이 대기. 3분 동안 조작이 없으면 달력 화면으로 전환 → 평소처럼 자정마다 갱신 |
| USB 호스트 연결 중 (v1.4) | deep sleep 하지 않고 깨어 있음. 자정 갱신·버튼은 그대로. USB를 빼면 남은 시간만큼 deep sleep |

### USB 연결 중 깨어 있기 (v1.4, `USB_STAY_AWAKE 1`)

- 잠들 차례가 되면 USB 연결을 확인(`HWCDC::isPlugged()`)해서, 연결돼 있으면 잠들지 않고 `loop()` 에서 기다림
  - 다음 자정(또는 재시도 시각)이 되면 깨어난 것과 같은 흐름(`runCycle()`)을 다시 실행
  - 버튼을 누르면 deep sleep 기상과 똑같이 짧게 = 새로고침, 3초 = 설정 화면
  - USB를 빼면(약 1초) 다음 갱신까지 남은 시간만큼 deep sleep
- 시리얼 로그가 계속 보이고, 업로드할 때 BOOT/RESET 을 누를 필요가 줄어듦
- **판단 기준은 USB 데이터 신호(SOF)** 라서 PC·노트북처럼 데이터가 오가는 USB 에서만 동작. 충전 전용 어댑터·보조배터리에 꽂으면 "연결 안 됨"으로 보고 평소처럼 잠듦
- 깨어 있던 기간이 섞이면 다음 동기화 때 내부 RTC 오차율 학습은 건너뜀

### 외부 RTC DS3231 (v1.4, `RTC_DS3231 1`, `ext_rtc.h`)

| 항목 | 내용 |
|---|---|
| 모듈 | DS3231 (ZS-042) + **CR2032 필수**. 모듈의 충전 저항(또는 다이오드)과 전원 LED는 떼어 냄 |
| 배선 | VCC → **GPIO0** (HAT PWR 와 공용), GND → GND, SDA → **GPIO20**, SCL → **GPIO21** |
| 전원 | GPIO0 이 HIGH 인 동안(깨어 있을 때)만 켜짐. 잠든 동안은 CR2032 가 약 3 µA 로 시간을 지킴 (3V3 에 상시 연결하면 약 0.1 mA) |
| 읽기 | 깨어날 때마다 DS3231 시각(UTC)으로 시계를 맞춤 → 내부 RTC 오차 보정 불필요, ±2 ppm (하루 약 0.2초) |
| 쓰기 | NTP 동기화 성공·휴대폰 시각 설정 때 기록, OSF(발진 정지 표시) 지우고 32 kHz 출력 끔 |
| 없을 때 | 응답이 없거나 시간이 무효(OSF=1, 전지 빠짐)면 v1.3 과 같이 내부 RTC + 오차율 학습으로 동작 |
| 화면 | 오른쪽 아래 상태 줄: `SYNC on 11/16  DS3231` / `TIME from DS3231` / 실패 시 끝에 ` RTC` |

- 라이브러리 없이 `Wire` 만 사용. 잠들기 전에 SDA/SCL 을 입력으로 풀어 꺼진 RTC 로 전류가 새지 않게 함
- Wi-Fi 정보가 없어도 DS3231 시각이 유효하면 설정 화면 없이 바로 달력을 표시 (배터리를 갈아 끼워도 날짜 유지)

### RTC 보정 방식
SuperMini에는 32 kHz 크리스털이 없어 deep sleep 중 내부 RC 클럭으로 시간을 셉니다. 이 클럭은 오차가 꽤 커서(수백~수천 ppm, 하루 수십 초~수 분) 단순히 1주일에 한 번 맞추기만 하면 주말쯤엔 자정 갱신이 몇 분씩 어긋날 수 있습니다. 그래서:

1. NTP 동기화 때 "RTC가 센 시간 vs 실제 시간"을 비교해 **오차율(clockRatio)** 을 RTC 메모리에 학습
2. 잘 때 타이머를 `실제 원하는 시간 / clockRatio` 로 설정
3. 깨어나면 시스템 시계에 `(clockRatio − 1) × 잔 시간` 만큼 보정 적용
4. 자정 직전(23:59:xx)에 일찍 깼다면 화면은 그대로 두고 남은 시간만 더 잠

첫 1주일은 학습 전이라 오차가 남고, 두 번째 동기화부터 정확해집니다. 화면 하단에 `rtc +NNNNppm` 으로 학습된 값이 표시됩니다.
DS3231 이 달려 있으면(v1.4) 깨어날 때마다 DS3231 시각을 쓰므로 이 보정은 RTC 가 없을 때의 예비 수단입니다.

## Wi-Fi 설정 (스마트폰 + QR 코드)

키패드 없이 스마트폰으로 설정합니다. 화면 안내는 모두 영어입니다.

1. 처음 켜면(저장된 Wi-Fi 없음) 화면에 **QR 코드와 설정용 Wi-Fi 이름(MANTIS-CAL-xxxx)/비밀번호**가 표시됨
2. 휴대폰 카메라로 QR을 찍으면 설정용 Wi-Fi에 바로 접속 → 설정 페이지가 자동으로 열림 (안 열리면 브라우저에서 `192.168.4.1`)
3. **Configure WiFi** → 집 Wi-Fi 선택, 비밀번호 입력(필요하면 공휴일 API 키도) → **Save**
4. **Save** 를 누르면 Flash(NVS)에 저장하고 바로 시간 동기화 후 캘린더 표시

- 설정용 Wi-Fi 이름/비밀번호는 기기 MAC 주소로 만들어서 기기마다 다르고 항상 같음

### Wi-Fi 없이 휴대폰으로 시계 맞추기 (v1.4, `PHONE_TIME_SET 1`)

1. 처음 켤 때(또는 버튼 3초) 나오는 QR 을 휴대폰으로 찍어 설정 페이지를 엶
2. 페이지가 열리면 휴대폰 브라우저가 **현재 시각과 시간대를 자동으로 보내 시계를 맞춤** → 페이지에 `Clock set: 2026-12-06 14:23 (KST-9)` 표시 (`Set clock from this phone` 버튼으로 다시 보낼 수 있음)
3. Wi-Fi 가 없으면 **[Exit]** → 바로 달력 표시. Wi-Fi 가 있으면 평소처럼 Configure WiFi → Save
4. DS3231 이 있으면 받은 시각을 DS3231 에도 기록

- 원리: 설정 페이지에 넣은 스크립트(`phone_time_js.h`)가 `/settime?t=<UTC ms>&z=<분>` 요청을 보냄 (`handleSetTime()`)
- 시간대는 NVS(`cfg/tz`)에 저장. UTC+9 는 `KST-9`, 그 밖에는 고정 오프셋(서머타임 자동 전환 없음)
- Wi-Fi 정보가 없어도 시각을 알고 있으면 자정마다 정상 갱신하고 NTP 는 시도하지 않음. 상태 줄은 `TIME set by phone 12/06`
- DS3231 이 없으면 내부 RTC 오차(하루 수십 초~수 분)가 쌓이므로 가끔 버튼 3초 → QR → 페이지 열기로 다시 맞춤

### 설정 화면 동작 (v1.2)

| 항목 | 동작 |
|---|---|
| 절전 | 설정 대기 중에는 **deep sleep 하지 않고**, Wi-Fi 모뎀 절전(`WiFi.setSleep(false)`)도 꺼서 휴대폰 접속이 끊기지 않음 |
| 대기 시간 | **3분** (`config.h` 의 `SETUP_PORTAL_TIMEOUT_SEC 180`). 설정 페이지를 조작하면 타이머가 다시 3분부터 시작 |
| 시간 초과 | "Setup timed out" 후 잠들지 않고 **달력 화면으로 전환** (저장된 Wi-Fi로 시간 동기화 → 달력 표시 → 자정마다 갱신) |
| 예외 | 저장된 Wi-Fi도 없고 시각도 모르는 첫 전원 상태(휴대폰 시각·DS3231 도 없음)에서 시간 초과 → 날짜를 알 수 없으므로 **"Clock not set"** 안내 후 버튼을 누를 때까지 대기 |
| 저장 | **Save** 하면 공유기 접속에 실패해도 저장 (다음 동기화 때 다시 시도) |
| 유지 | 시간 초과·취소 시 기존 저장값을 **지우지 않음** (`WiFi.disconnect(true, false)`) |

- 설정 화면 하단 안내: `No input for 3 minutes -> calendar screen.` (`preview_setup.png`)
- 저장된 Wi-Fi가 있는데 시간 동기화에 실패하면 "Wi-Fi / time sync failed" 안내 후 30분마다 재시도
- **다시 설정하기**: 사이드 버튼(GPIO5)을 **3초** 누름 (예비: RESET 후 LED가 켜진 3초 안에 BOOT 1초)
- 주간 동기화가 실패하면 캘린더 오른쪽 아래에 빨간 `SYNC FAILED` 와 `Hold button 3 s: Wi-Fi setup` 안내가 표시됨

## 사이드 버튼 (GPIO5)

| 조작 | 동작 |
|---|---|
| 짧게 | deep sleep에서 즉시 깨어나 **"Updating..." 안내 화면을 먼저 표시** → 시간 동기화 → 캘린더 다시 그림 (Wi-Fi 가 없으면 안내 화면 없이 바로 다시 그림) |
| 3초 | 설정 모드 (QR 화면): Wi-Fi 설정 또는 휴대폰 시각 맞추기 |

- 깨어난 원인을 구분: **타이머 기상(자정)** 은 안내 화면 없이 바로 갱신, **버튼 기상** 만 "Updating..." 화면을 띄움 (`preview_busy.png`, 도트 스타일은 `preview_dot_busy.png`)
- 3색 패널은 부분 갱신이 없어 안내 화면도 전체 갱신 1회(약 15~20초)가 더 들어감 → 버튼 1회에 약 35~45초. 끄려면 `config.h` 의 `BUTTON_BUSY_SCREEN 0`
- 배선: `GPIO5 ─ 버튼 ─ GND`, `GPIO5 ─ 1MΩ ─ 3V3` (선택: `GPIO5 ─ 100nF ─ GND`)
- deep sleep 기상은 GPIO0~5만 가능해서 GPIO5 사용 (0·1·3·4는 e-Paper, 2는 부팅 핀)
- 버튼으로 중간에 깨어나도 잠든 시간만큼 RTC 오차 보정을 적용
- `config.h`의 `WIFI_SSID`는 비워 두는 것을 권장 (적어 두면 저장값이 없을 때의 기본값으로 쓰임)

## 서버 공휴일 (선택)

내장 표만으로는 임시공휴일·선거일처럼 몇 주 전에 정해지는 날을 알 수 없어서, 서버에서 받아 보완합니다.

1. [공공데이터포털](https://www.data.go.kr/data/15012690/openapi.do) 회원가입 → "한국천문연구원_특일 정보" 활용신청 (자동승인)
2. 마이페이지에서 **일반 인증키(Encoding)** 복사 → Wi-Fi 설정 페이지의 *Holiday API key* 칸에 입력 (또는 `config.h` 의 `HOLIDAY_API_KEY`)
3. 동작: 매주 NTP 동기화로 Wi-Fi가 켜졌을 때, **달이 바뀌었으면 1회** 올해·내년 공휴일을 받아 Flash(NVS)에 저장
   - 서버 데이터가 있는 연도는 서버 우선, 없으면 내장 표
   - 실패하면 기존 저장값/내장 표 유지, 다음 주 동기화 때 재시도
   - 추가 소요 약 1~2초 (HTTP 2회), 전력 영향 무시할 수준
4. 키를 비워 두면 이 기능은 꺼지고 내장 표만 사용
5. 서버에만 있는 공휴일(임시공휴일)은 화면에 "PUBLIC HOLIDAY"로 표시 (한글 폰트 미사용)

## 배선

| HAT 핀 | SuperMini |
|---|---|
| VCC | 3V3 |
| GND | GND |
| DIN | GPIO6 |
| CLK | GPIO4 |
| CS | GPIO7 |
| DC | GPIO1 |
| RST | GPIO10 |
| BUSY | GPIO3 |
| PWR | GPIO0 (HAT Rev2.2 이상만. 없으면 `PIN_EPD_PWR -1`, 이때 RTC 도 못 씀) |
| (버튼) | GPIO5 ─ 버튼 ─ GND, GPIO5 ─ 1MΩ ─ 3V3 |

| RTC DS3231 (ZS-042) | SuperMini |
|---|---|
| VCC | GPIO0 (HAT PWR 와 공용) |
| GND | GND |
| SDA | GPIO20 |
| SCL | GPIO21 |

### 전원 (CR123A 직결 + 커패시터, 릴리스 v1.7)

```
CR123A (+) ──┬── 커패시터(+) ── SuperMini 3V3
CR123A (−) ──┴── 커패시터(−) ── SuperMini GND
```

- 배터리는 **3V3 핀**에 넣음 (5V 핀 아님: 보드 레귤레이터를 거치면 전압이 모자람). CR123A 는 3.0~3.2 V 라 ESP32-C3 정격(3.0~3.6 V) 안
- **역류 방지 회로 없음** (v1.7에서 LM66100 삭제). 배터리가 들어 있는 채로 USB 를 꽂으면 보드의 3.3 V 가 CR123A 로 거꾸로 흘러 들어감 (CR123A 는 충전하면 안 되는 1차 전지). 그래서 USB 는 **펌웨어 업데이트 때만, 배터리를 뺀 뒤에** 씀. 평소에는 케이스 옆면 USB 구멍을 마개(`2f_usb_plug`)로 막아 둠
- 커패시터: 6.3 V 이상 470~1000 µF (Wi-Fi 순간 전류 대비). 2.7 V 슈퍼커패시터는 사용 불가
- 전원 스위치 없음. 끌 때는 케이스 뒤 배터리 뚜껑을 열어 배터리를 뺌. 배터리 잔량 표시 없음
- 배선·조립 순서: 케이스 조립 설명서 (`enclosure v1.7 manual/index.html`)

전체 배선도(전원부·RTC 포함): `docs/wiring.png`

- HAT 뒷면 **Interface Config 스위치는 0 (4-line SPI)**
- GPIO2/8/9는 부트 스트래핑 핀이라 사용하지 않음
- GPIO20/21 은 원래 UART0 이지만 시리얼은 USB(CDC)를 쓰므로 RTC I2C 로 사용

## 빌드

### 빌드 환경 (반드시 확인)

| 항목 | 값 |
|---|---|
| ESP32 Arduino core | **3.3.x** (3.3.12에서 확인). **4.0은 빌드가 깨짐** — 보드 매니저에서 3.3.x로 고정 |
| 보드 | *ESP32C3 Dev Module* |
| FQBN | `esp32:esp32:esp32c3:CDCOnBoot=cdc,PartitionScheme=huge_app,FlashSize=4M` (배포 빌드는 `UploadSpeed=921600,CPUFreq=160,FlashFreq=80,FlashMode=qio` 도 지정) |
| 라이브러리 | **GxEPD2**, **Adafruit GFX Library**, **ArduinoJson (v7)**, **WiFiManager (tzapu)**. QR 코드는 스케치에 포함된 사본(`ricmoo_qrcode.*`, core 3.x의 `qrcode.h`와 이름 충돌 회피)을 쓰므로 QRCode 라이브러리는 설치하지 않음 |
| 라이브러리 위치 | Arduino 스케치북·`libraries` 폴더를 **OneDrive 밖**에 둘 것 (OneDrive 동기화 폴더에 있으면 파일 잠금·온라인 전용 파일 때문에 빌드 실패) |

**Arduino IDE**
1. 보드: *ESP32C3 Dev Module*, *USB CDC On Boot: Enabled*, *Flash Size: 4MB*
2. 위 라이브러리 설치
3. *Tools → Partition Scheme → Huge APP (3MB No OTA)* 선택 (OTA 미사용)
4. 업로드 (Wi-Fi는 처음 켤 때 스마트폰으로 설정)

**arduino-cli** (PC에서 배포용 바이너리 만들기)
```
arduino-cli compile --fqbn esp32:esp32:esp32c3:UploadSpeed=921600,CDCOnBoot=cdc,CPUFreq=160,FlashFreq=80,FlashMode=qio,FlashSize=4M,PartitionScheme=huge_app --build-path build EpaperMonthDayClock
```
- 빌드 전에 `config.h` 의 `OFFLINE_TEST` 가 0인지 확인. 결과 bin은 `build/` 에 생김 (`EpaperMonthDayClock.ino.bootloader.bin` 등 → 아래 이름으로 복사)

**PlatformIO**: 폴더 열고 `pio run -t upload` (v1.0 기준 빌드 확인: RAM 41%, Flash 40%. v1.2는 arduino-cli로만 확인)

### 바이너리 굽기 (둘 중 하나)

| 방법 | 파일 | 주소 |
|---|---|---|
| A. 합친 파일 1개 (새 보드 처음 굽기) | `MANTIS_calendar_merged_0x0.bin` | **0x0** |
| **B. 나눈 파일 4개 (업데이트, Wi-Fi 설정 유지)** | `bootloader_0x0.bin` | 0x0 |
| | `partitions_0x8000.bin` | 0x8000 |
| | `boot_app0_0xe000.bin` | 0xE000 |
| | `app_0x10000.bin` | 0x10000 |

- 합친 파일을 0x10000 등 다른 주소에 쓰거나, 나눈 파일 중 일부만 쓰면 부팅하지 않음
- 웹 도구(ESP Web Flasher 등)나 `esptool.py --chip esp32c3 write_flash 0x0 MANTIS_calendar_merged_0x0.bin` 사용
- Wi-Fi 접속 정보·시간대는 NVS(0x9000 영역)에 있음. **합친 파일(4 MB)은 NVS 까지 덮어써서 지워지므로, 이미 설정한 보드는 B(나눈 파일 4개)로 굽고** 전체 지우기(erase all)는 하지 말 것
- 예: `esptool.py --chip esp32c3 write_flash 0x0 bootloader_0x0.bin 0x8000 partitions_0x8000.bin 0xe000 boot_app0_0xe000.bin 0x10000 app_0x10000.bin`

### Wi-Fi 없는 테스트 모드 (`OFFLINE_TEST 1`)

- Wi-Fi 설정 화면과 NTP를 모두 건너뛰고, 빌드할 때의 PC 시각(`test_time.h` 의 `TEST_EPOCH_UTC`)으로 시계를 맞춤
- `tools/build_offline_test.ps1` 이 현재 시각(+60초)으로 `test_time.h` 를 만들고 컴파일
- 화면 하단에 `TEST MODE (no Wi-Fi)` 표시. RESET 하면 빌드 시각으로 되돌아감
- **배포용은 반드시 `OFFLINE_TEST 0`** (정상 모드)

패널이 구형 640×384(V1)면 `EPD_PANEL_V2 0`.

> deep sleep 중에는 USB 시리얼이 끊깁니다. 다시 업로드가 안 되면 BOOT(GPIO9) 누른 채 RESET. (v1.4 는 PC 에 연결돼 있으면 잠들지 않아 대개 바로 올라감)

## 저전력 팁 (배터리 수명을 좌우)

전력의 대부분은 **잠자는 동안의 대기 전류**입니다. 하루 한 번 화면 갱신(~20초)과 주 1회 Wi-Fi(~5초)는 상대적으로 작습니다.
CR123A(약 1500 mAh, 실사용 약 1300 mAh) 기준으로 대기 전류 30 µA면 약 3.5년, 50 µA면 약 2.4년, 100 µA면 약 1.3년입니다 (추정, 실측 필요).

1. **SuperMini의 빨간 전원 LED 제거** — 이것만으로 수 mA. 가장 큰 효과
2. CR123A 를 3V3 에 직결하므로 보드 레귤레이터는 쓰지 않음 (레귤레이터 대기 전류 없음). 전원 경로에 다른 부품이 없어 추가 소모 없음
3. HAT Rev2.2+는 PWR 핀으로 패널 전원 차단 (코드에 반영). DS3231 도 같은 GPIO0 에서 전원을 받아 잠든 동안 꺼짐 (CR2032 로 시간 유지)
4. 운영 시 `DEBUG_SERIAL 0`
5. 3색 패널은 저온(0℃ 이하)에서 갱신 불량이 생길 수 있음

## 파일

- `EpaperMonthDayClock/EpaperMonthDayClock.ino` — 펌웨어
- `EpaperMonthDayClock/config.h` — Wi-Fi, 핀, 주기, 화면 스타일, 테스트 모드 설정
- `EpaperMonthDayClock/BigDigits.h` — 큰 날짜용 고해상도 숫자 글꼴 (자동 생성, `tools/make_big_digits.ps1`)
- `EpaperMonthDayClock/test_time.h` — 테스트 모드 시각 (자동 생성, `tools/build_offline_test.ps1`)
- `EpaperMonthDayClock/ricmoo_qrcode.c/.h` — QR 코드 라이브러리 사본 (MIT, core 3.x 이름 충돌 회피)
- `EpaperMonthDayClock/holidays_kr.h` — 내장 공휴일 표 (자동 생성)
- `EpaperMonthDayClock/wifi_config.h` — Wi-Fi/API 키 NVS 저장, 설정용 AP 이름·비밀번호
- `EpaperMonthDayClock/holiday_server.h` — 서버 공휴일 받기/저장 (HTTP + ArduinoJson + NVS)
- `EpaperMonthDayClock/ext_rtc.h` — 외부 RTC DS3231 읽기/쓰기 (v1.4, Wire)
- `EpaperMonthDayClock/phone_time_js.h` — 설정 페이지에서 휴대폰 시각을 보내는 스크립트 (v1.4)
- `tools/gen_holidays.py` — 공휴일 표 생성기 (`pip install korean-lunar-calendar` 후 `python3 tools/gen_holidays.py 2026 2040 > EpaperMonthDayClock/holidays_kr.h`)
- `EpaperMonthDayClock/face_dot.h` — 도트 매트릭스 화면 (`CAL_STYLE 1`) + 버튼 기상 안내 화면
- `EpaperMonthDayClock/face_square.h` — 사각 다이얼 화면 (`CAL_STYLE 2`, v1.3~ 기본, v1.5 다른 달 옅은 점 `drawGray`)
- `EpaperMonthDayClock/SquareFonts.h` — 사각 다이얼·요일·토요일 외곽선 큰 날짜 글꼴 (자동 생성, `tools/gen_square_fonts.py <BigDigits.h> <출력>`, Linux FreeFont 필요)
- `tools/preview_square/` — 사각 다이얼 미리보기: `face_square.h`와 `drawSidePanel`을 PC에서 그대로 컴파일 (README.txt 참고)
- `tools/preview.py`, `tools/preview_setup.py` — 기존 스타일 캘린더 / Wi-Fi 설정 화면 미리보기
- `tools/preview_dot/` — 도트 스타일 미리보기: `face_dot.h`를 PC에서 그대로 컴파일 (`g++ -std=c++17 -I EpaperMonthDayClock -I tools/preview_dot tools/preview_dot/preview_dot.cpp -o preview_dot`)
- `docs/` — 제작 가이드 PPT(`MANTIS_ePaper_Calendar_Guide.pptx`), `images/` (배선도, 화면 미리보기, 케이스 v1.7 렌더 `enclosure17_*.png`), `changes/`, `screen_design/`, `case_color/`
- `tools/make_diagrams.py`, `tools/make_deck.js` — 배선도 / PPT 생성 스크립트 (케이스 원본은 `hardware/enclosure_v1.8n/src/`의 CadQuery 소스)
- `tools/make_big_digits.ps1` — Windows 글꼴로 `BigDigits.h` 생성
- `tools/build_offline_test.ps1` — 테스트 모드 빌드
- `docs/changes/CHANGES_v1.5.txt` — v1.5 변경 내역 (v1.4, v1.3, v1.2 — 이전 버전)
- `platformio.ini`
- `docs/images/preview_*.png` — 화면 미리보기 (PC에서 렌더링한 근사치, 실제 폰트와 약간 다름)

## 라이선스

- 펌웨어와 도구: **GPL-3.0-or-later** ([LICENSE](LICENSE)). e-Paper 드라이버 GxEPD2가 GPL-3.0이므로 전체를 GPL-3.0으로 배포합니다.
- 포함된 오픈소스와 저작권 고지: [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md), LGPL·Apache 전문은 [licenses/](licenses/)
- 이 기기는 USB-C로 수정한 펌웨어를 설치할 수 있습니다 (Secure Boot·Flash 암호화 미사용).
- NTP 기본 서버: `time.google.com` · `time.cloudflare.com` · `time.windows.com`
- **상표:** "MANTIS" 이름과 로고는 MANTIS의 상표입니다. GPL은 소스 코드 사용 권한을 줄 뿐 상표 사용권을 주지 않습니다. 수정판을 배포할 때는 로고(`logo_mantis.h`, `assets/`)를 바꿔 주세요.
