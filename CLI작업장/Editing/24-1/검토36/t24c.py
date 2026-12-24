from rvlib import *
import random
lv=int(sys.argv[1]); s=S2(f'rv_24c{lv}',26110+lv,[24]); random.seed(5); Z=time.time()
try:
    a=s.join('pA'); pr('입장',s.enter(24,a)); time.sleep(1.2); g=Grid(s,24); a.grid=g; a.solid=1; m=s.rooms[24]; A,e=m.st[lv-1]; d=m.D[lv-1]; n=d['n']; h=n//2; G=d['판']; s.lvl(24,lv)
    sp=[(i,r) for i in range(n) for r in range(n) if G[i][r] in(2,3)]
    def dest(c,k):
        x=(c[0]+Q.D4[k][0],c[1]+Q.D4[k][1])
        if not(0<=x[0]<n and 0<=x[1]<n) or G[x[0]][x[1]]==1: return c
        while G[x[0]][x[1]]>=4: q=G[x[0]][x[1]]-4; x=(x[0]+Q.D4[q][0],x[1]+Q.D4[q][1])
        return x
    bad=[]; N=0; cell=lambda p:(math.floor(p[0])+h,math.floor(p[2])-A-3)
    T=[(c,x,z,sp_) for c in sp for x in(1,-1) for z in(1,-1) for sp_ in(1,0)]; random.shuffle(T)
    for c,x,z,sp_ in T:
        if time.time()-Z>float(sys.argv[2]): break
        ok_={dest(c,k) for k in range(4)}|{c}; s.wait(lambda:not s.tag(a,'bt_sl'),8); s.put(a,24,c[0]-h+.5-.18*x,A+3.5+c[1]-.18*z*random.random()); time.sleep(.1); a.gr=True; a.sprint=bool(sp_); a.phys=True; u=random.uniform(.8,1.25); a.wish=(x,z*u); t=time.time(); rid=False
        while time.time()-t<1.6:
            if s.tag(a,'bt_sl'): rid=True; break
        a.wish=(0,0); a.phys=False
        s.wait(lambda:not s.tag(a,'bt_sl'),9); time.sleep(.12); p=s.rel(a,24); N+=1; q=cell(p)
        if q not in ok_: bad.append((c,(x,z),'달림' if sp_ else '걸음',q,p,rid,G[q[0]][q[1]] if 0<=q[0]<n and 0<=q[1]<n else None))
    pr(lv,'모서리로 비스듬히 나가기',N,'번, 어긋남',len(bad)); [pr('  ',b) for b in bad[:12]]
finally: s.stop()
