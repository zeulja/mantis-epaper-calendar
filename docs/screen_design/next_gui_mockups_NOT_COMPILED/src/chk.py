import sys
from PIL import Image
for n in sys.argv[1:]:
    im=Image.open(f'v/{n}/{n}.png').convert('L'); W,H=im.size; px=im.load()
    cols=[x for x in range(0,540) if any(px[x,y]<200 for y in range(H))]
    rows=[y for y in range(H) if any(px[x,y]<200 for x in range(0,540))]
    print(n,'left',cols[0],'right',cols[-1],'top',rows[0],'bottom',H-1-rows[-1])
