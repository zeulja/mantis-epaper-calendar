# SPDX-License-Identifier: CC-BY-4.0
# MANTIS e-Paper Calendar - 벽걸이 케이스 v4 통합본 (파라메트릭 CadQuery)
#   pip install cadquery     →     python mantis_case_v3.py [출력폴더]
# 좌표: Y = 위, Z = 정면 표면(0) → 벽 쪽(+), X = 정면에서 볼 때 왼쪽(+) / 뒤에서 볼 때 오른쪽(+)
#
# v3 변경 (2026-12-06)
#   1. 전원: 18650 + TP4056 → CR123A 1셀. 수납함 안 배터리 칸 + 벽 쪽에서 여는 뚜껑(M3 접시머리 2개)
#      배터리 칸 → 하네스 보드(역류 방지 다이오드/P-MOSFET) + 커패시터 자리 → SuperMini 로 가는 배선 경로
#   2. DS3231 RTC 모듈(ZS-042, 38 x 22 mm) 자리
#   3. SuperMini를 왼쪽 옆벽에 붙여 USB-C를 왼쪽 옆면에서 꽂음 (TP4056 구멍 삭제)
#   4. 케이스 나사 보스 Ø8.5, 물림 9 mm (셀프태핑 M3x10) 또는 M3 열압입 인서트 (SCREW_MODE)
#   v4.3: 수납함 안 재배치 - 위: RTC·키홀·하네스 보드 / 가운데: 배터리 칸 / 아래: Driver HAT + 커패시터
#         벽걸이 키홀 1개(배터리 커버 바로 위 가운데) + 고무발 자리 4곳
#   v4: Driver HAT 나사 기둥 4개 (M2.5, 구멍 간격 58 x 23), 수납함 아래로 6 mm 확장
#   5. 패널 클립: 키 큰 기둥(Ø6.6) + M3 셀프태핑, 물림 6.3 mm (v2는 M2, 2.7 mm). 클립 끝은 아래로 꺾인
#      손가락이 패널 뒷면을 누름 (폼 패드 1 mm)
#
# v1.7a (2026-12-09): 위 베젤을 좌우처럼 얇게 (13.2 → 4.5 mm), 케이스 높이 127.5 → 118.7 mm
#   v1.7의 앞판 나사 기둥(쐐기)·아래 걸림턱이 패널 뒷면 위로 걸쳐 패널이 들어가지 않던 문제도 함께 해결:
#   앞판에는 패널 위로 걸치는 것이 없음 → 패널을 뒤에서 그대로 내려 넣음. 패널은 뒤판 누름 테두리 + 폼 1 mm가 누름
#   뒤판 고정 = 1 mm 아래로 내려 놓고 위로 밀어 잠금: 윗벽 홈에 혀 3개, 옆벽 스냅 4개, 바닥면 접시머리 M3 x 8 두 개
#   버튼: 윗벽은 U홈만, 너트 홈과 받침은 뒤판에서 내려오는 버튼 블록이 채움. 패널 클립 부품 없음
# 부품: 1 앞판 / 2a 뒤판 / 2b 수납함 / 2c 배터리 뚜껑 / 3 버튼 캡 / 4 패널 클립 x6
import math, os, sys
import cadquery as cq

OUT = sys.argv[1] if len(sys.argv) > 1 else "out"
# v1.8f: 두 가지 형 - A = 얇은 베젤(윗면·아랫면 접시머리 나사 4개), B = 4면 두꺼운 프레임(뒤에서 나사 6개)
VARIANT = os.environ.get("MANTIS_VARIANT", "B").upper()
SCREW_MODE = "selftap"        # "selftap" : M3 셀프태핑(테이퍼) 나사 / "insert" : M3 열압입 인서트 + 기계나사

# ---------------- 외형 ----------------
W, H, R = 196.0, 136.0, 8.0   # (v1.7에서 패널 치수로 다시 계산, 아래)
FRONT = 2.0
WALL = 2.2
DZ = 4.0                    # v1.7: 베젤을 얇게 하며 케이스 나사 보스가 패널 뒤로 들어가 앞판을 4 mm 깊게
SHELL_D = 12.0 + DZ
BACK = 2.0
Z_BACK = SHELL_D + BACK     # 14

# 수납함
POD_DY = -5.94                 # v1.8e: 수납함 아랫면 = 아래 나사 받침 안쪽면 (YB + 9.8)
POD_X, POD_Y0, POD_Y1 = 55.0, -48.0 + POD_DY, 52.0 + POD_DY
HOLE_Y1 = 52.0 + POD_DY             # 뒤판 구멍 위 끝 (수납함 위쪽 연장부는 뒤판 위에 얹힘)   # v3.1: 아래로 6 mm 늘려 HAT 아래 FPC 굽힘 공간
POD_WALL = 2.0
POD_Z1 = 28.0 + DZ               # 벽에 닿는 면 (전체 두께 28)
ZF = POD_Z1 - POD_WALL      # 26: 수납함 안쪽 천장
POD_R = 6.0
POD_SCREWS = [(sx * 49.0, y) for sx in (-1, 1) for y in (-42.0 + POD_DY, 46.0 + POD_DY)]
POD_BOSS = 7.0

# ---------------- 패널 ----------------
PNL_W, PNL_H, PNL_T = 170.2, 111.2, 1.2
AA_W, AA_H = 163.2, 97.92
AA_TOP, AA_BOT = 3.5, PNL_H - AA_H - 3.5
PNL_CY = -(AA_BOT - AA_TOP) / 2
PNL_CLR = 0.3
PW, PH = PNL_W + 2 * PNL_CLR, PNL_H + 2 * PNL_CLR
WIN_W, WIN_H, WIN_R, WIN_CH = 166.0, 101.0, 1.5, 1.0
RIM_T, RIM_H = 1.2, 1.5
FOAM = 1.0
PNL_BACK = FRONT + PNL_T                      # 3.2
PRESS_Z = PNL_BACK + FOAM - 0.3
FPC_X, FPC_NOTCH = 0.0, 40.0
# v1.7 얇은 베젤: 옆벽이 패널 바로 옆(0.3 mm), 위·아래는 대칭(아래 = 패널의 비표시 띠 + FPC 굽힘 2.5 mm)
FPC_GAP = 2.5
W = PW + 2 * WALL
H = 2 * (-(PNL_CY - PH / 2) + FPC_GAP + WALL)
# v1.7a: 위 베젤도 좌우처럼 얇게 (위아래 비대칭). 아래 끝은 v1.7과 같음
YB = -H / 2
YT = PNL_CY + PH / 2 + WALL
# v1.8f: 4면 베젤을 아래 베젤(창 가장자리 → 바깥 13.24)과 같게. 앞판·뒤판은 뒤에서 나사 6개 (처음 버전처럼)
if VARIANT == "B":
    BEZEL = -WIN_H / 2 - YB
    W = WIN_W + 2 * BEZEL
    YT = WIN_H / 2 + BEZEL
H = YT - YB
CYC = (YT + YB) / 2
SLIDE = 0.0          # v1.8b: 밀지 않음. 위쪽 혀를 윗벽 홈에 비스듬히 건 뒤 아래를 내려 덮음 (경첩식)
TOP_GAP = 1.5        # 윗벽 안쪽면 ↔ 뒤판 아래 형상 틈 (기울여 걸 때 버튼 블록이 윗벽에 닿지 않게)
BS_GAP = 0.1         # 아래 나사 받침 ↔ 아랫벽 틈 (나사가 당겨도 뒤판이 움직이지 않음)
TONGUE_X = []   # v1.8d: 혀 없음 → 위·아래 모두 나사 (뒤판을 위에서 그대로 내려 놓음)
TOP_SCREWS_X = [-60.0, 45.0] if VARIANT == "A" else []   # A: 윗면 접시머리 M3 x 8 (버튼 x 70 피함) / B: 없음
USE_BS = VARIANT == "A"      # A: 아래면 접시머리 2개 / B: 없음
TG_Z0, TG_Z1, TG_OUT, TG_D = 12.0, 14.0, 0.5, 1.2   # v1.8b: 홈 0.8 → 1.2 (경첩식으로 기울일 때 혀 여유)
TG_CLR = 0.4        # v1.8: 혀-홈 높이 여유 (v1.7a 0.2/0.1)
CNC = os.environ.get("MANTIS_CNC", "0") == "1"   # v1.8l: A형 금속 CNC 앞판용 (걸림턱·스냅 홈 없음, 안쪽 모서리 R1.5 + 패널 모서리 도피 홈)
SNAP_Y = [30.0, -8.0] if (VARIANT == "A" and not CNC) else []  # B: 스냅 없음 (뒤 나사)                                   # 옆벽 스냅 양쪽 2개씩
SN_L, SN_Z0, SN_BUMP, SN_D = 10.0, 9.5, 0.45, 0.6
FRONT_COVER = VARIANT == "A"   # v1.8j: A형은 앞판 옆벽이 뒤판 두께까지 덮음 (뒤판 테두리가 안 보임)
FRONT_D = Z_BACK if FRONT_COVER else SHELL_D
PLATE_CLR = 0.25
BS_X, BS_Z = 60.0, 8.0    # v1.8g: 옆벽 높이(0~16) 가운데로 (10.5 → 8.0)
# # 아래면 접시머리 M3 x 8 두 개
R = 3.0
BOSS_Z_WALL = PNL_BACK + 0.6     # 패널 위로 걸친 나사 보스: 벽에서 이 높이로 시작해 45도로 올라감

# ---------------- 패널 클립 (M3 셀프태핑, 키 큰 기둥) ----------------
CLIP_POST_D = 6.6
CLIP_POST_TOP = 7.5          # 기둥 윗면 (클립 허브가 얹힘)
CLIP_PILOT = 2.5
CLIP_HOLE_BOT = 1.2          # 기둥 구멍 바닥 → 물림 6.3 mm
CLIP_T = 2.0                 # 허브·팔 두께
CLIP_OFF = 3.35              # 포켓 가장자리 → 기둥 중심
CLIP_REACH = 8.35            # 축 → 손가락 끝 (패널을 5 mm 덮음)
FINGER_Z = PNL_BACK + FOAM - 0.2   # 손가락 바닥 (폼 패드 1 mm, 0.2 압축)
_top = PNL_CY + PH / 2 + CLIP_OFF
_bot = PNL_CY - PH / 2 - CLIP_OFF
_side = PW / 2 + CLIP_OFF
CLIPS = []   # v1.7a: 클립 없음 (패널 위로 걸치는 것이 없어야 패널이 위에서 그대로 들어감)   # v1.7b: 위쪽 빈 공간에 클립 2개 + 아래 걸림턱 4개 (패널을 앞판에 고정)
LIP_X_BAND = [(-50.0, -32.0), (32.0, 50.0)]   # 뒤판 누름 띠는 항상 이 자리를 비움 (CNC 뒤판이 출력 앞판에도 맞게)
LIP_X = [] if CNC else list(LIP_X_BAND)
INNER_R = 1.5 if CNC else max(R - WALL, 0.6)   # 뒤판 둘레 반지름 기준 (CNC 뒤판 = 출력 앞판에도 맞게 유지)
CNC_R, CNC_E, CNC_WIN_R = 2.0, 0.35, 2.0   # v1.8m CNC 앞판: 안쪽 세로 모서리 R2, 안쪽 공간 한쪽 +0.35 (패널 직각 모서리가 R2에 들어가는 최소값 0.29 + 여유), 창 모서리 R2
PE = CNC_E if CNC else 0.0   # v1.8n: CNC 뒤판은 금속 앞판 전용 → 둘레·나사 받침을 같이 0.35 키워 틈을 출력판과 같게 (옆 0.25, 나사 받침 0.1)
# # v1.8: 패널 아래 슬라이드 걸림턱 2개 (FPC ±20, 나사 받침 ±55 피함)
LIP_GAP = 0.35       # 걸림턱 아랫면 ↔ 패널 뒷면 (패널을 약 12° 기울여 밀어 넣을 여유)   # 아래 걸림턱 x 구간 (FPC 자리 ±22 비움)
LIP_OVER, LIP_T = 1.5, 2.0            # 패널 위로 걸치는 폭, 두께

