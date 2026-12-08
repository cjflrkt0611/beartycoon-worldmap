import sys; sys.path.insert(0,'Source')
import numpy as np, b94_lib as L, b31_io as io, collections
V,(X0,Z0)=L.read_box(3180,2274,3280,2374); nm=io.REG.names
air=np.array([n in('air','cave_air') for n in nm]); wat=np.array([n=='water' for n in nm])
cx,cz=3230,2324
# 구멍 안 각 열: Y26-82 사이 막힌 칸 수, 바닥 물 여부
print('반지름별(서쪽 각도 150~210) 막힌칸/물바닥')
for ang in (150,165,180,195,210):
    t=np.radians(ang); row=[]
    for r in range(4,24):
        x=int(round(cx+r*np.cos(t))); z=int(round(cz+r*np.sin(t)))
        col=V[26+64:83+64, z-Z0, x-X0]
        solid=int((~air[col]&~wat[col]).sum()); w=int(wat[V[20+64:30+64,z-Z0,x-X0]].sum())
        row.append(f'{r}:{solid}/{w}')
    print(ang,' '.join(row))
# 계단 블록 이름·반지름
c=collections.Counter(); rs=collections.defaultdict(list)
for y in range(26,84):
    sl=V[y+64]
    for i in np.unique(sl):
        n=nm[i]
        if 'stair' in n or 'slab' in n:
            zz,xx=np.nonzero(sl==i); r=np.hypot(xx+X0-cx,zz+Z0-cz); c[n]+=len(r); rs[n]+=r.tolist()
for n in c: print(n,c[n],np.percentile(rs[n],[0,50,100]).round(1))
# 바닥 물 범위
wz,wx=np.nonzero(wat[V[24+64:28+64]].any(0)); r=np.hypot(wx+X0-cx,wz+Z0-cz); print('바닥물 칸',len(r),'반지름 최대',r.max().round(1) if len(r) else None)
for y in range(22,30): print(y, int(wat[V[y+64]].sum()))
