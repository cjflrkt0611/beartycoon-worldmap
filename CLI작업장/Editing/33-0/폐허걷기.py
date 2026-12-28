from 도구 import *
S=dict(가=(2280,2180,30),나=(3700,1549,24),다=(1240,4280,22),라=(2210,2600,24),마=(3232,3730,20),바=(4180,2733,22))
for k,(cx,cz,r) in S.items():
    b=(cx-34,cx+35,cz-34,cz+35,-40,60); V=rdw(*b); O=(b[0],b[4],b[2]); d=np.load(f'합_폐허_{k}.npz',allow_pickle=True); K=ids(d['keys']); c=d['c']; q=(c[:,0]>=b[0])&(c[:,0]<b[1])&(c[:,2]>=b[2])&(c[:,2]<b[3]); V[c[q,1]-O[1],c[q,2]-O[2],c[q,0]-O[0]]=np.asarray(K)[d['a'][q]]
    g=hmap(V,O); air=(TT['air']|TT['plant'])[V]; best=None
    for a in range(0,360,30):
        x,z=int(cx+r*np.cos(np.radians(a))),int(cz+r*np.sin(np.radians(a))); y=int(g[z-O[2],x-O[0]])+1
        if air[y-O[1],z-O[2],x-O[0]] and air[y+1-O[1],z-O[2],x-O[0]]: best=(y-O[1],z-O[2],x-O[0]); break
    R=walk(V,best); R=np.asarray(R[0] if isinstance(R,tuple) else R); m=(R>=0).any(0) if R.dtype!=bool else R.any(0)
    zz,xx=np.mgrid[b[2]:b[3],b[0]:b[1]]; ins=np.hypot(xx-cx,zz-cz)<(4 if k in '나' else 9); print(k,'시작',best,'가운데 둘레 걷는 칸',int((m&ins).sum()),'/',int(ins.sum()))