# ---------------- 케이스 나사 6곳 ----------------
BX, BY = W / 2 - WALL - 3.5, H / 2 - WALL - 3.5

BOSS_OD = 8.5
CLEAR_D = 3.4
# v1.8f: 패널 밖 프레임에 나사 기둥 6개 (네 모서리 + 좌우 가운데). 뒤판 뒤에서 M3 x 10 냄비머리 셀프태핑
SCR_X = PW / 2 + 0.4 + BOSS_OD / 2
SCREWS = [(sx * SCR_X, y) for sx in (-1, 1) for y in (YT - WALL - 4.6, 0.0, YB + WALL + 4.6)] if VARIANT == "B" else []
PILOT_D, PILOT_DEPTH = 2.5, 9.2               # 셀프태핑 M3 x 10 (뒤판 2 + 물림 8)
INSERT_D, INSERT_DEPTH = 4.0, 6.5             # M3 x 5.7 열압입 인서트 (OD 4.6) + M3 x 8 기계나사

# ---------------- SuperMini (왼쪽 옆벽, USB-C가 +X) ----------------
STANDOFF = 1.0
MINI = dict(y=-30.0, w=18.0, l=22.5, pcb=1.0)
XW = W / 2 - WALL           # 왼쪽 벽 안쪽면 X (95.8)
USB_H_CONN = 3.2
USB_CUT_W, USB_CUT_H = 12.0, 6.5
USB_Z = SHELL_D - STANDOFF - MINI["pcb"] - USB_H_CONN / 2    # 8.4
# 전원 스위치 (아래 벽)
USE_SWITCH = False           # v4.5: 전원 스위치 없음 (배터리는 뚜껑으로 빼서 끔)
SW_X, SW_BODY = 62.0, (8.8, 3.8, 3.7)
SW_SLOT = (5.5, 2.4)
SW_Z = SHELL_D - 1.5 - SW_BODY[2] / 2
# 윗벽 버튼
BTN_POCKET, BTN_NUT_AF, BTN_FLOOR = 5.5, 10.4, 2.5   # v1.8: 실제 너트 맞변 ~9.5~10 (대각 ~11.5) → 홈 맞변 10.4 / 대각 12.0 (v1.7a 9.3은 너무 작았음)
   # v1.6b: 바깥 너트를 윗벽 육각 홈에 숨겨 버튼이 살짝만 나오게
BTN_X, BTN_Z, BTN_D = 70.0, 10.3, 7.2   # v1.8b: 40 → 70 (정면에서 볼 때 왼쪽으로 30 mm, 수납함 밖)
BTN_U, BTN_BLK_Z0, BTN_BLK_HW = 14.0, 4.4, 8.5   # v1.8: U홈 11.4→14.0, 블록 폭 15→17 (12.0 대각 홈 둘레 벽 0.85)   # v1.7a: 윗벽 U홈 폭, 뒤판 버튼 블록 아래 끝   # v1.6: 패널형 7 mm 푸시버튼 PBS-110 (M7 나사, 너트 고정). 구멍 Ø7.2
USE_TACT = False   # True = v1.5까지의 택트 스위치 브래킷 + 버튼 캡

# ---------------- 수납함 안 배치 ----------------
# 표준 CR123A 홀더 (일반 리드선형 43 x 18~20 x 14~18 mm 등, 최대 46 x 20 x 19 mm)
BAT_HOLDER = (46.0, 20.0, 19.0)
BAY_IN = (48.0, 22.0)        # 배터리 칸 안쪽
BAY_WALL = 2.4
BAY_Y = 18.0 + POD_DY
BAY_FLOOR = (5.0 + DZ, 6.6 + DZ)       # 칸 바닥 (패널 뒷면 3.2 위)
LID_T = 2.0
BOX_TAB_X = 42.5            # v1.6 배터리 칸 고정 나사 위치 (벽 쪽에서 접시머리 M3 x 8)
BOX_FL_Y = (4.0 + POD_DY, 31.2 + POD_DY)       # 배터리 칸 플랜지 y 범위
BAY_FLANGE, BAY_FLANGE_T, BAY_FLANGE_YMAX = 4.0, 3.0, 32.8 + POD_DY   # 칸 보강 플랜지 (뚜껑 자리 밖으로 4 mm, 두께 3 mm)
LID_SCREW_X = BAY_IN[0] / 2 + BAY_WALL + 3.6
LID = (2 * LID_SCREW_X + 9.0, BAY_IN[1] + 2 * BAY_WALL)   # 뚜껑 외곽
# RTC (DS3231 ZS-042) 38 x 22, 하네스 보드 + 커패시터
RTC = dict(x=39.6 - 4.0, y=-18.5 + POD_DY, w=22.3, h=38.3, post=12.0)   # v1.8j: 안내 안쪽 23 x 39 → 22.5 x 38.5 (헐렁함)   # v1.8f: x 4 mm 안쪽(HAT 쪽), 받침 8 → 12   # v1.8c: 받침 6 → 8 (보드 뒷면 부품이 예상보다 높음)   # v1.8b: x 1 mm 왼쪽(스냅 팔이 벽 앞에서 휠 자리)   # v1.8: 안내 기둥 안쪽 23 x 39 (보드 22 x 38, 한쪽 0.5 여유). 상자·뚜껑 없음
# v1.6b: RTC 칸 = 둘레 울타리(천장→아래) + 딸깍 뚜껑(2e_rtc_cover). 보드는 모서리 기둥과 뚜껑 핀 4개 사이에 끼임
RTC_GAP, RTC_FT, RTC_ZOPEN, RTC_CT = 1.5, 1.6, 15.3 + DZ, 1.2
RTC_ARM_GAP, RTC_ARM_T, RTC_ARM_W, RTC_HOOK, RTC_HOOK_H = 0.05, 2.0, 12.0, 0.7, 1.4   # v1.8k: 팔 2.0 x 12   # v1.8j: 팔 1.2 → 1.8 두께, 8 → 10 폭, 틈 0.3 → 0.05 + 뿌리 버팀   # v1.8b RTC 스냅 팔
RTC_SNAP_X = (43.0, 38.0)   # 위벽·아래벽 걸쇠 위치(x)   # 세로로 세움 (HAT 옆)
HB = dict(x=-24.0, y=41.6 + POD_DY, w=25.0, h=17.0)      # 하네스 보드(만능기판) 자리
CAP = dict(x=27.0, y=41.0 + POD_DY, d=13.0, l=26.0)      # 커패시터 (지름 13 이하, 가로 방향, 눌러 끼우는 C형 받침 2개)
HAT_W, HAT_H, HAT_Y, HAT_POST = 65.4, 30.6, -15.5 + POD_DY - 5.0, 9.0   # v1.8f: 대각선으로 x -5, y -5   # v1.8c: HAT 10 mm 배터리 칸 쪽(+Y)으로
HAT_HDR_SIDE = -1   # v1.8c: 위·아래 기둥 맞바꿈 → 40핀 헤더(Ø7 기둥) 쪽이 -Y, Ø8 + 바깥 보강 일부 제거 쪽이 +Y
HAT_REINF_XMAX, HAT_REINF_YMAX = 22.6, 3.5 + POD_DY   # v1.8c: 보강(원뿔·리브)이 RTC 영역(x) · 배터리 칸(y)으로 넘어가지 않게
HAT_X = -6.5 - 5.0
HAT_STANDOFF_D_TOP = 7.0        # 위쪽 2개 (40핀 헤더 끝과 3.5 mm 간격)
HAT_ROOT_W, HAT_ROOT_H = 2.5, 3.0  # 뿌리 원뿔 필렛 (반지름 +2.5 mm, 높이 3 mm)
HAT_RIB_L, HAT_RIB_H, HAT_RIB_T = 5.0, 7.0, 2.0   # 기둥 리브: 길이 5, 높이 7, 두께 2
# Driver HAT 장착 구멍 (65 x 30.2 보드, Pi Zero 규격: 모서리에서 3.5 mm, 간격 58 x 23, 구멍 Ø3.0)
HAT_HOLES = [(HAT_X + sx * 29.0, HAT_Y + sy * 11.5) for sx in (-1, 1) for sy in (-1, 1)]
HAT_STANDOFF_D, HAT_PILOT_D, HAT_PILOT_DEPTH = 8.0, 2.5, 7.0   # M3 x 8 냄비머리 셀프태핑 (클립 나사와 같은 것, HAT 구멍은 Ø3.2로 넓힘)
# v1.7 탁상 받침대 (ㄷ자, 수납함 양옆 M3 나사가 회전축, 30도에서 멈춤)
ST_AXIS_Y, ST_X_IN, ST_W, ST_T, ST_FOOT_Y, ST_BAR_W, ST_OPEN, ST_TAIL = 38.0 + POD_DY, 55.6, 8.0, 6.0, -58.5, 8.0, 40.0, 8.0   # v1.8j: 펼침 30° → 40° (책상 기울기 12.7° → 17.4°)
ST_TOE = 2.0   # v1.8j: 출력용 받침대 다리를 안쪽으로 2° 오므림 → 끼우면 허브가 수납함 옆벽을 눌러 텐션 (5°는 PLA 응력이 항복 근처라 2°)   # v1.8g: 다리 6→8 폭, 두께 5→6, 가로대 7→8
ST_BAR = True    # v1.8e: 수납함을 다시 올려 가로대 자리 확보 (수납함 아랫면과 0.56 mm)
ST_HW, ST_HL = 11.0, 22.0   # v1.8g 패드 9→11
ST_PIN_D, ST_PIN_L, ST_PIN_CLR = 6.0, 4.5, 0.2   # v1.8h: Ø5 → Ø6
ST_DET_Y, ST_DET_L, ST_DET_R, ST_DET_X = -25.0, 10.0, 0.8, 0.3   # v1.8i: 접힘 딸깍 - 수납함 옆벽 가로 돌기(r 0.8, 벽에서 1.1) ↔ 다리 안쪽 홈(r 1.1). 물림 0.5
ST_HUB_R = 6.0   # v1.8h: 축 둘레 원통 허브 반지름 (구멍 둘레 벽 0.3 → 2.8 mm). 축 높이 = 받침대 아랫면 + 6
#  # v1.8g: 나사 대신 수납함 옆 원통 핀(Ø5, 다리 안쪽면에서 4.5 들어감)에 딸깍 끼움
# # v1.7b 힌지 보강: 축 둘레 패드 폭 9, 길이 22 (축 아래로 14)
ST_NUT_AF, ST_NUT_T = 5.9, 4.4   # v1.8: M3 나일론 너트 DIN985 맞변 5.5·높이 4.0 → 홈 5.9 × 4.4 (v1.7은 5.7 × 2.6으로 높이가 모자랐음)
ST_Z0 = Z_BACK + 0.2                  # 접었을 때 받침대 아랫면 (뒤판 바깥면에서 0.2)
ST_AXIS_Z = ST_Z0 + ST_HUB_R   # v1.8h: 허브가 돌아도 뒤판 위 0.2를 유지
KH = [(0.0, 38.0 + POD_DY)]           # 키홀 1개, 배터리 커버 바로 위 가운데
KH_WALL = 1.6
BUMPERS = []   # v1.8f: 고무발 홈 없앰 (사용자 요청). 예전: (±46, ±40 + POD_DY) Ø10 x 0.8   # 고무발 자리 Ø10 x 0.8
KH_SLOT, KH_HEAD, KH_NECK = 6.0, 8.4, 4.4

