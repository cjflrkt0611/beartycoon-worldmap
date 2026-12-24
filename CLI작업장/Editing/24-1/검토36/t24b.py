from rvlib import *
s=S2('rv_24',26101,[24]); Z=time.time()
try:
    a=s.join('pA'); pr('입장',s.enter(24,a)); time.sleep(1.2); g=Grid(s,24); a.grid=g; a.solid=1; m=s.rooms[24]
    for lv in(1,2,3):
        A,e=m.st[lv-1]; n=m.D[lv-1]['n']; h=n//2
        for tr in range(7):
            if time.time()-Z>85: break
            a.phys=False; a.wish=(0,0); s.wait(lambda:not s.tag(a,'bt_sl'),6); s.put(a,24,0,A+.6); s.lvl(24,lv); s.put(a,24,3.0,A+1.0,1.6); a.phys=True; time.sleep(.35); a.sprint=True; T=time.time(); a.wish=(-1,1.)
            while time.time()-T<2 and not (rl(a,24)[2]>A+2.2 and rl(a,24)[1]>.9): time.sleep(.005)
            if rl(a,24)[1]<.9: a.phys=False; pr(lv,tr,'못 오름'); continue
            walk(a,24,[(1.69-tr*.05,A+2.5)],t=1,tol=.03); 
            L=-h-.55; r=walk(a,24,[(L,A+2.5)],sprint=True,t=2.0,tol=.3,keep=True); y=rl(a,24)
            if y[1]<.9: pr(lv,tr,'들머리 틈에서 떨어짐',y); a.phys=False; continue
            r=walk(a,24,[(L,A+3.6+n),(m.D[lv-1]['날']-h+.5,A+3.6+n),(m.D[lv-1]['날']-h+.5,e-.4)],sprint=True,t=7,tol=.3); time.sleep(.6); pr(lv,tr,'난간 위로 건너감',r,'단계',s.st(24),'서버 자리',s.rel(a,24),f'{time.time()-T:.1f}초'); break
finally: s.stop()
