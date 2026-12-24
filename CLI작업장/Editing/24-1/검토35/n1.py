from sn import *
s=S2('n1',25811,[24,27],2)
try:
    a=s.join('pA'); k=27; s.enter(k,a); time.sleep(1.2); m=s.rooms[k]
    for lv in(1,2):
        s.lvl(k,lv); A,e=m.st[lv-1]; zc=A+14
        for X,z0,z1 in((-6.,A+.6,zc-7),(-6.5,A+.6,zc-7),(6.,A+.6,zc-7),(-6.,zc+7,e-.6),(6.,zc+7,e-.6)):
            s.go(a,k,X,z0,sprint=True); a.trace=[]; far=[]; t=time.time()
            while time.time()-t<3: dz=k*256+z1-a.pos[2]; a.wish=(0,dz) if dz>.2 else (0,0); far.append((round(a.pos[2]-k*256-zc,2),round(a.pos[1]-64,2))); time.sleep(.02)
            a.phys=False; q=s.rel(a,k); g=[p for p in far if p[1]>-.05]; pr(27,lv,X,'시작',round(z0-zc,1),'→ 바닥 높이에서 가장 멀리',max(g),'끝',(q[0],q[1],round(q[2]-zc,2)),'단계',s.st(k))
    s.ask('scoreboard players set pA bt_quit 1'); time.sleep(1); k=24; s.enter(k,a); time.sleep(1.2); m=s.rooms[k]; d=m.D[0]; A,e=m.st[0]; h=d['n']//2
    for t in range(4):
        s.go(a,k,1-h+.5+(t-2)*.03,A+3.5+1); a.wish=(1,1); L=[]
        for _ in range(12): L.append((s.rel(a,k)[::2],s.score('pA','bt_m0'),s.score('pA','bt_m1'),'bt_sl' in s.tags('pA'))); time.sleep(.03)
        a.phys=False; pr(t,L); time.sleep(1)
finally: s.stop()