YW = YB + WALL
POD_CY = (POD_Y0 + POD_Y1) / 2
POD_IW, POD_IH = 2 * POD_X - 2 * POD_WALL, POD_Y1 - POD_Y0 - 2 * POD_WALL


def rrect(w, h, r, z0, z1, cx=0.0, cy=0.0):
    w0 = cq.Workplane("XY").workplane(offset=z0).center(cx, cy).rect(w, h).extrude(z1 - z0)
    return w0.edges("|Z").fillet(r) if r > 0.05 else w0


def box(x0, x1, y0, y1, z0, z1):
    return cq.Workplane("XY").box(x1 - x0, y1 - y0, z1 - z0, centered=False).translate((x0, y0, z0))


def cyl_z(x, y, d, z0, z1):
    return cq.Workplane("XY").workplane(offset=z0).center(x, y).circle(d / 2).extrude(z1 - z0)


def cyl_y(x, z, d, y0, y1):
    return cq.Workplane("XZ").workplane(offset=-y1).center(x, z).circle(d / 2).extrude(y1 - y0)


def screw_hole(x, y, z_top, mode=None):
    """보스 윗면 z_top 에서 아래(정면 쪽)로 파는 나사 구멍"""
    mode = mode or SCREW_MODE
    if mode == "insert":
        return cyl_z(x, y, INSERT_D, z_top - INSERT_DEPTH, z_top + 1).union(
            cyl_z(x, y, 2.5, z_top - INSERT_DEPTH - 1.5, z_top))
    return cyl_z(x, y, PILOT_D, z_top - PILOT_DEPTH, z_top + 1)


# =============== 1. 앞판 ===============
def front_shell(mode=None):
    envelope = rrect(W, H, R, 0, FRONT_D, 0, CYC)
    s = envelope.faces("<Z").edges().fillet(1.5)
    if CNC:   # v1.8m: 업체 검토(안쪽 모서리 R2 이상, 1 mm 미만 틈 없음) → 도그본 대신 안쪽 공간을 한쪽 CNC_E 넓히고 모든 세로 모서리 R2
        cw, ch = W - 2 * WALL + 2 * CNC_E, H - 2 * WALL + 2 * CNC_E
        s = s.cut(rrect(cw, ch, CNC_R, FRONT, FRONT_D + 1, 0, CYC))
        py0 = PNL_CY - PH / 2
        cav_b = CYC - ch / 2
        # 아래 받침턱: 패널 아래 가장자리 위치를 잡는 1.5 mm 턱. 패널 자리 R2 모서리, FPC 홈 R2
        ledge = box(-cw / 2, cw / 2, cav_b - 0.01, py0 + CNC_R + 0.5, FRONT - 0.1, FRONT + RIM_H).intersect(
            rrect(cw, ch, CNC_R, FRONT - 0.2, FRONT + RIM_H + 0.1, 0, CYC))
        ledge = ledge.cut(rrect(PW + 2 * CNC_E, PH + 2 * CNC_E, CNC_R, FRONT - 1, FRONT + RIM_H + 1, 0, PNL_CY))
        fs_y0, fs_y1 = cav_b, py0 + 3.0
        ledge = ledge.cut(rrect(FPC_NOTCH, fs_y1 - fs_y0, CNC_R, FRONT - 1, FRONT + RIM_H + 1, FPC_X, (fs_y0 + fs_y1) / 2))
        s = s.union(ledge)
        wr = CNC_WIN_R
        s = s.cut(rrect(WIN_W, WIN_H, wr, -1, FRONT + 1))
        w0 = cq.Workplane("XY").workplane(offset=-0.01).rect(WIN_W + 2 * WIN_CH, WIN_H + 2 * WIN_CH).val()
        w1 = cq.Workplane("XY").workplane(offset=WIN_CH).rect(WIN_W, WIN_H).val()
        w0 = w0.fillet2D(wr + WIN_CH * 0.414, w0.Vertices()); w1 = w1.fillet2D(wr, w1.Vertices())
        s = s.cut(cq.Workplane("XY").add(cq.Solid.makeLoft([w0, w1], True)))
    else:
        s = s.cut(rrect(W - 2 * WALL, H - 2 * WALL, INNER_R, FRONT, FRONT_D + 1, 0, CYC))
        s = s.cut(rrect(WIN_W, WIN_H, WIN_R, -1, FRONT + 1))
        s = s.cut(cq.Workplane("XY").workplane(offset=-0.01).rect(WIN_W + 2 * WIN_CH, WIN_H + 2 * WIN_CH)
                  .workplane(offset=WIN_CH).rect(WIN_W, WIN_H).loft())
        rim = rrect(PW + 2 * RIM_T, PH + 2 * RIM_T, 1.5, FRONT - 0.1, FRONT + RIM_H, 0, PNL_CY).cut(
            box(-PW / 2, PW / 2, PNL_CY - PH / 2, PNL_CY + PH / 2, 0, FRONT + RIM_H + 1))
        rim = rim.cut(box(FPC_X - FPC_NOTCH / 2, FPC_X + FPC_NOTCH / 2, PNL_CY - PH / 2 - 3,
                          PNL_CY - PH / 2 + 0.01, 0, FRONT + RIM_H + 1))
        s = s.union(rim)
    # 패널 클립 기둥 6개 (Ø8, 높이 5.5, M3 구멍 물림 6.3)
    for (x, y, a) in CLIPS:
        post = cyl_z(x, y, CLIP_POST_D, FRONT - 0.1, CLIP_POST_TOP)
        # 바깥쪽(벽 방향)으로 받침 리브
        ang = math.radians(a + 180)
        dx, dy = math.cos(ang), math.sin(ang)
        rib = (box(0, 7.0, -1.0, 1.0, FRONT - 0.1, CLIP_POST_TOP - 1.0)
               .rotate((0, 0, 0), (0, 0, 1), a + 180).translate((x, y, 0)))
        s = s.union(post.union(rib).intersect(envelope))
        s = s.cut(pocket_keepout())
        s = s.cut(cyl_z(x, y, CLIP_PILOT, CLIP_HOLE_BOT, CLIP_POST_TOP + 1))
    # 아래 걸림턱 (v1.7b): 패널 아래 가장자리를 비스듬히 밀어 넣어 걸고, 위는 클립 2개로 누름
    py0 = PNL_CY - PH / 2
    for (xa, xb) in LIP_X:
        zt = PNL_BACK + LIP_GAP + LIP_T
        lip = box(xa, xb, YB + WALL - 0.01, py0, FRONT - 0.1, zt)     # 벽~패널 사이 채움
        lip = lip.union(box(xa, xb, py0 - 0.01, py0 + 0.3 + LIP_OVER, PNL_BACK + LIP_GAP, zt))
        yt = py0 + 0.3 + LIP_OVER; zb = PNL_BACK + LIP_GAP   # 끝 아랫면 모따기 0.7 (패널 들어가는 입구)
        lip = lip.cut(cq.Workplane("YZ").polyline([(yt - 0.7, zb - 0.01), (yt + 0.01, zb - 0.01), (yt + 0.01, zb + 0.7)]).close()
                      .extrude(xb - xa + 2).translate((xa - 1, 0, 0)))
        s = s.union(lip)
    # 케이스 나사 보스 6개 (v1.7: 패널 위에 걸치는 것은 옆벽에서 45도로 올라가는 쐐기형)
    for (x, y) in SCREWS:
        sx = math.copysign(1, x)
        xw = W / 2 - WALL
        b = cyl_z(x, y, BOSS_OD, FRONT - 0.1, SHELL_D)
        b = b.union(box(min(x, sx * W / 2), max(x, sx * W / 2), y - BOSS_OD / 2, y + BOSS_OD / 2, FRONT - 0.1, SHELL_D))
        over_panel = (PNL_CY - PH / 2 - 0.5 < y + BOSS_OD / 2) and (y - BOSS_OD / 2 < PNL_CY + PH / 2 + 0.5) and (abs(x) - BOSS_OD / 2 < PW / 2 + 0.3)
        if over_panel:
            d = SHELL_D + 1 - BOSS_Z_WALL
            wedge = (cq.Workplane("XZ").polyline([(sx * (W / 2 + 1), BOSS_Z_WALL), (sx * xw, BOSS_Z_WALL),
                                                   (sx * (xw - d), SHELL_D + 1),
                                                   (sx * (W / 2 + 1), SHELL_D + 1)]).close()
                     .extrude(BOSS_OD + 2, both=True).translate((0, y, 0)))
            b = b.intersect(wedge)
        s = s.union(b.intersect(envelope))
        s = s.cut(screw_hole(x, y, SHELL_D, mode))
    # 왼쪽 옆벽 USB-C
    s = s.cut(cq.Workplane("YZ").workplane(offset=W / 2 - WALL - 1).center(MINI["y"], USB_Z)
              .rect(USB_CUT_W, USB_CUT_H).extrude(WALL + 2).edges("|X").fillet(2.4))
    # 아래 벽 전원 스위치
    if USE_SWITCH:
        s = s.cut(cq.Workplane("XZ").workplane(offset=H / 2 + 1).center(SW_X, SW_Z)
                  .rect(*SW_SLOT).extrude(-(WALL + 2)).edges("|Y").fillet(0.8))
    # 윗벽 버튼 (v1.7a): 윗벽에 U홈만. 너트 홈·받침은 뒤판 버튼 블록이 채움
    s = s.cut(cyl_y(BTN_X, BTN_Z, BTN_U, YT - WALL - 0.1, YT + 1))
    s = s.cut(box(BTN_X - BTN_U / 2, BTN_X + BTN_U / 2, YT - WALL - 0.1, YT + 1, BTN_Z, FRONT_D + 1))
    # v1.7a 밀어 잠금: 윗벽 안쪽 홈 (뒤판 혀), 옆벽 스냅 홈, 아래면 접시머리 나사 구멍
    for (xa, xb) in TONGUE_X:
        s = s.cut(box(xa - 0.3, xb + 0.3, YT - WALL - 0.1, YT - WALL + TG_D, TG_Z0 - TG_CLR, TG_Z1 + TG_CLR))
    for ys in SNAP_Y:
        for sx in (-1, 1):
            xa, xb = sorted((sx * (XW - 0.1), sx * (XW + SN_D)))
            s = s.cut(box(xa, xb, ys - SN_L / 2 - 0.4, ys + SN_L / 2 + 0.4, SN_Z0 + 0.2, SN_Z0 + 1.85))
    for sx in ((-1, 1) if USE_BS else ()):
        x = sx * BS_X
        s = s.cut(cyl_y(x, BS_Z, CLEAR_D, YB - 1, YB + WALL + 0.1))
        s = s.cut(cq.Workplane("XY").add(cq.Solid.makeCone(3.3, CLEAR_D / 2, 1.6, cq.Vector(x, YB - 0.01, BS_Z), cq.Vector(0, 1, 0))))
    for x in TOP_SCREWS_X:          # v1.8d: 윗면 접시머리 M3 x 8 구멍
        s = s.cut(cyl_y(x, BS_Z, CLEAR_D, YT - WALL - 0.1, YT + 1))
        s = s.cut(cq.Workplane("XY").add(cq.Solid.makeCone(3.3, CLEAR_D / 2, 1.6, cq.Vector(x, YT + 0.01, BS_Z), cq.Vector(0, -1, 0))))
    return s


