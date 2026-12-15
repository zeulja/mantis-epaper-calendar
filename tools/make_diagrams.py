# 배선도 생성 (PPT·README용 PNG). 사용: python3 tools/make_diagrams.py <출력폴더>
# v1.7: 전원 CR123A → 커패시터 → 3V3 (LM66100 삭제). v1.4: RTC DS3231 추가. 케이스 그림은 enclosure v1.7 렌더(docs/enclosure17_*.png)를 씀
import sys, os
from PIL import Image, ImageDraw, ImageFont

OUT = sys.argv[1] if len(sys.argv) > 1 else "docs"
os.makedirs(OUT, exist_ok=True)
NOTO = "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"
NOTOB = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"
def F(sz, b=False): return ImageFont.truetype(NOTOB if b else NOTO, sz, index=1)

INK = (30, 34, 40); GRAY = (120, 126, 134); LIGHT = (236, 239, 243); WHITE = (255, 255, 255)
RED = (205, 40, 40); BLUE = (40, 90, 200); GREEN = (30, 140, 80); ORANGE = (220, 120, 20)
PURPLE = (130, 70, 180); TEAL = (20, 140, 150); BROWN = (140, 90, 40); YEL = (200, 160, 0)
NAVY = (22, 52, 96)

def box(g, xy, title=None, fill=LIGHT, outline=INK, w=3, r=12, tf=None):
    g.rounded_rectangle(xy, r, fill=fill, outline=outline, width=w)
    if title:
        g.text(((xy[0] + xy[2]) / 2, xy[1] + 22), title, font=tf or F(24, True), fill=INK, anchor="mm")

def tag(g, x, y, text, color, side="r"):
    """net label (flag)"""
    f = F(19, True); w = g.textlength(text, font=f) + 22; h = 30
    if side == "r":
        pts = [(x, y), (x + 12, y - h / 2), (x + w, y - h / 2), (x + w, y + h / 2), (x + 12, y + h / 2)]
        tx = x + 12 + (w - 12) / 2
    else:
        pts = [(x, y), (x - 12, y - h / 2), (x - w, y - h / 2), (x - w, y + h / 2), (x - 12, y + h / 2)]
        tx = x - 12 - (w - 12) / 2
    g.polygon(pts, fill=color)
    g.text((tx, y), text, font=f, fill=WHITE, anchor="mm")

# ------------------------------------------------------------------
# 1) 배선도
# ------------------------------------------------------------------
W, H = 1800, 1190
im = Image.new("RGB", (W, H), WHITE); g = ImageDraw.Draw(im)

NETS = {  # net: color
    "3V3": RED, "GND": INK, "EPD_DIN": BLUE, "EPD_CLK": GREEN, "EPD_CS": ORANGE, "EPD_DC": PURPLE,
    "EPD_RST": TEAL, "EPD_BUSY": BROWN, "EPD_PWR": YEL, "BTN": NAVY, "RTC_SDA": (60, 160, 60), "RTC_SCL": (170, 80, 160),
}

# --- ESP32-C3 SuperMini ---
sx0, sy0, sx1, sy1 = 720, 170, 1080, 700
CXs = (sx0 + sx1) / 2
box(g, (sx0, sy0, sx1, sy1), None, fill=(250, 250, 252))
g.rounded_rectangle((CXs - 40, sy0 - 26, CXs + 40, sy0 + 6), 6, fill=GRAY)
g.text((CXs, sy0 - 10), "USB-C", font=F(15, True), fill=WHITE, anchor="mm")
g.text((CXs, 410), "ESP32-C3", font=F(30, True), fill=INK, anchor="mm")
g.text((CXs, 448), "SuperMini", font=F(26, True), fill=INK, anchor="mm")
g.text((CXs, 490), "22.5 × 18 mm", font=F(18), fill=GRAY, anchor="mm")
g.text((CXs, 590), "BOOT = GPIO9", font=F(16), fill=GRAY, anchor="mm")
g.text((CXs, 614), "LED = GPIO8", font=F(16), fill=GRAY, anchor="mm")
left = [("5V", None), ("GND", None), ("3V3", None), ("GPIO4", "EPD_CLK"), ("GPIO3", "EPD_BUSY"),
        ("GPIO2", None), ("GPIO1", "EPD_DC"), ("GPIO0", "EPD_PWR")]
