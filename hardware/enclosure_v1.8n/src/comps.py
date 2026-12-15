import mantis_case_v4 as m, cadquery as cq
def components():
    C={}
    zf=m.ZF
    hw,hh,ht=m.BAT_HOLDER
    C['bat_holder']=m.box(-hw/2,hw/2,m.BAY_Y-hh/2,m.BAY_Y+hh/2,m.BAY_FLOOR[1],m.BAY_FLOOR[1]+ht)
    C['hat']=m.box(m.HAT_X-32.5,m.HAT_X+32.5,m.HAT_Y-15.1,m.HAT_Y+15.1,zf-m.HAT_POST-1.6,zf-m.HAT_POST)
    hat=C['hat']
    for (x,y) in m.HAT_HOLES: hat=hat.cut(m.cyl_z(x,y,2.7,0,40))
    C['hat']=hat
    hs=m.HAT_HDR_SIDE; a,b=sorted((m.HAT_Y+hs*8,m.HAT_Y+hs*13))
    C['hat_hdr']=m.box(m.HAT_X-25.5,m.HAT_X+25.5,a,b,zf-m.HAT_POST,zf-0.3)
    a,b=sorted((m.HAT_Y-hs*15.1,m.HAT_Y-hs*10))
    C['hat_fpc_conn']=m.box(m.HAT_X-9,m.HAT_X+9,a,b,zf-m.HAT_POST-1.6-2.2,zf-m.HAT_POST-1.6)
    C['fpc_path']=m.box(m.HAT_X-12,m.HAT_X+12,m.HAT_Y-20.3,m.HAT_Y-15.2,m.PNL_BACK+0.2,zf-m.HAT_POST-0.5)
    C['m25_screws']=None
    for (x,y) in m.HAT_HOLES:
        k=m.cyl_z(x,y,5.6,zf-m.HAT_POST-1.6-2.0,zf-m.HAT_POST-1.6)
        C['m25_screws']=k if C['m25_screws'] is None else C['m25_screws'].union(k)
    r=m.RTC
    C['rtc']=m.box(r['x']-11,r['x']+11,r['y']-19,r['y']+19,zf-r['post']-1.6,zf-r['post'])
    C['rtc_cr2032']=m.cyl_z(r['x'],r['y']+5,20,zf-r['post']+0.01,zf-r['post']+5.5)
    hb=m.HB
    C['hboard']=m.box(hb['x']-12,hb['x']+12,hb['y']-8,hb['y']+8,zf-1.6-8,zf-0.01)
    c=m.CAP
    C['cap']=cq.Workplane("YZ").workplane(offset=c['x']-c['l']/2).center(c['y'],zf-c['d']/2-0.2).circle(c['d']/2-0.3).extrude(c['l'])
    yb=m.MINI['y']; xe=m.XW-0.3; z1=m.SHELL_D-m.STANDOFF
    C['mini']=m.box(xe-22.5,xe,yb-9,yb+9,z1-1,z1)
    C['mini_usb']=m.box(xe-7.3,xe+0.5,yb-4.5,yb+4.5,z1-1-3.2,z1-1)
    C['panel']=m.box(-m.PNL_W/2,m.PNL_W/2,m.PNL_CY-m.PNL_H/2,m.PNL_CY+m.PNL_H/2,m.FRONT,m.PNL_BACK)
    heads=None
    for (x,y,a) in m.CLIPS:
        h=m.cyl_z(x,y,5.6,m.CLIP_POST_TOP+m.CLIP_T,m.CLIP_POST_TOP+m.CLIP_T+1.8); heads=h if heads is None else heads.union(h)
    C['clip_heads']=heads
    yo=m.YT-m.BTN_POCKET   # 바깥 너트(홈 바닥)
    yi=m.YT-m.BTN_POCKET-m.BTN_FLOOR   # 받침 안쪽면
    nut=cq.Workplane("XZ").workplane(offset=-(yo+2.0)).center(m.BTN_X,m.BTN_Z).polygon(6,10.0/0.8660254).extrude(2.0)
    nut=nut.union(cq.Workplane("XZ").workplane(offset=-yi).center(m.BTN_X,m.BTN_Z).polygon(6,10.0/0.8660254).extrude(2.0))
    thr=cq.Workplane("XZ").workplane(offset=-(yo+4.5)).center(m.BTN_X,m.BTN_Z).circle(3.5).extrude(4.5+m.BTN_FLOOR)
    body=cq.Workplane("XZ").workplane(offset=-(yi-2.0)).center(m.BTN_X,m.BTN_Z).circle(3.6).extrude(12.5)
    lugs=m.box(m.BTN_X-3,m.BTN_X+3,yi-20.5,yi-14.5,m.BTN_Z-1.5,m.BTN_Z+1.5)
    C['btn']=nut.union(thr).union(body).union(lugs)
    return C