def pocket_keepout():
    return box(-PW / 2, PW / 2, PNL_CY - PH / 2, PNL_CY + PH / 2, FRONT, PNL_BACK + 0.6)


# =============== 2a. 뒤판 ===============
def mini_zone():
    return (XW - MINI["l"] - 4, XW + 1, MINI["y"] - MINI["w"] / 2 - 3, MINI["y"] + MINI["w"] / 2 + 3)


def back_plate(mode=None):
    z0 = SHELL_D
    HIH = HOLE_Y1 - POD_Y0 - 2 * POD_WALL
    HCY = (POD_Y0 + HOLE_Y1) / 2
    if FRONT_COVER:   # v1.8j: 뒤판은 앞판 옆벽 안쪽에 들어감
        p = rrect(W - 2 * WALL - 2 * PLATE_CLR + 2 * PE, H - 2 * WALL - 2 * PLATE_CLR + 2 * PE,
                  (CNC_R - PLATE_CLR) if CNC else max(INNER_R - PLATE_CLR, 0.5), z0, Z_BACK, 0, CYC)
    else:
        p = rrect(W, H, R, z0, Z_BACK, 0, CYC)
    hole = rrect(POD_IW, HIH, POD_R - POD_WALL, z0 - 1, Z_BACK + 1, 0, HCY)
    for (x, y) in POD_SCREWS:
        hole = hole.cut(cyl_z(x, y, POD_BOSS + 3, z0 - 2, Z_BACK + 2))
        hole = hole.cut(box(min(x, math.copysign(60, x)), max(x, math.copysign(60, x)), y - 5, y + 5,
                            z0 - 2, Z_BACK + 2))
    p = p.cut(hole)
    # v1.8f: RTC 받침을 4 mm 올려 보드·안내가 뒤판 높이까지 내려옴 → 그 자리 뒤판을 비움 (수납함 나사 머리 자리는 남김)
    NM = 2.3   # v1.8j: L 안내 두께 2.0 + 여유 0.3
    notch = box(RTC["x"] - RTC["w"] / 2 - NM, RTC["x"] + RTC["w"] / 2 + NM, RTC["y"] - RTC["h"] / 2 - NM,
                RTC["y"] + RTC["h"] / 2 + NM, z0 - 1, Z_BACK + 1)
    guide = box(RTC["x"] - RTC["w"] / 2 - NM + 0.1, RTC["x"] + RTC["w"] / 2 + NM - 0.1, RTC["y"] - RTC["h"] / 2 - NM + 0.1,
                RTC["y"] + RTC["h"] / 2 + NM - 0.1, z0 - 2, Z_BACK + 2)   # 보드 + L자 안내(2.0) + 여유 0.2
    for (x, y) in POD_SCREWS:   # 수납함 나사 머리 받침(Ø6)은 안내와 겹치지 않는 만큼 남김
        notch = notch.cut(cyl_z(x, y, 6.0, z0 - 2, Z_BACK + 2).cut(guide))
    p = p.cut(notch)
    for (x, y) in POD_SCREWS:
        p = p.cut(cyl_z(x, y, CLEAR_D, z0 - 1, Z_BACK + 1))

    # 위치 맞춤 립 (아래 벽, 버튼, 왼쪽 USB 쪽 제외)
    clr = 0.25
    lw, lh = W - 2 * WALL - 2 * clr + 2 * PE, H - 2 * WALL - 2 * clr + 2 * PE
    lip = rrect(lw, lh, (CNC_R - clr) if CNC else max(INNER_R - clr, 0.5), z0 - 1.5, z0 + 0.01, 0, CYC).cut(rrect(lw - 2.4, lh - 2.4, 0, z0 - 3, z0 + 1, 0, CYC))
    lip = lip.cut(box(-W / 2, W / 2, YB, YB + 14, z0 - 3, z0 + 1))
    lip = lip.cut(box(BTN_X - 10, BTN_X + 10, 0, YT, z0 - 3, z0 + 1))
    for ys in SNAP_Y:   # 스냅 팔 양옆 틈
        lip = lip.cut(box(-W / 2, W / 2, ys - SN_L / 2 - 0.6, ys + SN_L / 2 + 0.6, z0 - 3, z0 + 1))
    x0, x1, y0, y1 = mini_zone()
    lip = lip.cut(box(x0, W, y0, y1, z0 - 3, z0 + 1))
    for (x, y) in SCREWS:
        lip = lip.cut(cyl_z(x, y, BOSS_OD + 3, z0 - 3, z0 + 1))
        if y == 0:
            lip = lip.cut(box(x - 6.5, x + 6.5, y - 6.5, y + 6.5, z0 - 3, z0 + 1))
    p = p.union(lip)
    for (x, y) in SCREWS:
        p = p.cut(cyl_z(x, y, CLEAR_D, z0 - 1, Z_BACK + 1))

    # 패널 누름 링 + 리브
    ring = rrect(POD_IW + 4, HIH + 4, POD_R, PRESS_Z, z0 + 0.01, 0, HCY).cut(
        rrect(POD_IW, HIH, POD_R - POD_WALL, PRESS_Z - 1, z0 + 1, 0, HCY))
    ring = ring.cut(box(FPC_X - FPC_NOTCH / 2, FPC_X + FPC_NOTCH / 2, POD_Y0 - 5, POD_Y0 + 5, PRESS_Z - 1, z0 + 1))
    for (a0, a1, b0, b1) in [(-60, -50, -30, -18), (50, 60, 0, 14), (-15, 15, HOLE_Y1 - 5, HOLE_Y1 + 5)]:
        ring = ring.cut(box(a0, a1, b0, b1, PRESS_Z + 2.5, z0 + 1))     # 배선 홈
    ring = ring.cut(box(50, 60, -30, -18, PRESS_Z - 1, z0 + 1))         # v1.8b: ESP32 배선 창은 위까지 터서 ㄷ자 (선을 위에서 내려 넣음)
    if not USE_TACT:   # 패널형 버튼 몸통·단자가 지나갈 자리
        ring = ring.cut(box(BTN_X - 6, BTN_X + 6, HOLE_Y1 - 6, HOLE_Y1 + 8, PRESS_Z - 1, z0 + 1))
    ring = ring.cut(box(-W, W, YB - 5, YB + WALL + clr, -10, z0 + 1))   # v1.8d: 수납함이 아랫벽까지 내려와 테두리가 앞판 아랫벽에 닿지 않게
    p = p.union(ring)
    for sx in (-1, 1):
        p = p.union(box(sx * 77 - 0.8, sx * 77 + 0.8, -8, 30, PRESS_Z, z0 + 0.01))
    # v1.7: 패널 둘레 누름 테두리 (패널 클립 대신). 폼 테이프 1 mm를 붙여 패널 가장자리를 고르게 누름
    py0, py1 = PNL_CY - PNL_H / 2, PNL_CY + PNL_H / 2
    band = box(-PNL_W / 2 + 1, PNL_W / 2 - 1, py0 + 1, py1 - 1, PRESS_Z, z0 + 0.01).cut(
        box(-PNL_W / 2 + 4, PNL_W / 2 - 4, py0 + 4, py1 - 4, PRESS_Z - 1, z0 + 1))
    band = band.cut(rrect(POD_IW, HIH, POD_R - POD_WALL, PRESS_Z - 1, z0 + 1, 0, HCY))
    band = band.cut(box(FPC_X - FPC_NOTCH / 2, FPC_X + FPC_NOTCH / 2, py0 - 2, py0 + 6, PRESS_Z - 1, z0 + 1))
    for (x, y, a) in CLIPS:
        band = band.cut(box(x - 9, x + 9, y - 12, y + 6, PRESS_Z - 1, z0 + 1))
    for (xa, xb) in LIP_X_BAND:
        band = band.cut(box(xa - 0.5, xb + 0.5, py0 - 2, py0 + 0.3 + LIP_OVER + 0.6, PRESS_Z - 1, PNL_BACK + LIP_GAP + LIP_T + 0.6))
    band = band.cut(box(BTN_X - 8, BTN_X + 8, py1 - 6, py1 + 2, PRESS_Z - 1, z0 + 1))
    mx0, mx1, my0, my1 = mini_zone()
    band = band.cut(box(mx0, W, my0, my1, PRESS_Z - 1, z0 + 1))
    for (x, y) in SCREWS:
        band = band.cut(cyl_z(x, y, BOSS_OD + 1.5, PRESS_Z - 1, z0 + 1))
        band = band.cut(box(min(x, math.copysign(W, x)), max(x, math.copysign(W, x)), y - BOSS_OD / 2 - 0.75,
                            y + BOSS_OD / 2 + 0.75, PRESS_Z - 1, z0 + 1))
    for (a0, a1, b0, b1) in [(70, 90, -12, -6), (-90, -70, -12, -6)]:
        band = band.cut(box(a0, a1, b0, b1, PRESS_Z + 2.5, z0 + 1))     # 배선 홈
    p = p.union(band)

    # SuperMini 받침 (USB 끝이 왼쪽 벽 쪽, 보드 길이 방향 = X)
    bl, bw, pcb = MINI["l"] + 0.6, MINI["w"] + 0.6, MINI["pcb"]   # v1.8: 한쪽 0.3 여유 (v1.7a 0.15)
    xe = XW - 0.3                       # USB 끝
    cy = MINI["y"]
    c = box(xe - bl - 1.2, xe - 4, cy - bw / 2 - 1.2, cy + bw / 2 + 1.2, z0 - STANDOFF, z0 + 0.01)
    c = c.cut(box(xe - bl + 1.5, xe - 3, cy - bw / 2 + 1.5, cy + bw / 2 - 1.5, z0 - 3, z0 + 1))
    # v1.8: 슬라이드 통로 높이 여유 0.1 → 0.35, 레일 1.2 → 1.6, 걸림 0.5 x 0.5 → 0.8 x 1.0 (+아래 45° 받침), 입구 모따기
    # v1.8f: 벽 쪽 끝이 깨짐 → 레일 1.6 → 3.0, 벽 쪽 끝까지(xe - 0.5) 연장, 바깥쪽 45° 버팀(4 mm), 걸림 턱 8 → 13 mm, 두께 1.0 → 1.4
    LT, RT, LO, CLZ = 1.4, 3.0, 0.8, 0.35
    XE_R = xe - 0.5                     # 레일 벽 쪽 끝
    hgt = STANDOFF + pcb + CLZ + LT
    for sy in (-1, 1):
        yw = cy + sy * bw / 2
        y0, y1 = sorted((yw, yw + sy * RT))
        c = c.union(box(xe - bl - RT, XE_R, y0, y1, z0 - hgt, z0 + 0.01))
        yo = yw + sy * RT                # 레일 바깥면 → 45° 버팀
        g = (cq.Workplane("YZ").polyline([(yo - sy * 0.01, z0 + 0.01), (yo + sy * 4.0, z0 + 0.01), (yo - sy * 0.01, z0 - hgt + 0.3)]).close()
             .extrude(XE_R - (xe - bl - RT)).translate((xe - bl - RT, 0, 0)))
        c = c.union(g)
    c = c.union(box(xe - bl - RT, xe - bl, cy - bw / 2 - RT, cy + bw / 2 + RT, z0 - hgt, z0 + 0.01))
    for sy in (-1, 1):
        yw = cy + sy * bw / 2
        LX0, LX1 = xe - 16, XE_R
        lip = (cq.Workplane("YZ").polyline([(yw, z0 - hgt), (yw - sy * LO, z0 - hgt + 0.0), (yw - sy * LO, z0 - hgt + LT),
                                            (yw, z0 - hgt + LT)]).close().extrude(LX1 - LX0).translate((LX0, 0, 0)))
        lip = lip.union(cq.Workplane("YZ").polyline([(yw, z0 - hgt), (yw - sy * LO, z0 - hgt), (yw, z0 - hgt - LO)]).close()
                        .extrude(LX1 - LX0).translate((LX0, 0, 0)))
        lip = lip.union(box(LX0, LX1, min(yw, yw + sy * RT), max(yw, yw + sy * RT), z0 - hgt - LO, z0 - hgt))
        # 입구(USB 쪽) 모따기: 통로 쪽 위 모서리를 깎음
        ent = (cq.Workplane("XZ").polyline([(LX1 + 0.01, z0 - hgt + LT + 0.01), (LX1 - 1.0, z0 - hgt + LT + 0.01), (LX1 + 0.01, z0 - hgt + LT - 1.0)])
               .close().extrude(LO + 0.2, both=True).translate((0, yw - sy * LO / 2, 0)))
        lip = lip.cut(ent)
        c = c.union(lip)
    p = p.union(c)

    # 전원 스위치 홀더 (아래 벽)
    L, D, Hh = SW_BODY
    yb = YW + 0.2
    sw = box(SW_X - L / 2 - 1.6, SW_X + L / 2 + 1.6, yb, yb + D + 1.6, z0 - 1.5 - Hh - 1.2, z0 + 0.01)
    sw = sw.cut(box(SW_X - L / 2, SW_X + L / 2, yb - 1, yb + D, z0 - 1.5 - Hh, z0 - 1.5))
    sw = sw.cut(box(SW_X - 4, SW_X + 4, yb + D - 0.1, yb + D + 2, z0 - 1.5 - Hh, z0 - 1.5))
    if USE_SWITCH:
        p = p.union(sw)

    # 버튼 브래킷
    face = YT - WALL - 1.2 - 0.3 - 1.5
    br = box(BTN_X - 7, BTN_X + 7, face - 6.5, face, BTN_Z - 4.6, z0 + 0.01)
    br = br.cut(box(BTN_X - 3.2, BTN_X + 3.2, face - 3.6, face + 1, BTN_Z - 3.2, BTN_Z + 3.2))
    br = br.cut(box(BTN_X - 4.5, BTN_X + 4.5, face - 7.5, face - 3.5, BTN_Z - 3.2, BTN_Z + 3.2))
    if USE_TACT:
        p = p.union(br)

    # 하네스 케이블타이 고리 2개 (수납함 → SuperMini 경로)
    # v1.8: 닫힌 고리 → ㄷ자 열린 걸이 (+X 쪽이 열려 선을 옆에서 밀어 넣음, 끝에 0.6 걸림 턱)
    for (x, y) in [(64.0, -2.0), (62.0, -13.0)]:
        t = box(x - 5, x + 4.0, y - 2, y + 2, z0 - 4.0, z0 + 0.01)
        t = t.cut(box(x - 3.0, x + 5, y - 3, y + 3, z0 - 2.5, z0 + 1))
        t = t.union(box(x + 3.0, x + 4.0, y - 2, y + 2, z0 - 4.0, z0 - 1.9))
        p = p.union(t)

    # ---- v1.7a 밀어 잠금 ----
    # v1.8: 위쪽 1 mm(+여유) 안의 뒤판 아래 형상은 모두 잘라냄 (올려 놓을 때 윗벽에 닿지 않게). 버튼 블록은 아래에서 따로 붙임
    p = p.cut(box(-W, W, YT - WALL - TOP_GAP, YT + 5, -10, z0))
    lo = YT - WALL - TOP_GAP        # 위 혀 몸통 바깥면
    for (xa, xb) in TONGUE_X:       # 윗벽 홈에 거는 혀 (경첩)
        p = p.union(box(xa, xb, lo - 1.2, lo, TG_Z0, z0 + 0.01))
        p = p.union(box(xa, xb, lo - 0.01, YT - WALL + TG_OUT, TG_Z0, TG_Z1))
    for ys in SNAP_Y:               # 옆벽 스냅 팔 (립을 아래로 늘린 탄성 팔 + 0.45 mm 돌기)
        for sx in (-1, 1):
            xo = sx * (XW - clr)
            xa, xb = sorted((xo, xo - sx * 1.2))
            p = p.union(box(xa, xb, ys - SN_L / 2, ys + SN_L / 2, SN_Z0, z0 + 0.01))
            bump = (cq.Workplane("XZ").polyline([(xo - sx * 0.01, SN_Z0 + 0.1), (xo + sx * SN_BUMP, SN_Z0 + 0.9),
                                                (xo + sx * SN_BUMP, SN_Z0 + 1.3), (xo - sx * 0.01, SN_Z0 + 1.75)]).close()
                    .extrude(SN_L / 2, both=True).translate((0, ys, 0)))
            p = p.union(bump)
    for sx in ((-1, 1) if USE_BS else ()):   # 아래면 나사 받침 (M3 x 8 접시머리, 바닥면에서 Y 방향)
        x = sx * BS_X
        y0 = YB + WALL - PE + BS_GAP   # v1.8b: 받침이 아랫벽에 닿음 → 나사가 당겨도 움직이지 않음
        t = box(x - 5, x + 5, y0, y0 + 7.5, 5.0, z0 + 0.01)
        t = t.cut(cq.Workplane("YZ").polyline([(y0 - 0.01, 4.99), (y0 + 1.2, 4.99), (y0 - 0.01, 6.2)]).close()
                  .extrude(12).translate((x - 6, 0, 0)))   # v1.8b: 바깥 아래 모서리 모따기 (내려 덮을 때 아랫벽을 타고 들어감)
        t = t.cut(cyl_y(x, BS_Z, PILOT_D, y0 - 1, y0 + 6.5))
        p = p.union(t)
    for x in TOP_SCREWS_X:          # v1.8d: 윗면 나사 받침 (윗벽에 닿음)
        y1 = YT - WALL + PE - BS_GAP
        t = box(x - 5, x + 5, y1 - 7.5, y1, 5.0, z0 + 0.01)
        t = t.cut(cyl_y(x, BS_Z, PILOT_D, y1 - 6.5, y1 + 1))
        p = p.union(t)
    # 버튼 블록: 윗벽 U홈을 채우고 바깥 육각 너트 홈(5.5) + 바닥(2.5)
    bd = BTN_POCKET + BTN_FLOOR
    bt = box(BTN_X - BTN_BLK_HW, BTN_X + BTN_BLK_HW, YT - bd, YT - WALL - TOP_GAP, BTN_BLK_Z0, z0 + 0.01)
    fu = BTN_U - 0.3
    bt = bt.union(cyl_y(BTN_X, BTN_Z, fu, YT - WALL - TOP_GAP - 0.05, YT)).union(
        box(BTN_X - fu / 2, BTN_X + fu / 2, YT - WALL - TOP_GAP - 0.05, YT, BTN_Z, (Z_BACK if FRONT_COVER else z0 + 0.01)))   # v1.8j A: U홈을 뒤판 두께까지 채움
    bt = bt.cut(cq.Workplane("XZ").workplane(offset=-(YT + 1)).center(BTN_X, BTN_Z)
                .polygon(6, BTN_NUT_AF / math.cos(math.pi / 6)).extrude(BTN_POCKET + 1))
    bt = bt.cut(cq.Workplane("XZ").workplane(offset=-(YT + 0.01)).center(BTN_X, BTN_Z)   # v1.8: 입구 모따기 0.4
                .polygon(6, (BTN_NUT_AF + 0.8) / math.cos(math.pi / 6))
                .workplane(offset=0.4).polygon(6, BTN_NUT_AF / math.cos(math.pi / 6)).loft())
    bt = bt.cut(cyl_y(BTN_X, BTN_Z, BTN_D, YT - bd - 1, YT + 1))
    p = p.union(bt)
    # v1.8g: 나사 받침 구멍을 맨 마지막에 다시 뚫음 (v1.8f까지는 패널 누름 띠가 구멍 안쪽을 메워
    #        윗면 구멍 깊이가 1.4 mm뿐이었음. 아랫면도 3.75 mm). 이제 6.5 mm 끝까지 빈 구멍
    for sx in ((-1, 1) if USE_BS else ()):
        y0 = YB + WALL - PE + BS_GAP
        p = p.cut(cyl_y(sx * BS_X, BS_Z, PILOT_D, y0 - 1, y0 + 6.5))
    for x in TOP_SCREWS_X:
        y1 = YT - WALL + PE - BS_GAP
        p = p.cut(cyl_y(x, BS_Z, PILOT_D, y1 - 6.5, y1 + 1))
    return p