right = [("GPIO5", "BTN"), ("GPIO6", "EPD_DIN"), ("GPIO7", "EPD_CS"), ("GPIO8", None), ("GPIO9", None),
         ("GPIO10", "EPD_RST"), ("GPIO20", "RTC_SDA"), ("GPIO21", "RTC_SCL")]
used_left = {"GND", "3V3"}
py = [sy0 + 60 + i * 60 for i in range(8)]
for (name, net), y in zip(left, py):
    g.ellipse((sx0 - 7, y - 7, sx0 + 7, y + 7), fill=WHITE, outline=INK, width=2)
    g.text((sx0 + 16, y), name, font=F(19, True), fill=INK if (net or name in used_left) else GRAY, anchor="lm")
    if net:
        g.line((sx0 - 7, y, sx0 - 60, y), fill=NETS[net], width=5)
        tag(g, sx0 - 60, y, net, NETS[net], "l")
g.text((sx0 + 70, py[0]), "(사용 안 함)", font=F(15), fill=GRAY, anchor="lm")
for (name, net), y in zip(right, py):
    g.ellipse((sx1 - 7, y - 7, sx1 + 7, y + 7), fill=WHITE, outline=INK, width=2)
    g.text((sx1 - 16, y), name, font=F(19, True), fill=INK if net else GRAY, anchor="rm")
    if net:
        g.line((sx1 + 7, y, sx1 + 60, y), fill=NETS[net], width=5)
        tag(g, sx1 + 60, y, net, NETS[net], "r")

# --- e-Paper HAT (B) ---
hx0, hy0, hx1, hy1 = 1500, 170, 1770, 788
box(g, (hx0, hy0, hx1, hy1), None, fill=(250, 250, 252))
g.text(((hx0 + hx1) / 2, hy0 + 28), "Waveshare 7.5\"", font=F(20, True), fill=INK, anchor="mm")
g.text(((hx0 + hx1) / 2, hy0 + 54), "e-Paper HAT (B)", font=F(20, True), fill=INK, anchor="mm")
g.text(((hx0 + hx1) / 2, hy0 + 80), "9핀 케이블 (GH1.25)", font=F(16), fill=GRAY, anchor="mm")
hat = [("VCC", "3V3"), ("GND", "GND"), ("DIN", "EPD_DIN"), ("CLK", "EPD_CLK"), ("CS", "EPD_CS"),
       ("DC", "EPD_DC"), ("RST", "EPD_RST"), ("BUSY", "EPD_BUSY"), ("PWR", "EPD_PWR")]
for i, (name, net) in enumerate(hat):
    y = hy0 + 120 + i * 52
    g.ellipse((hx0 - 7, y - 7, hx0 + 7, y + 7), fill=WHITE, outline=INK, width=2)
    g.text((hx0 + 18, y), name, font=F(21, True), fill=INK, anchor="lm")
    g.line((hx0 - 7, y, hx0 - 50, y), fill=NETS[net], width=5)
    tag(g, hx0 - 50, y, net, NETS[net], "l")
g.text(((hx0 + hx1) / 2, hy1 - 40), "뒷면 Interface Config = 0", font=F(16, True), fill=RED, anchor="mm")
g.text(((hx0 + hx1) / 2, hy1 - 17), "(4-line SPI)", font=F(16), fill=RED, anchor="mm")

