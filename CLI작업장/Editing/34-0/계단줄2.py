"""가운데 고원 윗면에 홀로 남은 옛 길 계단 줄(둘레에 다른 돌벽돌 없음) → 합_고침_계단줄2.npz"""
from 공 import *
b=(4890,5230,1840,1990,145,185); A=rdw(*b); O=(b[0],b[4],b[2]); B=Bd(A,O); V=B.V; n=names(A); T=TT; st=n=='stone_brick_stairs'; br=np.isin(n,['stone_bricks','stone_brick_wall','stone_brick_slab','chiseled_stone_bricks','mossy_stone_bricks','cracked_stone_bricks','polished_andesite','smooth_stone','quartz_block','calcite','polished_diorite'])
lb,k=ND.label(st,np.ones((3,3,3))); s=~(T['air']|T['plant']|T['tree'])[A]; s[-1]=False; g=A.shape[0]-1-s[::-1].argmax(0); m=np.zeros(g.shape,bool)
for i,sl in enumerate(ND.find_objects(lb),1):
    q=np.argwhere(lb==i); lo=np.maximum(q.min(0)-6,0); hi=q.max(0)+7; near=int(br[lo[0]:hi[0],lo[1]:hi[1],lo[2]:hi[2]].sum()); at=[int(q[0][2]+O[0]),int(q[0][0]+O[1]),int(q[0][1]+O[2])]; ok=near==0 and len(q)<=14 and at[0]<=4990; print(at,len(q),'둘레 돌벽돌',near,'걷음' if ok else '둠') if len(q)<=30 or ok else 0
    if not ok: continue
    for y,z,x in q:
        nb=np.median([int(g[min(max(z+dz,0),g.shape[0]-1),min(max(x+dx,0),g.shape[1]-1)]) for dz in(-3,0,3) for dx in(-3,0,3) if dz or dx]); hi_=nb>=y-.25; V[y,z,x]=B.id('grass_block') if hi_ else AIR; m[z,x]=True
        if not hi_: V[y-1,z,x]=B.id('grass_block')
        if hi_ and T['tree'][A[y+1,z,x]]==False and not (T['air']|T['plant'])[A[y+1,z,x]]: V[y,z,x]=B.id('dirt')
print('칸',int((V!=A).sum()),'나무·물',int(((T['tree']|T['fluid'])[A]&(V!=A)).sum())); lst('합_고침_계단줄2',A,V,O)