# =============== 2b. 수납함 ===============
def back_pod(mode=None):
    z0 = Z_BACK
    outer = rrect(2 * POD_X, POD_Y1 - POD_Y0, POD_R, z0, POD_Z1, 0, POD_CY)
    p = outer.faces(">Z").edges().chamfer(1.5)
    p = p.cut(rrect(POD_IW, POD_IH, POD_R - POD_WALL, z0 - 1, ZF, 0, POD_CY))
    for (x, y) in POD_SCREWS:
        b = cyl_z(x, y, POD_BOSS, z0, ZF + 0.01)
        b = b.union(box(min(x, math.copysign(POD_X, x)), max(x, math.copysign(POD_X, x)),
                        y - POD_BOSS / 2, y + POD_BOSS / 2, z0, ZF + 0.01))
        p = p.union(b.intersect(outer))
        hole = (cyl_z(x, y, INSERT_D, z0 - 1, z0 + INSERT_DEPTH) if (mode or SCREW_MODE) == "insert"
                else cyl_z(x, y, PILOT_D, z0 - 1, z0 + 9.5))
        p = p.cut(hole)

    # ---- CR123A 배터리 칸: v1.6부터 별도 부품(2d_battery_box). 수납함에는 뚜껑 크기 구멍과 고정 나사 구멍만 ----
    bw, bh = BAY_IN
    lw, lh = LID
    p = p.cut(rrect(lw + 0.4, lh + 0.4, 3.2, ZF - 1, POD_Z1 + 1, 0, BAY_Y))
    for sx in (-1, 1):
        x = sx * BOX_TAB_X
        p = p.cut(cyl_z(x, BAY_Y, CLEAR_D, ZF - 1, POD_Z1 + 1))
        p = p.cut(cq.Workplane("XY").workplane(offset=POD_Z1 - 1.7).center(x, BAY_Y).circle(CLEAR_D / 2)
                  .workplane(offset=1.71).circle(3.2).loft())
    # 뚜껑 여는 손가락 홈
    p = p.cut(box(-6, 6, BAY_Y - lh / 2 - 3.0, BAY_Y - lh / 2 + 0.5, POD_Z1 - 1.2, POD_Z1 + 1))

    # ---- 위치 맞춤 울타리 ----
    def fence_at(cx, cy, w, h, hgt=1.5, t=1.2):
        return rrect(w + 2 * t, h + 2 * t, 1.0, ZF - hgt, ZF + 0.01, cx, cy).cut(
            box(cx - w / 2, cx + w / 2, cy - h / 2, cy + h / 2, ZF - hgt - 1, ZF + 1))

    def corner_posts(cx, cy, w, h, post):
        g = None
        for sx in (-1, 1):
            for sy in (-1, 1):
                x, y = cx + sx * w / 2, cy + sy * h / 2
                k = box(min(x, x - sx * 3), max(x, x - sx * 3), min(y, y - sy * 3), max(y, y - sy * 3), ZF - post, ZF + 0.01)
                LT_ = 2.0   # v1.8j: L 안내 두께 1.2 → 2.0, 길이 5 → 6, 바깥 모서리 45° 버팀(높이 6)
                for (a0, a1, b0, b1) in [(min(x, x + sx * LT_), max(x, x + sx * LT_), min(y - sy * 6, y + sy * LT_), max(y - sy * 6, y + sy * LT_)),
                                         (min(x - sx * 6, x + sx * LT_), max(x - sx * 6, x + sx * LT_), min(y, y + sy * LT_), max(y, y + sy * LT_))]:
                    k = k.union(box(a0, a1, b0, b1, ZF - post - 1.8, ZF + 0.01))
                xo, yo = x + sx * LT_, y + sy * LT_
                zb_ = max(ZF - post - 1.8, Z_BACK + 0.3)   # v1.8k: 살대를 안내 끝 가까이까지 (뒤판 높이 위에서 멈춤)
                gus = (cq.Workplane("XY").workplane(offset=zb_).center(xo + sx * 0.5, yo + sy * 0.5).rect(1.0, 1.0)
                       .workplane(offset=ZF + 0.01 - zb_).center(sx * 1.5, sy * 1.5).rect(4.0, 4.0).loft())
                if sx > 0:   # HAT 쪽(-x)은 대각 버팀·x 방향 살대 없음 (HAT 기판과 간섭)
                    k = k.union(gus)
                for (dx, dy) in (((sx, 0), (0, sy)) if sx > 0 else ((0, sy),)):   # L 두 팔 바깥면에 삼각 살대 (두께 1.6, 천장에서 4 mm → 끝 0.6)
                    if dx:
                        rib = (cq.Workplane("XZ").polyline([(xo - dx * 0.01, ZF + 0.01), (xo + dx * 4.0, ZF + 0.01), (xo + dx * 0.6, zb_), (xo - dx * 0.01, zb_)])
                               .close().extrude(0.8, both=True).translate((0, y - sy * 4.0, 0)))
                    else:
                        rib = (cq.Workplane("YZ").polyline([(yo - dy * 0.01, ZF + 0.01), (yo + dy * 4.0, ZF + 0.01), (yo + dy * 0.6, zb_), (yo - dy * 0.01, zb_)])
                               .close().extrude(0.8, both=True).translate((x - sx * 4.0, 0, 0)))
                    k = k.union(rib)
                g = k if g is None else g.union(k)
        return g

    # Driver HAT
    # v1.6 보강: 기둥 굵게(아래 Ø8, 위 Ø7 = 헤더 쪽 여유) + 뿌리 원뿔 필렛 + 방사형 리브 4개, 40핀 헤더 자리는 비움
    hy0, hy1 = sorted((HAT_Y + HAT_HDR_SIDE * 7.2, HAT_Y + HAT_HDR_SIDE * 13.8))
    hdr_keep = box(HAT_X - 26.5, HAT_X + 26.5, hy0, hy1, ZF - HAT_POST - 2, ZF + 1)
    for (x, y) in HAT_HOLES:
        top = (y - HAT_Y) * HAT_HDR_SIDE > 0   # 헤더 쪽 기둥
        d = HAT_STANDOFF_D_TOP if top else HAT_STANDOFF_D
        st = cyl_z(x, y, d, ZF - HAT_POST, ZF + 0.01)
        cone = (cq.Workplane("XY").workplane(offset=ZF - HAT_ROOT_H).center(x, y).circle(d / 2)
                .workplane(offset=HAT_ROOT_H + 0.01).circle(d / 2 + HAT_ROOT_W).loft())
        st = st.union(cone)
        for ang in (0, 90, 180, 270):
            r0 = d / 2
            fin = (cq.Workplane("XZ").polyline([(r0 - 0.8, ZF + 0.01), (r0 + HAT_RIB_L, ZF + 0.01), (r0 - 0.8, ZF - HAT_RIB_H)])
                   .close().extrude(HAT_RIB_T / 2, both=True)
                   .rotate((0, 0, 0), (0, 0, 1), ang).translate((x, y, 0)))
            st = st.union(fin)
        st = st.cut(hdr_keep.cut(cyl_z(x, y, d, ZF - HAT_POST - 3, ZF + 2)))
        # v1.8: PCB 면적 안쪽(+0.5)은 Ø6 기둥만 남김 (뒷면 커넥터와 간섭하던 원뿔·안쪽 리브 제거). 보강은 PCB 밖으로만
        keep = cyl_z(x, y, d, ZF - HAT_POST - 5, ZF + 4)
        if not top:   # v1.8b: 헤더 반대쪽 두 기둥은 바깥쪽 원뿔 반쪽·리브 1개 제거 (HAT 뒷면 커넥터 간섭). 기둥 Ø8은 그대로
            so = -HAT_HDR_SIDE
            ya, yb = sorted((y + so * 1.0, y + so * 20))
            st = st.cut(box(x - 20, x + 20, ya, yb, ZF - HAT_POST - 4, ZF + 3).cut(keep))
        # v1.8c: 보강이 RTC 영역 · 배터리 칸으로 넘어가지 않게 자름
        st = st.cut(box(HAT_REINF_XMAX, 200, -200, 200, ZF - HAT_POST - 4, ZF + 3).cut(keep))
        st = st.cut(box(-200, 200, HAT_REINF_YMAX, 200, ZF - HAT_POST - 4, ZF + 3).cut(keep))
        p = p.union(st)
        p = p.cut(cyl_z(x, y, HAT_PILOT_D, ZF - HAT_POST - 1, ZF - HAT_POST + HAT_PILOT_DEPTH))
    # RTC (DS3231 ZS-042: CR2032 홀더 면이 수납함 천장 쪽)
    p = p.union(corner_posts(RTC["x"], RTC["y"], RTC["w"], RTC["h"], RTC["post"]).intersect(
        box(-200, 200, -200, -3.6, -100, 100)))   # v1.8j: 배터리 함(y -2.8~)과 0.8 띄움
    # v1.8b: RTC 딸깍 스냅 팔 2개 (보드 긴 변 가운데). 보드를 앞에서 밀어 올리면 팔이 벌어졌다가 갈고리가 보드 앞면에 걸림
    zbf = ZF - RTC["post"] - 1.6            # 보드 앞면 (보드 22 x 38 x 1.6)
    for sx in (-1, 1):
        xin = RTC["x"] + sx * (11.0 + RTC_ARM_GAP)      # 팔 안쪽면
        xa, xb = sorted((xin, xin + sx * RTC_ARM_T))
        zc = zbf - 0.15                                  # 걸림면
        arm = box(xa, xb, RTC["y"] - RTC_ARM_W / 2, RTC["y"] + RTC_ARM_W / 2, zc - RTC_HOOK_H, ZF + 0.01)
        xo = xin + sx * RTC_ARM_T     # v1.8j: 팔 뿌리 바깥쪽 버팀 (천장에서 5 mm, 폭 3)
        arm = arm.union(cq.Workplane("XZ").polyline([(xo - sx * 0.01, ZF + 0.01), (xo + sx * 3.0, ZF + 0.01), (xo - sx * 0.01, ZF - 5.0)]).close()
                        .extrude(RTC_ARM_W / 2, both=True).translate((0, RTC["y"], 0)))
        hk = (cq.Workplane("XZ").polyline([(xin, zc), (xin - sx * RTC_HOOK, zc), (xin, zc - RTC_HOOK_H)]).close()
              .extrude(RTC_ARM_W / 2, both=True).translate((0, RTC["y"], 0)))
        p = p.union(arm).union(hk)
    # v1.8: RTC 상자(울타리)·뚜껑 삭제 → 모서리 받침 4개 + L 안내 + 양면 폼 테이프
    # 받침대 회전축 (v1.8g): 나사·너트 대신 옆벽 원통 핀 Ø5 + 안쪽 보강 블록. 핀 끝 1 mm 모따기 (다리를 벌려 딸깍 끼움)
    for sx in (-1, 1):
        xi, xo = sx * (POD_X - POD_WALL - 10.0), sx * (POD_X - 0.5)
        p = p.union(box(min(xi, xo), max(xi, xo), ST_AXIS_Y - 6.0, ST_AXIS_Y + 6.0, z0, ZF + 0.01))
        xa, xb = POD_X - 1.0, ST_X_IN + ST_PIN_L - 1.0
        pin = cq.Workplane("YZ").workplane(offset=xa).center(ST_AXIS_Y, ST_AXIS_Z).circle(ST_PIN_D / 2).extrude(xb - xa)
        pin = pin.union(cq.Workplane("XY").add(cq.Solid.makeCone(ST_PIN_D / 2, ST_PIN_D / 2 - 1.0, 1.0,
                                                                 cq.Vector(xb - 0.01, ST_AXIS_Y, ST_AXIS_Z), cq.Vector(1, 0, 0))))
        # 핀 뿌리 필렛 대신 원뿔 보강 (Ø5 → Ø7, 길이 1)
        pin = pin.union(cq.Workplane("XY").add(cq.Solid.makeCone(ST_PIN_D / 2 + 1.0, ST_PIN_D / 2, 1.0,
                                                                 cq.Vector(POD_X - 0.01, ST_AXIS_Y, ST_AXIS_Z), cq.Vector(1, 0, 0))))
        pin = pin.intersect(box(0, 100, -100, 100, Z_BACK + 0.3, 100))   # 뒤판 위로만
        if sx < 0:
            pin = pin.mirror("YZ")
        p = p.union(pin)
        # v1.8i: 받침대 접힘 딸깍 돌기 (Y 방향 반원 막대, 끝 둥글게)
        dz = ST_Z0 + ST_T / 2
        rid = (cq.Workplane("XZ").workplane(offset=-(ST_DET_Y + ST_DET_L / 2)).center(POD_X + ST_DET_X, dz)
               .circle(ST_DET_R).extrude(ST_DET_L)).intersect(box(POD_X - 0.5, POD_X + 3, -200, 200, -100, 100))
        p = p.union(rid if sx > 0 else rid.mirror("YZ"))

    # 키홀 1개 + 덮개
    for (x, y) in KH:
        hood = rrect(KH_HEAD + 2 * KH_WALL, KH_HEAD + KH_SLOT + 2 * KH_WALL, 2, ZF - 3.5, ZF + 0.01, x, y + KH_SLOT / 2)
        hood = hood.cut(rrect(KH_HEAD, KH_HEAD + KH_SLOT, KH_HEAD / 2 - 0.01, ZF - 2.5, ZF + 0.5, x, y + KH_SLOT / 2))
        p = p.union(hood)
        p = p.cut(cyl_z(x, y, KH_HEAD, ZF - 1, POD_Z1 + 1))
        p = p.cut(box(x - KH_NECK / 2, x + KH_NECK / 2, y, y + KH_SLOT, ZF - 1, POD_Z1 + 1))
        p = p.cut(cyl_z(x, y + KH_SLOT, KH_NECK, ZF - 1, POD_Z1 + 1))

    for (txt, size, y, kind) in [("MANTIS", 8, -22 + POD_DY, "bold"), ("e-Paper Calendar", 4.5, -32 + POD_DY, "regular")]:
        p = p.cut(cq.Workplane("XY").workplane(offset=POD_Z1 - 0.6).center(0, y)
                  .text(txt, size, 1.0, kind=kind, combine=False))
    # 고무발 자리 4곳 (벽에서 미끄러짐·기울어짐 방지)
    for (x, y) in BUMPERS:
        p = p.cut(cyl_z(x, y, 10.4, POD_Z1 - 0.8, POD_Z1 + 1))
    return p


