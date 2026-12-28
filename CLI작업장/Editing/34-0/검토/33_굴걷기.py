"""폭포 굴 두 곳: 바깥 들머리에서 걸어 고원 윗면까지. 전/후"""
from 공통검 import *
import glob
FS=[f for f in sorted(glob.glob('합_*.npz')) if '학원' not in f]
T_={'서(굴1)':((4230,4500,1820,2060,-20,150),(4320,1965),(4318,1985)),'남동(굴2)':((5290,5560,2090,2330,-20,170),(5346,2248),(5345,2262))}
for t,(b,ent,out) in T_.items():
    V=rdw(*b); O=(b[0],b[4],b[2]); A=before(V,O,FS)
    for tg,W in(('전',A),('후',V)):
        W=W.copy(); nm=names(W); W[nm=='cave_air']=AIR; g=hmap(W,O); 
        # 들머리 바깥 서는 칸: 가장 낮은 자리
        x,z=out; best=None
        for dz in range(-6,7):
            for dx in range(-6,7):
                c=W[:,z+dz-O[2],x+dx-O[0]]; a=E(c[None])[0]; ys=[y for y in range(1,60) if a[y] and a[y+1] and not a[y-1] and not TT['fluid'][c[y-1]]]
                if ys and (best is None or abs(dx)+abs(dz)<best[0]): best=(abs(dx)+abs(dz),ys[0],z+dz-O[2],x+dx-O[0])
        D,st=walk(W,best[1:]); r=D>=0; ys=np.nonzero(r.any((1,2)))[0]+O[1]; top=r[max(0,125-O[1]):].any(0); skyo=np.cumprod((TT['air']|TT['plant']|TT['tree'])[W][::-1],0)[::-1].astype(bool); tp=(r&skyo)[125-O[1]:].any(0)
        print(t,tg,'시작',(best[3]+O[0],best[1]+O[1],best[2]+O[2]),'닿는 칸',int(r.sum()),'높이',int(ys.min()),int(ys.max()),'y125↑ 하늘 트인 고원 윗면 열',int(tp.sum()),'고원까지 걸음',int(D[125-O[1]:][r[125-O[1]:]&skyo[125-O[1]:]].min()) if tp.any() else None)
