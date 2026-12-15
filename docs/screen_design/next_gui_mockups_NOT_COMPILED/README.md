# 다음 화면(GUI) 시안 — 펌웨어 미반영, 컴파일 안 함

2026-12-13 "왼쪽 날짜 숫자 크게 키우기 시안"에서 만든 시안입니다. **이 최종본의 펌웨어(v1.5)에는 들어 있지 않습니다.**
v1.5에 이미 들어간 화면은 상위 폴더의 R4(사각 다이얼) + L2(다른 달 숫자 47 px, 25% 엇갈린 점)입니다.

| 항목 | 시안 | 상태 |
|---|---|---|
| 날짜 숫자 전체 키우기 (V1 34 / V2 38 / V3 42 px) | `compare_day_big_12-07.png` | 모두 반려 |
| 오늘 숫자만 키우기 (T1 38 / T2 46 / T3 54 px) | `compare_today_big_12-07.png` | 선택 대기 (추천 T2) |
| 바늘: 가는 삼각형 (S1/S4/S2/S3) | `compare_hands_thin_12-07.png`, `hands_thin_zoom.png` | **S4 선택** (2026-12-13) |
| 오늘 외 날짜 흐리게 (F1 50% / F2 25% / F3 50% + 빨간 날 진하게) | `compare_dim_12-07.png`, `compare_dim_12-29.png` | 선택 대기 (추천 F3) |

렌더러: `src/` (v1.5 face_square.h를 매크로로 바꾼 face_param.h / face_today.h, run.sh, run2.sh, gen.py). PC에서 Adafruit GFX로 실제 그리기 코드를 돌린 결과라 화면과 픽셀 단위로 같습니다.
펌웨어에 넣으려면 T·F 선택 후 face_square.h에 옮기고 노트북(arduino-cli, ESP32 core 3.3.12)에서 빌드해야 합니다.