def rtc_box():
    cx, cy, w, h = RTC["x"], RTC["y"], RTC["w"], RTC["h"]
    ix0, ix1 = cx - w / 2 - RTC_GAP, min(cx + w / 2 + RTC_GAP, POD_IW / 2)
    iy0, iy1 = cy - h / 2 - RTC_GAP, cy + h / 2 + RTC_GAP
    return ix0, ix1, iy0, iy1


def rtc_fence(p):
    ix0, ix1, iy0, iy1 = rtc_box()
    t = RTC_FT
    f = box(ix0 - t, ix1 + t, iy0 - t, iy1 + t, RTC_ZOPEN, ZF + 0.01).cut(box(ix0, ix1, iy0, iy1, RTC_ZOPEN - 1, ZF + 1))
    f = f.intersect(box(-POD_IW / 2, POD_IW / 2, -100, 100, 0, 100))
    p = p.union(f)
    # 걸쇠 손가락: 위·아래 벽에 슬릿 2줄 → 벽이 휘며 뚜껑 갈고리가 창에 걸림
    for (yw, xs) in ((iy1, RTC_SNAP_X[0]), (iy0, RTC_SNAP_X[1])):
        ya, yb2 = (yw - 0.1, yw + t + 0.1) if yw == iy1 else (yw - t - 0.1, yw + 0.1)
        for sx in (-1, 1):
            p = p.cut(box(xs + sx * 4.0 - 0.4, xs + sx * 4.0 + 0.4, ya, yb2, RTC_ZOPEN - 1, ZF - 3.0))
        p = p.cut(box(xs - 3.0, xs + 3.0, ya, yb2, RTC_ZOPEN + 1.6, RTC_ZOPEN + 2.8))   # 걸쇠 창
    # 배선 홈 (위벽, 하네스 쪽)
    p = p.cut(box(ix0 + 4.0, ix0 + 10.0, iy1 - 0.1, iy1 + t + 0.1, RTC_ZOPEN - 1, RTC_ZOPEN + 3.5))
    return p


