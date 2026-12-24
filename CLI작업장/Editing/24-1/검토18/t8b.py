from 손님 import *
s=Srv('t8b',25733,[8,15,4])
try:
    a=s.join('pA'); k=8; s.enter(k,a); time.sleep(1.2); m=s.rooms[k]; a.solid=s.solidfn(k)
    for lv in(1,2):
        aa,e_=m.st[lv-1]; g=Q.J(8)[lv-1]['길']; wr=3 if lv==1 else 0; a.phys=False; s.to(a,k,Q.WX[wr],0,aa+1.2); a.v=[0,0,0]; a.sprint=True; a.phys=True; time.sleep(.3); t0=time.time(); X=Q.WX[wr]+1.5*(1 if wr==0 else -1); 
        def go(x,z,T=4,jump=True):
            e=time.time()
            while time.time()-e<T:
                dx,dz=256+x-a.pos[0],k*256+z-a.pos[2]; a.wish=(dx if abs(dx)>.15 else 0,dz if abs(dz)>.15 else 0)
                fx,fz=a.pos[0]+(.5 if dx>.3 else -.5 if dx<-.3 else 0),a.pos[2]+(.5 if dz>.3 else -.5 if dz<-.3 else 0); a.jump=jump and a.gr and not a.solid(math.floor(fx),math.floor(a.pos[1]-.5),math.floor(fz))
                if math.hypot(dx,dz)<.35: break
                time.sleep(.01)
            a.jump=False; a.wish=(0,0)
        go(X,aa+3.6); tr=[]
        for r in range(4): go(X,aa+6+5*r); time.sleep(.25); tr.append((s.rel(a,k),s.blk(k,X-.5,-4,aa+6+5*r,'white_wool')))
        pr('8호',lv,'틀린 고리 줄(',wr,')만 밟고 끝 줄까지:',[t[0] for t in tr]); 
        # 끝 줄에서 맞는 고리로 옆걸음
        t=Q.WX[g[3]]; st=1 if t>X else -1
        for q in np.arange(X,t,st*1.0): go(q,aa+21+1.5,1.5)
        e=time.time()
        while time.time()-e<5 and a.pos[1]-64<6: go(t,aa+21,.1,False)
        go(0,e_,4,False); time.sleep(.5); pr('   끝 고리 바람만 타고 건넘',s.st(k)==lv+1,round(time.time()-t0,1),'초',s.rel(a,k))
        if s.st(k)==lv: s.ask(f'execute in bt_shrine:room run scoreboard players set {s.core(k)} bt_st {lv+1}')
finally: s.stop()
