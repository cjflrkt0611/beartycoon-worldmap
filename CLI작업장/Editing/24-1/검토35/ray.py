import sys; sys.dont_write_bytecode=True; sys.path.insert(0,'C:/Users/처리/Desktop/베어타이쿤 월드맵/CLI작업장/Editing/24-1')
import 사당팩 as K, 사당퍼즐 as Q, 사당퍼즐2 as Q2, numpy as np, math
def see(m,p,q):
    n=int(math.dist(p,q)/.03)
    for t in range(1,n):
        x,y,z=[p[k]+(q[k]-p[k])*t/n for k in range(3)]; a=m.V[math.floor(y)+m.Y0,math.floor(z)+12,math.floor(x)+15]
        if not tr[a]: return False
    return True
M26,M24=Q2.room26(),Q2.room24(); tr=np.array([n.split("[")[0].split(":")[-1] in("air","light","barrier","water","lava") or n.split("[")[0].endswith("glass") for n in K.B.io.REG.keys]); m=M26
for lv,(d,(a,e)) in enumerate(zip(m.D,m.st),1):
    n=d['n']; tot=ok=0
    for i in range(n):
        for r in range(n):
            if [i,r] in d['벽']: continue
            for u in range(n):
                for v in range(n):
                    if [u,v] in d['인형벽']: continue
                    tot+=1; ok+=any(see(m,(Q2.FX(n,i)+.5,1.62,a+4.5+r),(Q2.GX(n,u)+.5,h,a+4.5+v)) for h in(1.9,1.2))
    print(26,lv,f'내 칸 안에서 인형이 보이는 짝 {ok}/{tot}'); 
    ok=sum(any(see(m,(x,1.62,a+1.5),(Q2.GX(n,u)+.5,h,a+4.5+v)) for h in(1.9,1.2) for x in(0,-4)) for u in range(n) for v in range(n)); print('   칸 밖 방 앞에서',ok,'/',n*n)
m=M24
for lv,(d,(a,e)) in enumerate(zip(m.D,m.st),1):
    n=d['n']; h=n//2; v=sum(any(see(m,(x,1.62,a+z),(i-h+.5,.02,a+3.5+r)) for x in np.arange(-8,8,1.) for z in(.5,1.4)) for i in range(n) for r in range(n) if d['판'][i][r]!=1); t=sum(q!=1 for w in d['판'] for q in w); print(24,lv,f'방 앞에서 보이는 바닥칸 {v}/{t}')