def rtc_cover():
    """2e. RTC 뚜껑: 평판 + 걸쇠 탭 2개 + 보드 누름 핀 4개. 평판을 베드에 두고 출력(서포트 없음)."""
    ix0, ix1, iy0, iy1 = rtc_box()
    t = RTC_FT
    z1 = RTC_ZOPEN - 0.05
    c = rrect(ix1 + t - (ix0 - t) - 0.4, iy1 - iy0 + 2 * t - 0.4, 1.2, z1 - RTC_CT, z1,
              (ix0 + ix1) / 2, (iy0 + iy1) / 2)
    c = c.intersect(box(-POD_IW / 2 + 0.2, POD_IW / 2 - 0.2, -100, 100, 0, 40))
    # 수납함 나사 보스 피함
    for (x, y) in POD_SCREWS:
        c = c.cut(cyl_z(x, y, POD_BOSS + 0.8, 0, 40))
        sx = math.copysign(1, x)
        c = c.cut(box(min(x, sx * 80), max(x, sx * 80), y - POD_BOSS / 2 - 0.4, y + POD_BOSS / 2 + 0.4, 0, 40))
    # 배선 홈 자리
    c = c.cut(box(ix0 + 4.0, ix0 + 10.0, iy1 - 0.6, iy1 + t + 1, 0, 40))
    zb = RTC_ZOPEN + 0.1
    for (yw, xs, sgn) in ((iy1, RTC_SNAP_X[0], 1), (iy0, RTC_SNAP_X[1], -1)):
        y_out = yw - sgn * 0.25            # 탭 바깥면 (벽 안쪽면에서 0.25 띄움)
        y_in = y_out - sgn * 1.1
        tab = box(xs - 2.6, xs + 2.6, min(y_in, y_out), max(y_in, y_out), z1 - 0.01, zb + 2.9)
        # 갈고리: 아랫면 평평(걸림), 윗면 경사(끼울 때 밀려 들어감)
        hook = (cq.Workplane("YZ").polyline([(y_out, zb + 1.6), (y_out + sgn * 0.6, zb + 1.6),
                                              (y_out + sgn * 0.6, zb + 2.0), (y_out, zb + 2.8)]).close()
                .extrude(5.2).translate((xs - 2.6, 0, 0)))
        c = c.union(tab).union(hook)
    # 보드 누름 핀 4개 (모서리 기둥 반대편에서 보드를 받침)
    cx, cy, w, h = RTC["x"], RTC["y"], RTC["w"], RTC["h"]
    zb_board = ZF - RTC["post"] - 1.6
    for sx in (-1, 1):
        for sy in (-1, 1):
            c = c.union(cyl_z(cx + sx * (w / 2 - 1.8), cy + sy * (h / 2 - 1.8), 2.4, z1 - 0.01, zb_board))
    # 들어 올리는 홈
    c = c.cut(box(ix0 + 12, ix0 + 18, iy0 - t - 1, iy0 - t + 1.2, z1 - RTC_CT - 1, z1 - RTC_CT + 0.6))
    return c


def rtc_cover_print():
    return rtc_cover().mirror("XY")


# =============== 2c. 배터리 뚜껑 ===============

def battery_box(mode=None):
    """2d. CR123A 배터리 칸 (v1.6 분리형). 바닥을 베드에 두고 출력, 위로 갈수록 넓어지는 45도 플랜지라 서포트 없음."""
    bw, bh = BAY_IN
    ow, oh = bw + 2 * BAY_WALL, bh + 2 * BAY_WALL
    lw, lh = LID
    fw, fh = lw + 0.4 + 2 * BAY_FLANGE, lh + 0.4 + 2 * BAY_FLANGE
    t = rrect(ow, oh, 3.0, BAY_FLOOR[0], ZF, 0, BAY_Y)
    # 뚜껑 나사 보스 (바닥부터 세워 서포트 없음)
    for sx in (-1, 1):
        t = t.union(cyl_z(sx * LID_SCREW_X, BAY_Y, 7.5, BAY_FLOOR[0], ZF))
        t = t.union(box(min(sx * (bw / 2), sx * LID_SCREW_X), max(sx * (bw / 2), sx * LID_SCREW_X),
                        BAY_Y - 3.75, BAY_Y + 3.75, BAY_FLOOR[0], ZF))
    # 플랜지 (천장 안쪽면에 닿는 판) + 아래 45도 경사
    hch = (fw - ow) / 2
    fl = rrect(fw, fh, 4.0, ZF - BAY_FLANGE_T, ZF, 0, BAY_Y)
    ch = (cq.Workplane("XY").workplane(offset=ZF - BAY_FLANGE_T - hch).center(0, BAY_Y).rect(ow, oh)
          .workplane(offset=hch + 0.01).rect(fw, fh).loft())
    fl = fl.union(ch)
    # 고정 탭 2개 (벽 쪽에서 접시머리 M3 x 8) + 아래 쐐기
    for sx in (-1, 1):
        x0, x1 = sorted((sx * (fw / 2 - 5), sx * (BOX_TAB_X + 5)))
        fl = fl.union(box(x0, x1, BAY_Y - 5, BAY_Y + 5, ZF - BAY_FLANGE_T, ZF))
        xin = sx * (fw / 2 - 5)
        wedge = (cq.Workplane("XZ").polyline([(xin, ZF - BAY_FLANGE_T), (sx * (BOX_TAB_X + 5), ZF - BAY_FLANGE_T),
                                              (xin, ZF - BAY_FLANGE_T - abs(BOX_TAB_X + 5 - abs(xin)) - 0.01)])
                 .close().extrude(5, both=True).translate((0, BAY_Y, 0)))
        fl = fl.union(wedge)
    fl = fl.intersect(box(-POD_X, POD_X, BOX_FL_Y[0], BOX_FL_Y[1], 0, ZF + 1))   # RTC 기둥·하네스 보드 울타리·키홀 덮개 피함
    t = t.union(fl)
    # 칸 안쪽
    t = t.cut(rrect(bw, bh, 1.5, BAY_FLOOR[1], ZF + 1, 0, BAY_Y))
    # 배선 구멍 (칸 윗벽) → 하네스 보드 쪽
    t = t.cut(box(-16, -8, BAY_Y + bh / 2 - 0.1, BAY_Y + fh / 2 + 1, BAY_FLOOR[1], BAY_FLOOR[1] + 4))
    # 홀더 고정 구멍: 가운데 M3 + 양쪽 긴 구멍
    t = t.cut(cyl_z(0, BAY_Y, 3.3, BAY_FLOOR[0] - 1, BAY_FLOOR[1] + 1))
    for sx in (-1, 1):
        sl = box(min(sx * 7.0, sx * 21.0), max(sx * 7.0, sx * 21.0), BAY_Y - 1.65, BAY_Y + 1.65, BAY_FLOOR[0] - 1, BAY_FLOOR[1] + 1)
        sl = sl.union(cyl_z(sx * 7.0, BAY_Y, 3.3, BAY_FLOOR[0] - 1, BAY_FLOOR[1] + 1)).union(
            cyl_z(sx * 21.0, BAY_Y, 3.3, BAY_FLOOR[0] - 1, BAY_FLOOR[1] + 1))
        t = t.cut(sl)
    # 뚜껑 나사 구멍 + 고정 탭 나사 구멍
    for sx in (-1, 1):
        x = sx * LID_SCREW_X
        if (mode or SCREW_MODE) == "insert":
            t = t.cut(cyl_z(x, BAY_Y, INSERT_D, ZF - INSERT_DEPTH, ZF + 1))
        else:
            t = t.cut(cyl_z(x, BAY_Y, PILOT_D, ZF - 8.5, ZF + 1))
        t = t.cut(cyl_z(sx * BOX_TAB_X, BAY_Y, PILOT_D, ZF - 6.5, ZF + 1))
    return t


def battery_lid():
    lw, lh = LID
    z1 = POD_Z1
    l = rrect(lw, lh, 3.0, z1 - LID_T, z1, 0, BAY_Y)
    for sx in (-1, 1):
        x = sx * LID_SCREW_X
        l = l.cut(cyl_z(x, BAY_Y, CLEAR_D, z1 - LID_T - 1, z1 + 1))
        # 접시머리 M3 (90°)
        l = l.cut(cq.Workplane("XY").workplane(offset=z1 - 1.7).center(x, BAY_Y).circle(CLEAR_D / 2)
                  .workplane(offset=1.71).circle(3.0).loft())
    # 배터리 방향 표시
    l = l.cut(cq.Workplane("XY").workplane(offset=z1 - 0.5).center(0, BAY_Y)
              .text("+   CR123A   -", 4.5, 0.6, combine=False))
    return l


# =============== 3. 버튼 캡 ===============
def button_cap():
    yw = YT - WALL
    shaft = (cq.Workplane("XZ").workplane(offset=-yw).center(BTN_X, BTN_Z)
             .circle(BTN_D / 2 - 0.25).extrude(-(WALL + 1.2)))
    flange = (cq.Workplane("XZ").workplane(offset=-(yw - 1.2)).center(BTN_X, BTN_Z)
              .circle(4.0).extrude(-1.2))
    return shaft.union(flange)


