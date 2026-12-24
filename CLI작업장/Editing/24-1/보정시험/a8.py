from 손님 import *
s=Srv('a8n',25755,[8])
try:
    a=s.join('pA'); k=8; s.enter(k,a); time.sleep(1.2); m=s.rooms[k]; a.solid=s.solidfn(k)
    for lv in(1,2):
      for sp in(True,False):
        if s.st(k)!=lv: s.ask(f'execute in bt_shrine:room run scoreboard players set {s.core(k)} bt_st {lv}')
        for x in range(-2,2):
            for y in range(5): pass
        aa,e_=m.st[lv-1]; g=Q.J(8)[lv-1]['길']; a.phys=False; s.to(a,k,Q.WX[g[0]],0,aa+1.2); a.v=[0,0,0]; a.sprint=sp; a.phys=True; time.sleep(.4); tg=[(Q.WX[i],aa+6+5*r) for r,i in enumerate(g)]+[(0,e_)]; t0=time.time(); hi=[]; lo=[]
        def steer(x,z,r=.3):
            dx,dz=256+x-a.pos[0]-a.v[0]*5,k*256+z-a.pos[2]-a.v[2]*5; a.wish=(dx if abs(dx)>r else 0,dz if abs(dz)>r else 0); return math.hypot(256+x-a.pos[0],k*256+z-a.pos[2])
        for q,(x,z) in enumerate(tg):
            e=time.time()
            while time.time()-e<8 and steer(x,z)>1.5: time.sleep(.02)
            lo.append(round(a.pos[1]-64,1))
            if q<4:
                while time.time()-e<12 and a.pos[1]-64<7: steer(x,z); time.sleep(.02)
                hi.append(round(a.pos[1]-64,1))
        a.wish=(0,0); time.sleep(.6); pr('8호',lv,'달리기' if sp else '걷기','건넘',s.st(k)==lv+1,'닿을 때 높이',lo,'떠오른 높이',hi,round(time.time()-t0,1),'초',s.rel(a,k),'부양 남음',a.lev)
finally: s.stop()
