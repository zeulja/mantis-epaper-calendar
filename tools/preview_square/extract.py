# .ino 에서 미리보기에 필요한 함수만 잘라 낸다
import sys
L=open(sys.argv[1],encoding='utf-8').read().split('\n')
def block(p):
    i=next(k for k,l in enumerate(L) if l.startswith(p)); d=0; s=False; o=[]
    for l in L[i:]:
        o.append(l); d+=l.count('{')-l.count('}'); s=s or '{' in l
        if s and d==0: break
    return '\n'.join(o)
print('\n\n'.join([block('static const char* MONTH_NAMES'),block('static const char* WEEKDAY_NAMES'),block('static int daysInMonth'),
 block('static int holidayIndexBuiltin'),block('static int holidayIndex('),block('static const char* holidayName'),block('static bool isRedDay'),
 'static inline float deg2rad(float d) { return d * (float)M_PI / 180.0f; }',block('static void drawCentered'),block('static void drawSidePanel')]))
