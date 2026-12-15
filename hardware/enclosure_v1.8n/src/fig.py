import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt, numpy as np, math
from matplotlib import font_manager as fm
for f in fm.findSystemFonts():
    if 'NotoSansCJK' in f or 'NotoSansKR' in f: fm.fontManager.addfont(f)
plt.rcParams['font.family']=['Noto Sans CJK JP','DejaVu Sans']
def hexpts(af,rot=0):
    r=af/math.sqrt(3); a=np.radians(np.arange(0,361,60)+rot); return r*np.cos(a), r*np.sin(a)
fig,axs=plt.subplots(1,2,figsize=(11,5.4))
for ax,(t,U,AF,BW) in zip(axs,[('v1.7a (지금)',11.4,9.3,15),('v1.8 (수정)',14.0,10.4,17)]):
    Z0=10.3
    # front shell U slot
    th=np.linspace(np.pi,2*np.pi,60); ax.fill(np.r_[U/2*np.cos(th),U/2,-U/2],np.r_[U/2*np.sin(th),16-Z0,16-Z0],color='#e8d9b5',ec='#a08850',lw=1.5,label=f'앞판 윗벽 U홈 폭 {U}')
    fu=U-0.3
    ax.fill(np.r_[fu/2*np.cos(th),fu/2,-fu/2],np.r_[fu/2*np.sin(th),16-Z0,16-Z0],color='#c9d6e8',ec='#4a6a9a',lw=1.2,label=f'뒤판 버튼 블록 (폭 {fu:.1f})')
    x,y=hexpts(AF); ax.fill(x,y,color='white',ec='k',lw=1.6,label=f'육각 홈 맞변 {AF} / 대각 {AF/math.cos(math.pi/6):.1f}')
    x,y=hexpts(10.0); ax.plot(x,y,'r--',lw=1.6,label='실제 너트 추정 맞변 10.0 / 대각 11.5')
    th2=np.linspace(0,2*np.pi,80); ax.plot(3.6*np.cos(th2),3.6*np.sin(th2),color='gray',lw=1)
    ax.set_title(t,fontsize=14); ax.set_aspect('equal'); ax.set_xlim(-9,9); ax.set_ylim(-8,7)
    ax.set_xlabel('x (mm)'); ax.legend(loc='lower center',fontsize=8.5,bbox_to_anchor=(0.5,-0.42)); ax.grid(alpha=.3)
fig.suptitle('윗벽 버튼 너트 홈 — 케이스 윗면에서 본 모습',fontsize=14)
plt.tight_layout(); plt.savefig('/mnt/project-files/v1.8/enclosure_v1.8/images/button_nut_pocket_v17a_v18.png',dpi=130,bbox_inches='tight')