# --- RTC DS3231 (ZS-042) ---
rx0, ry0, rx1, ry1 = 1500, 815, 1770, 1010
box(g, (rx0, ry0, rx1, ry1), None, fill=(245, 250, 245))
g.text(((rx0 + rx1) / 2, ry0 + 24), "RTC DS3231", font=F(20, True), fill=INK, anchor="mm")
g.text(((rx0 + rx1) / 2, ry0 + 48), "ZS-042 + CR2032", font=F(15), fill=GRAY, anchor="mm")
for i, (name, net) in enumerate([("VCC", "EPD_PWR"), ("GND", "GND"), ("SDA", "RTC_SDA"), ("SCL", "RTC_SCL")]):
    y = ry0 + 80 + i * 32
    g.ellipse((rx0 - 7, y - 7, rx0 + 7, y + 7), fill=WHITE, outline=INK, width=2)
    g.text((rx0 + 18, y), name, font=F(19, True), fill=INK, anchor="lm")
    g.line((rx0 - 7, y, rx0 - 50, y), fill=NETS[net], width=5)
    tag(g, rx0 - 50, y, net, NETS[net], "l")
g.text((1100, 800), "RTC VCC = GPIO0 (HAT PWR와 공용): 깨어 있을 때만 켜짐", font=F(15, True), fill=(150, 115, 0), anchor="lm")

# --- 버튼 회로 (오른쪽 위, BTN 이름표로 GPIO5와 연결) ---
jx, jy = 1330, 100
g.text((1170, 24), "버튼 회로", font=F(20, True), fill=INK)
tag(g, jx - 60, jy, "BTN", NAVY, "l")
g.line((jx - 60, jy, jx, jy), fill=NAVY, width=5)
g.ellipse((jx - 7, jy - 7, jx + 7, jy + 7), fill=NAVY)
g.line((jx, jy, jx, 50), fill=NAVY, width=4)
g.line((jx, 50, jx + 30, 50), fill=NAVY, width=4)
g.rectangle((jx + 30, 38, jx + 100, 62), outline=INK, width=3, fill=WHITE)
g.text((jx + 65, 50), "1MΩ", font=F(16, True), fill=INK, anchor="mm")
g.line((jx + 100, 50, jx + 130, 50), fill=RED, width=4)
tag(g, jx + 130, 50, "3V3", RED, "r")
g.line((jx, jy, jx + 40, jy), fill=NAVY, width=4)
g.ellipse((jx + 36, jy - 6, jx + 48, jy + 6), outline=INK, width=3)
g.ellipse((jx + 92, jy - 6, jx + 104, jy + 6), outline=INK, width=3)
g.line((jx + 46, jy - 6, jx + 98, jy - 28), fill=INK, width=4)
g.text((jx + 70, jy + 24), "푸시 버튼", font=F(15, True), fill=INK, anchor="mm")
g.line((jx + 104, jy, jx + 130, jy), fill=INK, width=4)
tag(g, jx + 130, jy, "GND", INK, "r")
g.text((1170, 140), "(선택) GPIO5–GND 100nF", font=F(14), fill=GRAY)

# --- 전원부: CR123A → 커패시터 → SuperMini 3V3 (역류 방지 없음) ---
g.text((60, 150), "전원 경로", font=F(26, True), fill=INK)
g.text((60, 188), "CR123A → 커패시터 → SuperMini 3V3 (역류 방지 회로 없음)", font=F(17), fill=GRAY)
g.text((60, 212), "HAT VCC·버튼 풀업도 같은 3V3. 5V 핀은 쓰지 않음", font=F(17), fill=GRAY)
hb0, hb1 = (60, 300), (330, 520)
box(g, hb0 + hb1, None, fill=(235, 245, 255))
g.text((195, 324), "분기 보드 (선택)", font=F(20, True), fill=INK, anchor="mm")
g.text((195, 350), "부품 없음 · 선 연결만", font=F(16, True), fill=BLUE, anchor="mm")
for i, t in enumerate(["+  ← CR123A +", "−  ← CR123A −", "+  → 커패시터+ → 3V3", "−  → 커패시터− → GND", "USB는 배터리를 뺀 뒤에만"]):
    g.text((80, 380 + i * 26), t, font=F(15), fill=INK, anchor="lm")
