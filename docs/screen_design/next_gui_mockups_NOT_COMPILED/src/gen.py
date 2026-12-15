# CAL_STYLE 2 (사각 다이얼) 글꼴 생성기 → SquareFonts.h
# 화면 시안(mockups/tank/tank_today.py)과 같은 방식: 4배 크기로 그린 뒤 축소, 128 임계값.
#   python3 gen_square_fonts.py <BigDigits.h> <out.h>
import sys, re
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops
TTF='/usr/share/fonts/truetype/freefont/FreeSansBold.ttf'
SS=4

def emit(name, chars, glyphs, yadv, note):
    """glyphs: list of (img_1bit 'L' (255=ink), x0_rel_to_origin, y0_rel_to_baseline, xAdvance)"""
    bits=[]; recs=[]
    for im,ox,oy,adv in glyphs:
        bb=im.getbbox()
        while len(bits)%8: bits.append(0)
        off=len(bits)//8
        if not bb: recs.append((off,0,0,adv,0,0)); continue
        x0,y0,x1,y1=bb; px=im.load()
        for yy in range(y0,y1):
            for xx in range(x0,x1): bits.append(1 if px[xx,yy] else 0)
        recs.append((off,x1-x0,y1-y0,adv,ox+x0,oy+y0))
    while len(bits)%8: bits.append(0)
    by=[sum(bits[i+j]<<(7-j) for j in range(8)) for i in range(0,len(bits),8)]
    o=[f'// {note}', f'const uint8_t {name}Bitmaps[] PROGMEM = {{']
    for i in range(0,len(by),16): o.append('  '+', '.join(f'0x{b:02X}' for b in by[i:i+16])+',')
    o.append('};'); o.append(f'const GFXglyph {name}Glyphs[] PROGMEM = {{')
    for ch,r in zip(chars,recs): o.append('  {%d, %d, %d, %d, %d, %d},  // %s'%(*r,ch))
    o.append('};')
    o.append(f'const GFXfont {name} PROGMEM = {{(uint8_t*){name}Bitmaps, (GFXglyph*){name}Glyphs, 0x{ord(chars[0]):02X}, 0x{ord(chars[-1]):02X}, {yadv}}};')
    return '\n'.join(o)+'\n\n'

def ttf_font(name, px, stroke_ss, chars, ring_ss=0):
    f=ImageFont.truetype(TTF,px*SS); asc,desc=f.getmetrics()
    pad=12*SS; gl=[]
    for ch in chars:
        W=f.getlength(ch)
        im=Image.new('L',(int(W)+2*pad+SS, asc+desc+2*pad),0)
        ImageDraw.Draw(im).text((pad,pad+asc),ch,font=f,fill=255,anchor='ls',stroke_width=stroke_ss,stroke_fill=255)
        if ring_ss:
            dil=im.filter(ImageFilter.MaxFilter(2*ring_ss+1)); im=ImageChops.subtract(dil,im)
        sm=im.resize((im.width//SS,im.height//SS),Image.BOX).point(lambda v:255 if v>=128 else 0)
        gl.append((sm,-pad//SS,-(pad+asc)//SS,round(W/SS)))
    note=f'FreeSansBold {px}px, stroke +{stroke_ss/SS:.2f}px' + (f', outline ring {ring_ss/SS:.2f}px (inside empty)' if ring_ss else '')
    return emit(name,chars,gl,round((asc+desc)/SS),note)

def parse_gfx(path):
    s=open(path,encoding='utf-8',errors='replace').read()
    bm=re.search(r'Bitmaps\[\]\s*PROGMEM\s*=\s*\{(.*?)\};',s,re.S).group(1)
    bits=[int(x,16) for x in re.findall(r'0x([0-9A-Fa-f]{2})',bm)]
    gl=re.search(r'Glyphs\[\]\s*PROGMEM\s*=\s*\{(.*?)\};',s,re.S).group(1)
    glyphs=[tuple(int(v) for v in g) for g in re.findall(r'\{\s*(-?\d+),\s*(-?\d+),\s*(-?\d+),\s*(-?\d+),\s*(-?\d+),\s*(-?\d+)\s*\}',gl)]
    yadv=int(re.search(r'GFXfont\s+\w+\s*PROGMEM\s*=\s*\{.*?,\s*(\d+)\s*\}',s,re.S).group(1))
    return bits,glyphs,yadv

def outline_of_gfx(path,name,T):
    bits,glyphs,yadv=parse_gfx(path); gl=[]
    disk=[(dx,dy) for dx in range(-T,T+1) for dy in range(-T,T+1) if dx*dx+dy*dy<=T*T+T*0.5]
    for off,w,h,adv,xo,yo in glyphs:
        m=set(); bi=off*8
        for yy in range(h):
            for xx in range(w):
                if bits[bi//8]>>(7-bi%8)&1: m.add((xx,yy))
                bi+=1
        im=Image.new('L',(w+2*T+2,h+2*T+2),0); px=im.load()
        for (x,y) in m:
            for dx,dy in disk:
                q=(x+dx,y+dy)
                if q not in m: px[q[0]+T+1,q[1]+T+1]=255
        gl.append((im,xo-T-1,yo-T-1,adv))
    return emit(name,'0123456789',gl,yadv,f'BigDigits outline ring {T}px (inside empty), generated from BigDigits.h')

if __name__=='__main__':
    h='// SPDX-License-Identifier: GPL-3.0-or-later\n// 자동 생성: tools/gen_square_fonts.py  (CAL_STYLE 2 사각 다이얼용). 직접 고치지 마세요.\n'
    h+='// 글꼴 원본: GNU FreeFont FreeSansBold (GPL + font exception)\n#pragma once\n\n'
    D='0123456789'
    import os
    DP=int(os.environ.get('DAYPX','27')); DS=int(os.environ.get('DAYSS','2')); DR=int(os.environ.get('DAYRING','7'))
    h+=ttf_font('SqDayDigits',DP,DS,D)
    h+=ttf_font('SqDaySatDigits',DP,DS,D,ring_ss=DR)
    h+=ttf_font('SqMonthDigits',52,4,D)
    h+=ttf_font('SqMonthRing',52,4,D,ring_ss=6)   # v1.4: 이번 달이 아닌 월 숫자 외곽선 (약 1.5px, 시안 M1)
    h+=ttf_font('SqWeekday',31,0,'ABCDEFGHIJKLMNOPQRSTUVWXYZ')
    h+=outline_of_gfx(sys.argv[1],'BigDigitsOutline',4)
    h+=ttf_font('SqMonthSmall',47,4,D)   # v1.5: 이번 달이 아닌 월 숫자 (10% 작게, 옅은 회색 점, 시안 L2)
    TP=int(os.environ.get('TODAYPX','27')); TS=int(os.environ.get('TODAYSS','2'))
    h+=ttf_font('SqTodayDigits',TP,TS,D)
    open(sys.argv[2],'w',encoding='utf-8').write(h)
