import sys; sys.path.insert(0,'/tmp/cd/a')
import mantis_case_v4 as m, cadquery as cq
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
from matplotlib import font_manager as fm
for f_ in fm.findSystemFonts():
    if 'NotoSansCJK' in f_: fm.fontManager.addfont(f_)
plt.rcParams['font.family']=['Noto Sans CJK JP','DejaVu Sans']
def sec(shape,axis,v,a,b):
    lo=[-300,-300,-300]; hi=[300,300,300]; i='xyz'.index(axis); lo[i]=v-0.005; hi[i]=v+0.005
    sl=shape.intersect(m.box(lo[0],hi[0],lo[1],hi[1],lo[2],hi[2])); out=[]
    for fc in sl.faces().vals():
        n=fc.normalAt(); nn=[n.x,n.y,n.z][i]; c=[fc.Center().x,fc.Center().y,fc.Center().z][i]
        if abs(nn)>0.99 and c<v:
            vs,tr=fc.tessellate(0.01,0.1)
            for t in tr: out.append(([getattr(vs[k],a) for k in t],[getattr(vs[k],b) for k in t]))
    return out
pod=m.back_pod(); pl=m.back_plate()
D='/mnt/project-files/v1.8/enclosure_v1.8/images/'
fig,axs=plt.subplots(1,2,figsize=(15,7.5))
for ax,(zz,tt) in zip(axs,[(m.ZF-1.0,'천장에서 1 mm (원뿔·리브 높이)'),(m.ZF-5.0,'천장에서 5 mm (리브·RTC 받침)')]):
    for (ys,zs) in sec(pod,'z',zz,'x','y'): ax.fill(ys,zs,color='#cfc6b0',ec='#cfc6b0',lw=0.3)
    ax.add_patch(Rectangle((m.HAT_X-m.HAT_W/2,m.HAT_Y-m.HAT_H/2),m.HAT_W,m.HAT_H,fill=False,ec='green',lw=2,ls='--',label='Driver HAT PCB 65 × 30.2'))
    r=m.RTC; ax.add_patch(Rectangle((r['x']-11,r['y']-19),22,38,fill=False,ec='blue',lw=2,ls='--',label='RTC 보드 22 × 38'))
    ax.set_aspect('equal'); ax.set_xlim(-55,55); ax.set_ylim(-48,8); ax.invert_xaxis(); ax.grid(alpha=.3)
    ax.set_title(f'수납함 단면 — {tt}',fontsize=12); ax.set_xlabel('x (뒤에서 본 방향)'); ax.legend(loc='upper left',fontsize=9)
plt.tight_layout(); plt.savefig(D+'v18_pod_hat_rtc_map.png',dpi=110); plt.close()
# SuperMini 받침 단면 (x = 받침 걸림 위치)
xe=m.XW-0.3; x=xe-11
fig,ax=plt.subplots(figsize=(8,4.5))
for (ys,zs) in sec(pl,'x',x,'y','z'): ax.fill(ys,zs,color='#9fb6d6',ec='#9fb6d6',lw=0.3)
cy=m.MINI['y']; ax.add_patch(Rectangle((cy-9,m.SHELL_D-m.STANDOFF-m.MINI['pcb']),18,m.MINI['pcb'],color='#333',label='SuperMini PCB 18 × 1.0'))
ax.set_xlim(cy-13,cy+13); ax.set_ylim(10.5,18.5); ax.set_aspect('equal'); ax.grid(alpha=.3); ax.legend(loc='lower center',fontsize=9)
ax.set_title('뒤판 SuperMini 슬라이드 받침 단면 (옆 0.3, 위아래 0.35 여유, 걸림 0.8 × 1.0)',fontsize=11); ax.set_xlabel('y'); ax.set_ylabel('z')
plt.tight_layout(); plt.savefig(D+'v18_mini_cradle_section.png',dpi=120)