VOUT_Y, GND_Y = 400, 470
bx0, byy = 60, 610
box(g, (bx0, byy, bx0 + 230, byy + 120), None, fill=(255, 248, 230))
g.text((bx0 + 115, byy + 36), "CR123A", font=F(22, True), fill=INK, anchor="mm")
g.text((bx0 + 115, byy + 66), "3 V 리튬 1차 전지 + 홀더", font=F(15), fill=GRAY, anchor="mm")
g.text((bx0 + 115, byy + 94), "충전 금지 · 스위치 없음", font=F(15, True), fill=RED, anchor="mm")
g.text((bx0 + 40, byy - 14), "+", font=F(22, True), fill=RED, anchor="mm")
g.text((bx0 + 190, byy - 14), "−", font=F(22, True), fill=INK, anchor="mm")
g.line((bx0 + 55, byy, bx0 + 55, hb1[1]), fill=RED, width=5)
g.line((bx0 + 175, byy, bx0 + 175, hb1[1]), fill=INK, width=5)
# VOUT → 3V3 핀, GND → GND 핀
g.line((hb1[0], VOUT_Y, 530, VOUT_Y), fill=RED, width=5)
g.line((530, VOUT_Y, 530, py[2]), fill=RED, width=5)
g.line((530, py[2], sx0 - 7, py[2]), fill=RED, width=5)
g.text((340, VOUT_Y - 14), "+3V", font=F(15, True), fill=RED, anchor="lm")
g.text((340, GND_Y - 14), "GND", font=F(15, True), fill=INK, anchor="lm")
g.line((hb1[0], GND_Y, 470, GND_Y), fill=INK, width=5)
g.line((470, GND_Y, 470, py[1]), fill=INK, width=5)
g.line((470, py[1], sx0 - 7, py[1]), fill=INK, width=5)
# 커패시터 (GND 줄과 3V3 줄 사이)
CX_ = 640
g.line((CX_, py[1], CX_, py[1] + 22), fill=INK, width=3)
g.arc((CX_ - 18, py[1] + 22, CX_ + 18, py[1] + 42), 200, 340, fill=INK, width=4)
g.line((CX_ - 18, py[1] + 38, CX_ + 18, py[1] + 38), fill=INK, width=4)
g.line((CX_, py[1] + 38, CX_, py[2]), fill=RED, width=3)
g.text((CX_ + 12, py[1] + 46), "+", font=F(16, True), fill=RED, anchor="lm")
g.text((CX_ + 10, py[1] - 22), "커패시터 470~1000µF, 6.3 V 이상", font=F(15, True), fill=INK, anchor="rm")

# 범례 / 주의
g.rounded_rectangle((60, 1040, 1740, 1175), 12, fill=(255, 245, 245), outline=RED, width=2)
notes = [
    "• 같은 이름표(색)끼리 연결합니다.  예) SuperMini GPIO6 [EPD_DIN] ↔ HAT DIN",
    "• 배터리는 3V3 핀에 직결 (5V 핀 아님). 역류 방지 회로가 없으므로 USB는 배터리를 뺀 뒤에만 꽂음 (평소엔 USB 마개). 전원 스위치 없음.",
    "• 버튼은 GPIO5 (deep sleep 기상은 GPIO0~5만 가능).  짧게 = 시간 동기화+화면 갱신, 3초 = 설정 화면(Wi-Fi·휴대폰 시각).",
    "• RTC: CR2032 필수, ZS-042의 충전 저항(또는 다이오드)과 전원 LED 제거. SuperMini 빨간 전원 LED도 제거.",
]
for i, t in enumerate(notes):
    g.text((84, 1050 + i * 29), t, font=F(17), fill=INK)
im.save(f"{OUT}/wiring.png")
print("ok")

