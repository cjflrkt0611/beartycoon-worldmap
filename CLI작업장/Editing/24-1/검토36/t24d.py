from rvlib import *
import an24d
s=S2('rv_24d',26115,[24]); Z=time.time()
try:
    a=s.join('pA'); pr('입장',s.enter(24,a)); time.sleep(1.2); g=Grid(s,24); a.grid=g; a.solid=1; m=s.rooms[24]
    for lv in(1,2,3):
        A,e=m.st[lv-1]; d=m.D[lv-1]; n=d['n']; h=n//2; s.lvl(24,lv); W=an24d.go(d,1); s.put(a,24,d['들']-h+.5,A+3.5); T=time.time(); hist=[]
        i=0; tries=0
        while i<len(W) and time.time()-Z<100:
            c,v=W[i]; s.wait(lambda:not s.tag(a,'bt_sl'),9); time.sleep(.1); p=s.rel(a,24); q=(math.floor(p[0])+h,math.floor(p[2])-A-3)
            if q!=tuple(c):
                hist.append((i,'어긋남',q,'바람',c)); break
            f=.47 if v[0] and v[1] else 0
            s.put(a,24,c[0]-h+.5+f*v[0],A+3.5+c[1]+f*v[1]); a.gr=True; a.sprint=True; a.phys=True; a.wish=v; ok_=s.wait(lambda:s.tag(a,'bt_sl'),1.2); a.wish=(0,0); a.phys=False
            if ok_: i+=1
            else:
                tries+=1
                if tries>12: hist.append((i,'안 됨')); break
        s.wait(lambda:not s.tag(a,'bt_sl'),9); time.sleep(.15); p=s.rel(a,24); pr(lv,f'모서리 넘기 {len(W)}번(원래 {len(d["답"])}번)','닿은 칸',(math.floor(p[0])+h,math.floor(p[2])-A-3),'출구',d['날'],'다시 함',tries,hist)
finally: s.stop()
