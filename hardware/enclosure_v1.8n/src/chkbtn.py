import sys; sys.path.insert(0,'/tmp/cd/a')
import mantis_case_v4 as m, cadquery as cq, comps, math
C=comps.components(); f=m.front_shell(); pl=m.back_plate(); pod=m.back_pod()
def vol(a):
    try: return round(a.val().Volume(),3)
    except Exception: return 0
b=C['btn']
print('btn∩front',vol(b.intersect(f)),'btn∩plate',vol(b.intersect(pl)),'btn∩pod',vol(pod.intersect(b)))
# 실제 너트 (맞변 10.0, 두께 2) 를 홈 안에서 회전 없이 넣는 경로: y를 YT+3 → YT-5.5
for af in (9.5,10.0,10.2):
    nut=cq.Workplane("XZ").workplane(offset=-(m.YT+3)).center(m.BTN_X,m.BTN_Z).polygon(6,af/math.cos(math.pi/6)).extrude(3+m.BTN_POCKET)
    print('nut AF',af,'sweep ∩ plate',vol(nut.intersect(pl)),'∩ front',vol(nut.intersect(f)))
# 블록 단면 최소 벽
sec=pl.intersect(m.box(m.BTN_X-10,m.BTN_X+10,m.YT-1.2,m.YT-1.0,0,20))
bb=sec.val().BoundingBox(); print('plug section bbox x',round(bb.xmin,2),round(bb.xmax,2),'z',round(bb.zmin,2),round(bb.zmax,2))
print('front valid',f.val().isValid(),'plate valid',pl.val().isValid())
