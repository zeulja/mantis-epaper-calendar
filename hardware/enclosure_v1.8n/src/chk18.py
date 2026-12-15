import sys, math; sys.path.insert(0,'/tmp/cd/a')
import mantis_case_v4 as m, cadquery as cq, comps
def vol(a):
    try: return round(a.val().Volume(),2)
    except Exception: return 0
f=m.front_shell(); pl=m.back_plate(); pod=m.back_pod(); box_=m.battery_box(); st=m.stand()
print('valid front/plate/pod/box/stand',f.val().isValid(),pl.val().isValid(),pod.val().isValid(),box_.val().isValid(),st.val().isValid())
print('plate final ∩ front', vol(pl.intersect(f)))
print('rtc arms vs rtc board', vol(m.back_pod().intersect(__import__('comps').components()['rtc'])))
# v1.8d: 뒤판을 위에서 그대로 내려 놓음 (닿는 곳은 스냅 돌기뿐이어야 함)
for dz in (8, 4, 2, 1, 0.5, 0):
    i_ = pl.translate((0, 0, dz)).intersect(f); print('drop dz', dz, vol(i_))
    for sl in i_.solids().vals():
        bb = sl.BoundingBox(); print('   ', round(bb.xmin,1), round(bb.xmax,1), round(bb.ymin,1), round(bb.ymax,1), round(bb.zmin,1), round(bb.zmax,1))
print('stand open ∩ pod', vol(m.stand(True).intersect(m.back_pod())), 'stand ∩ pod', vol(m.stand().intersect(m.back_pod())), 'stand ∩ plate', vol(m.stand().intersect(pl)))
print('box ∩ front', vol(m.battery_box().intersect(f)), 'box ∩ plate', vol(m.battery_box().intersect(pl)), 'box ∩ panel', vol(m.battery_box().intersect(__import__('comps').components()['panel'])))
print('pod ∩ plate', vol(pod.intersect(pl)), 'pod ∩ front', vol(pod.intersect(f)))
C=comps.components()
for k in ('btn','panel','mini','mini_usb','hat','hat_hdr','hat_fpc_conn','rtc','rtc_cr2032','bat_holder','cap','hboard'):
    c=C[k]
    print(k,'∩ front',vol(c.intersect(f)),'∩ plate',vol(c.intersect(pl)),'∩ pod',vol(c.intersect(pod)))
# 나사 받침 ↔ 아랫벽 간격 (잠금 상태)
# 패널 기울여 넣기: 아래-앞 모서리(y=py0+0.3, z=FRONT) 기준으로 θ 기울이고, y로 밀어 넣는 경로
P=m.box(-m.PNL_W/2,m.PNL_W/2,m.PNL_CY-m.PNL_H/2,m.PNL_CY+m.PNL_H/2,m.FRONT,m.PNL_BACK)
yb=m.PNL_CY-m.PNL_H/2
for th in (12,):
    for dy in (2.2,1.5,1.0,0.5,0.0):
        q=P.rotate((0,yb,m.FRONT),(1,yb,m.FRONT),th).translate((0,dy,0))
        print('panel tilt',th,'shift',dy,'∩ front',vol(q.intersect(f)))
for th in (8,4,2,0):
    q=P.rotate((0,yb,m.FRONT),(1,yb,m.FRONT),th)
    print('panel lower to',th,'deg ∩ front',vol(q.intersect(f)))
# 걸림턱 겹침/틈
print('hook top z',m.PNL_BACK+m.LIP_GAP+m.LIP_T,'hook over panel',m.LIP_OVER, 'gap', m.LIP_GAP)
