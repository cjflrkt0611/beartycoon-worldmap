"""우물 둘과 연못 구멍: 1칸 폭·2칸 높이 사람 이동(헤엄 포함), 동굴 이어짐, 물 넘침"""
from 공 import *
from collections import deque
b=(3180,3575,3040,3300,40,140); V=rdw(*b); O=(b[0],b[4],b[2]); X0,Y0,Z0=O; H,Z,X=V.shape; n=names(V); T=TT
wat=n=='water'; soft=T['air'][V]|T['plant'][V]|wat|np.char.endswith(n,'_carpet')|np.isin(n,['iron_chain','chain','lantern','soul_lantern','rail','torch','wall_torch'])|(np.char.endswith(n,'_sign'))|(n=='light'); chainlike=np.isin(n,['iron_chain','chain','lantern','soul_lantern']); free=soft&~chainlike; body=free.copy(); body[:-1]&=free[1:]; body[-1]=False
def go(s):
    D=np.full(V.shape,-1,np.int32); D[s]=0; q=deque([s])
    while q:
        y,z,x=q.popleft(); d=D[y,z,x]+1; w=wat[y,z,x] or wat[y+1,z,x]; gr=not free[y-1,z,x]
        C=[(y-1,z,x)]                       # 떨어짐·잠수
        if w: C.append((y+1,z,x))           # 헤엄쳐 오름
        for a,c in((1,0),(-1,0),(0,1),(0,-1)):
            C.append((y,z+a,x+c))
            if (gr or w) and y+2<H and free[y+2,z,x]: C.append((y+1,z+a,x+c))
        for t in C:
            if 1<=t[0]<H-2 and 0<=t[1]<Z and 0<=t[2]<X and body[t] and D[t]<0: D[t]=d; q.append(t)
    return D
P=lambda x,y,z:(y-Y0,z-Z0,x-X0); DD={}
for nm_,(x,z,yw) in dict(안뜰=(3228,3231,124),길가=(3533,3086,90)).items():
    for dx,dz in((8,0),(-8,0),(0,8),(0,-8),(6,6),(-6,6)):
        q=[y for y in range(yw+4,yw-4,-1) if body[P(x+dx,y,z+dz)] and not free[P(x+dx,y-1,z+dz)]]
        if q: D=go(P(x+dx,q[0],z+dz)); print(nm_,'땅',(x+dx,q[0],z+dz),'→ 물낯 가운데',int(D[P(x,yw,z)]),'→ 가운데 구멍',int(D[P(x,yw-3,z)]),'→ 동굴 바닥',int(D[P(x,88 if yw==124 else 71,z)])); break
        print(nm_,(x+dx,z+dz),'설 자리 없음')
    print('  물칸 3x3 위 사람 자리',[[int(body[P(x+a,yw+1,z+c)]) for a in(-1,0,1)] for c in(-1,0,1)],'우물 바닥에서 뚫린 칸',[(x+a,yw-3,z+c) for a in(-1,0,1) for c in(-1,0,1) if free[P(x+a,yw-3,z+c)]])
for x,z in((3338,3181),(3339,3182)):
    y=next(y for y in range(130,60,-1) if wat[P(x,y,z)]); D=go(P(x,y-1,z)); print('연못 구멍',(x,z),'물낯',y,'→ 안뜰 우물 밑',int(D[P(3228,88,3231)]),'→ 길가 우물 밑',int(D[P(3533,71,3086)]))
for y in(89,88,87,86,84): print('연못 y',y,' '.join(''.join('~' if wat[P(x,y,z)] else '.' if free[P(x,y,z)] else '#' for x in range(3332,3346)) for z in range(3177,3187)))
