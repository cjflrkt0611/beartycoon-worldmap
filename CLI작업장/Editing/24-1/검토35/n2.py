from sn import *
s=S2('n2',25812,[24],2)
try:
    a=s.join('pA'); k=24; s.enter(k,a); time.sleep(1.2); m=s.rooms[k]; d=m.D[0]; A,e=m.st[0]; h=d['n']//2; G=d['판']
    for (i,r),(u,v) in (((1,1),(2,2)),((1,4),(2,5)),((2,5),(1,6))):
        pr((i,r),(u,v),'재질',G[i][r],G[u][v],'옆',G[u][r],G[i][v])
        for j in(0,.02,-.02,.06):
            s.go(a,k,i-h+.5+j,A+3.5+r); a.wish=(u-i,v-r); a.trace=[]; f0=dict(a.flags); q=[]; t=time.time()
            while time.time()-t<1.2: q.append((s.rel(a,k)[::2],int('bt_sl' in s.tags('pA')))); time.sleep(.02)
            a.phys=False; pr('  ',j,'서버',[x for n,x in enumerate(q) if n==0 or x!=q[n-1]][:14]); pr('     손님',[(round(p[0]-256,2),round(p[2]-k*256,2)) for p in a.trace][:16]); s.wait(lambda:'bt_sl' not in s.tags('pA'),4)
finally: s.stop()
