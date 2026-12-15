import sys, math; sys.path.insert(0,'/tmp/cd/a')
import mantis_case_v4 as m, cadquery as cq, comps
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
for f_ in fm.findSystemFonts():
    if 'NotoSansCJK' in f_: fm.fontManager.addfont(f_)
plt.rcParams['font.family']=['Noto Sans CJK JP','DejaVu Sans']
f=m.front_shell(); pl=m.back_plate(); C=comps.components()
def secpolys(shape,x):
    sl=shape.intersect(m.box(x-0.005,x+0.005,-200,200,-50,80))
    out=[]
    for fc in sl.faces().vals():
        if abs(fc.normalAt().x)>0.99 and fc.Center().x<x:
            vs,tr=fc.tessellate(0.005,0.1)
            for t in tr:
                out.append(([vs[i].y for i in t],[vs[i].z for i in t]))
    return out
def draw(ax,x,yl,zl,title,offs=(0,0)):
    for shp,col,lab in ((f,'#d9c39a','앞판'),(pl.translate((0,offs[0],offs[1])),'#9fb6d6','뒤판 평판'),(C['panel'],'#555','패널')):
        for i,(ys,zs) in enumerate(secpolys(shp,x)):
            ax.fill(ys,zs,color=col,ec=col,lw=0.3,label=lab if i==0 else None)
    ax.set_xlim(*yl); ax.set_ylim(*zl); ax.set_aspect('equal'); ax.set_title(title,fontsize=11)
    ax.set_xlabel('y (mm, 위쪽 +)'); ax.set_ylabel('z (mm, 정면 0 → 벽 쪽 +)'); ax.grid(alpha=.3)
fig,axs=plt.subplots(1,3,figsize=(16,6))
draw(axs[0],40,(m.YB-1,m.YB+9),(-0.5,19),'① 아래 걸림턱 (x=40) — 패널 아래 끝이 턱 밑으로')
draw(axs[1],80,(m.YB-1,m.YB+9),(-0.5,19),'② 아래 혀 (x=80) — 잠근 상태, 혀가 아랫벽 홈에')
draw(axs[2],60,(m.YB-1,m.YB+9),(-0.5,19),'③ 아래 나사 받침 (x=60) — 잠근 상태 아랫벽에 닿음')
h,l=axs[0].get_legend_handles_labels(); fig.legend(h,l,loc='lower center',ncol=3)
fig.suptitle('v1.8 아래쪽 단면 (왼쪽이 케이스 아랫면)',fontsize=13)
plt.tight_layout(rect=(0,0.06,1,1)); plt.savefig('/mnt/project-files/v1.8/enclosure_v1.8/images/v18_bottom_sections.png',dpi=120)