# =============== 4. 패널 클립 ===============
def clip(x=0.0, y=0.0, ang=0.0, zb=CLIP_POST_TOP):
    """허브 바닥 = 기둥 윗면(zb). 팔이 ang 방향으로 뻗고 끝에서 손가락이 패널 뒷면까지 내려감."""
    t = CLIP_T
    hub = cq.Workplane("XY").workplane(offset=zb).circle(CLIP_POST_D / 2).extrude(t)
    arm = box(0, CLIP_REACH, -2.75, 2.75, zb, zb + t)
    tip = cq.Workplane("XY").workplane(offset=zb).center(CLIP_REACH - 2.75, 0).circle(2.75).extrude(t)
    finger = box(CLIP_REACH - 5.0, CLIP_REACH - 0.25, -2.5, 2.5, FINGER_Z - (zb - CLIP_POST_TOP), zb + 0.01)
    c = hub.union(arm).union(tip).union(finger)
    c = c.cut(cyl_z(0, 0, CLEAR_D, zb - 1, zb + t + 1))
    return c.rotate((0, 0, 0), (0, 0, 1), ang).translate((x, y, 0))


def clips_in_place():
    c = None
    for (x, y, a) in CLIPS:
        k = clip(x, y, a)
        c = k if c is None else c.union(k)
    return c


def clip_print():
    # 출력 방향: 허브·팔이 바닥, 손가락이 위로 (서포트 없음)
    return clip().mirror("XY").translate((0, 0, CLIP_POST_TOP + CLIP_T))



# =============== 5. PBS-110 컬러 캡 (v1.6) ===============
CAP_OD, CAP_H, CAP_TOP = 8.0, 4.0, 1.2
CAP_FITS = (5.4, 5.7, 6.0)   # 버튼 지름에 맞춰 하나 고름(끼움 구멍 지름)
def color_cap(bore=5.7):
    """버튼 머리에 씌우는 캡. 닫힌 윗면을 베드에 두고 출력(서포트 없음)."""
    c = cq.Workplane("XY").circle(CAP_OD / 2).extrude(CAP_H).edges("<Z").chamfer(0.6)
    c = c.cut(cq.Workplane("XY").workplane(offset=CAP_TOP).circle(bore / 2).extrude(CAP_H))
    c = c.cut(cq.Workplane("XY").workplane(offset=CAP_H - 0.5).circle(bore / 2)
              .workplane(offset=0.51).circle(bore / 2 + 0.4).loft())
    return c


# =============== 2f. USB-C 마개 (v1.7) ===============
def usb_plug():
    """왼쪽 옆벽 USB-C 구멍을 막는 마개. 평소엔 끼워 두고, 펌웨어 업데이트 때 배터리를 뺀 뒤 손톱으로 빼냄.
    벽 안쪽으로 1.9 mm만 들어가 SuperMini USB 단자에 닿지 않음. 마찰 리브 4개로 고정. 바깥 판을 바닥에 두고 출력."""
    xo = W / 2
    depth = WALL - 0.3
    body = (cq.Workplane("YZ").workplane(offset=xo - depth).center(MINI["y"], USB_Z)
            .rect(USB_CUT_W - 0.3, USB_CUT_H - 0.3).extrude(depth).edges("|X").fillet(2.2))
    fl = (cq.Workplane("YZ").workplane(offset=xo).center(MINI["y"], USB_Z)
          .rect(USB_CUT_W + 3.0, USB_CUT_H + 3.0).extrude(1.0).edges("|X").fillet(3.0))
    fl = fl.faces(">X").edges().chamfer(0.4)
    p = body.union(fl)
    # 마찰 리브 (위·아래 면에 0.25 mm 돌출)
    for sy in (-1, 1):
        for dz in (-1, 1):
            p = p.union(box(xo - depth, xo, MINI["y"] + sy * 3.0 - 0.6, MINI["y"] + sy * 3.0 + 0.6,
                            USB_Z + dz * (USB_CUT_H / 2 - 0.15) - (0.0 if dz > 0 else 0.25),
                            USB_Z + dz * (USB_CUT_H / 2 - 0.15) + (0.25 if dz > 0 else 0.0)))
    # 손톱 홈 (아래쪽 가장자리)
    p = p.cut(box(xo + 0.4, xo + 1.1, MINI["y"] - 3, MINI["y"] + 3, USB_Z - USB_CUT_H / 2 - 1.6, USB_Z - USB_CUT_H / 2 - 0.6))
    return p


# =============== 6. 탁상 받침대 (v1.7) ===============
def stand_print():
    """v1.8j 출력용: 다리를 가로대 바깥 모서리 기준으로 ST_TOE 만큼 안쪽으로 오므림"""
    st = stand(False)
    yj = ST_FOOT_Y + ST_BAR_W / 2
    out = st
    for sx in (-1, 1):
        reg = box(min(sx * (ST_X_IN - 0.01), sx * 100), max(sx * (ST_X_IN - 0.01), sx * 100), yj, 200, -100, 100)
        piece = st.intersect(reg)
        out = out.cut(reg)
        piece = piece.rotate((sx * (ST_X_IN + ST_W), yj, 0), (sx * (ST_X_IN + ST_W), yj, 1), sx * ST_TOE)
        out = out.union(piece)
    return out


def stand(opened=False):
    """ㄷ자 받침대. 다리 2개가 수납함 옆을 따라 뒤판 위에 납작하게 놓이고, 아래 가로대가 수납함 밑을 지남.
    회전축 = 수납함 옆 원통 핀 Ø6 (v1.8h: 축 둘레 Ø12 허브). 축 뒤 꼬리의 경사면이 30도에서 뒤판에 닿아 멈춤. 아랫면(평평한 면)을 바닥에 두고 출력."""
    z0, z1 = ST_Z0, ST_Z0 + ST_T
    st = None
    for sx in (-1, 1):
        x0, x1 = sorted((sx * ST_X_IN, sx * (ST_X_IN + ST_W)))
        leg = box(x0, x1, ST_FOOT_Y - ST_BAR_W / 2, ST_AXIS_Y + ST_TAIL, z0, z1)
        hx0, hx1 = sorted((sx * ST_X_IN, sx * (ST_X_IN + ST_HW)))
        leg = leg.union(box(hx0, hx1, ST_AXIS_Y - (ST_HL - ST_TAIL), ST_AXIS_Y + ST_TAIL, z0, z1))
        # 패드 → 다리 경사 이음 (응력 집중 완화)
        g = (cq.Workplane("XY").polyline([(sx * (ST_X_IN + ST_W), ST_AXIS_Y - (ST_HL - ST_TAIL)),
                                          (sx * (ST_X_IN + ST_HW), ST_AXIS_Y - (ST_HL - ST_TAIL)),
                                          (sx * (ST_X_IN + ST_W), ST_AXIS_Y - (ST_HL - ST_TAIL) - 10)]).close()
             .extrude(z1 - z0).translate((0, 0, z0)))
        leg = leg.union(g)
        st = leg if st is None else st.union(leg)
    if ST_BAR:
        st = st.union(box(-(ST_X_IN + ST_W), ST_X_IN + ST_W, ST_FOOT_Y - ST_BAR_W / 2, ST_FOOT_Y + ST_BAR_W / 2, z0, z1))
    st = st.edges("|Z").fillet(1.5)
    # v1.8h: 축 둘레 원통 허브 (Ø12, 패드 폭 전체) + 허브 → 다리 경사 이음
    for sx in (-1, 1):
        xa = ST_X_IN
        hub = cq.Workplane("YZ").workplane(offset=xa).center(ST_AXIS_Y, ST_AXIS_Z).circle(ST_HUB_R).extrude(ST_HW)
        ramp = (cq.Workplane("YZ").polyline([(ST_AXIS_Y, z1 - 0.01), (ST_AXIS_Y, ST_AXIS_Z + ST_HUB_R),
                                             (ST_AXIS_Y - 4.0, ST_AXIS_Z + ST_HUB_R), (ST_AXIS_Y - 16.0, z1 - 0.01)]).close()
                .extrude(ST_HW).translate((xa, 0, 0)))
        hb = hub.union(ramp)
        st = st.union(hb if sx > 0 else hb.mirror("YZ"))    # 회전축 구멍
    for sx in (-1, 1):   # v1.8i: 접힘 딸깍 홈 (다리 안쪽면, 돌기보다 반지름 0.3 크고 2 mm 김)
        dz = ST_Z0 + ST_T / 2
        g = (cq.Workplane("XZ").workplane(offset=-(ST_DET_Y + ST_DET_L / 2 + 1.0)).center(POD_X + ST_DET_X, dz)
             .circle(ST_DET_R + 0.3).extrude(ST_DET_L + 2.0))
        st = st.cut(g if sx > 0 else g.mirror("YZ"))
    hd = ST_PIN_D + 2 * ST_PIN_CLR
    st = st.cut(cq.Workplane("YZ").workplane(offset=-100).center(ST_AXIS_Y, ST_AXIS_Z).circle(hd / 2).extrude(200))
    for sx in (-1, 1):   # 안쪽면 입구 모따기 0.8 + 핀 뿌리 원뿔 자리
        c = cq.Workplane("XY").add(cq.Solid.makeCone(hd / 2 + 1.3, hd / 2, 1.3, cq.Vector(ST_X_IN - 0.01, ST_AXIS_Y, ST_AXIS_Z), cq.Vector(1, 0, 0)))
        st = st.cut(c if sx > 0 else c.mirror("YZ"))
    # 멈춤 경사면: 열린 상태에서 뒤판면(z = Z_BACK) 아래가 되는 부분을 잘라냄
    cut = box(-100, 100, -40, 40, -40, -(ST_AXIS_Z - Z_BACK))   # 축 기준 좌표
    cut = cut.rotate((0, 0, 0), (1, 0, 0), ST_OPEN).translate((0, ST_AXIS_Y, ST_AXIS_Z))
    st = st.cut(cut.intersect(box(-100, 100, ST_AXIS_Y, ST_AXIS_Y + 50, 0, 60)))
    if opened:
        st = st.rotate((0, ST_AXIS_Y, ST_AXIS_Z), (1, ST_AXIS_Y, ST_AXIS_Z), -ST_OPEN)
    return st

PARTS = {"1_front": front_shell, "2a_back_plate": back_plate, "2b_back_pod": back_pod,
         "2c_battery_lid": battery_lid, "2d_battery_box": battery_box, "2f_usb_plug": usb_plug, "6_stand": stand_print}
if CLIPS:
    PARTS["4_panel_clip"] = clip_print
if USE_TACT:
    PARTS["3_button_cap"] = button_cap

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    built = {}
    for name, fn in PARTS.items():
        part = fn()
        built[name] = part
        cq.exporters.export(part, f"{OUT}/{name}.step")
        cq.exporters.export(part, f"{OUT}/{name}.stl", tolerance=0.03, angularTolerance=0.1)
        bb = part.val().BoundingBox()
        print(f"{name}: {bb.xlen:.1f} x {bb.ylen:.1f} x {bb.zlen:.1f} mm  valid={part.val().isValid()}  "
              f"vol={part.val().Volume()/1000:.1f} cm3")
    # 열압입 인서트 버전 (앞판·수납함만 다름)
    for name, fn in (("1_front_INSERT", front_shell), ("2b_back_pod_INSERT", back_pod), ("2d_battery_box_INSERT", battery_box)):
        part = fn("insert")
        cq.exporters.export(part, f"{OUT}/{name}.step")
        cq.exporters.export(part, f"{OUT}/{name}.stl", tolerance=0.03, angularTolerance=0.1)
        print(name, "valid", part.val().isValid())
    asm = cq.Assembly()
    for name, part in built.items():
        if name != "4_panel_clip":
            asm.add(stand() if name == "6_stand" else part, name=name)   # 조립도는 끼운 상태(평행)
    if CLIPS:
        asm.add(clips_in_place(), name="4_panel_clips_x6")
    asm.save(f"{OUT}/assembly.step")
