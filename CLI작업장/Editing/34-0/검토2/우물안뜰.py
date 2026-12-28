"""우물 둘과 연못 구멍: 1칸 폭·2칸 높이 사람 이동(헤엄 포함), 동굴 이어짐, 물 넘침"""
from 공 import *
from collections import deque
b=(3180,3575,3040,3300,40,140); V=rdw(*b); O=(b[0],b[4],b[2]); X0,Y0,Z0=O; H,Z,X=V.shape; n=names(V); T=TT
wat=n=='water'; soft=T['air'][V]|T['plant'][V]|wat|np.char.endswith(n,'_carpet')|np.isin(n,['iron_chain','chain','lantern','soul_lantern','rail','torch','wall_torch'])|(np.char.endswith(n,'_sign'))|(n=='light')|np.char.endswith(n,'_door')|np.char.endswith(n,'_fence_gate'); chainlike=np.isin(n,['iron_chain','chain','lantern','soul_lantern']); free=soft&~chainlike; body=free.copy(); body[:-1]&=free[1:]; body[-1]=False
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
U=go(P(3228,88,3231)); g=np.zeros((Z,X),int)
print('문을 지나갈 수 있다고 보고, 안뜰 우물 밑에서 올라와 닿는 땅')
for x,z in((3225,3231),(3236,3231),(3220,3231),(3228,3238),(3228,3224),(3240,3231)): print((x,z),[(y,int(U[P(x,y,z)])) for y in range(135,118,-1) if U[P(x,y,z)]>=0][:3])
r=(U>=0)&(np.arange(H)[:,None,None]+Y0>=123); q=np.argwhere(r); print('y123 위로 닿은 칸',len(q),'범위 x',q[:,2].min()+X0,q[:,2].max()+X0,'z',q[:,1].min()+Z0,q[:,1].max()+Z0)
s=P(3225,125,3231); D=go(s); print('안뜰 서쪽 땅 (3225,125,3231) 설 자리',bool(body[s]),'→ 물낯',int(D[P(3228,124,3231)]),'→ 구멍',int(D[P(3228,121,3231)]),'→ 동굴 바닥',int(D[P(3228,88,3231)]))
E=go(P(3236,125,3231)); q=np.argwhere(E>=0); print('동쪽 자리(3236,125,3231)에서 닿은 칸',len(q),'범위',q.min(0)+[Y0,Z0,X0],q.max(0)+[Y0,Z0,X0])
for y in(125,126): print('y',y); print('\n'.join(''.join('~' if wat[P(x,y,z)] else '.' if body[P(x,y,z)] else 'D' if 'door' in str(n[P(x,y,z)]) else '#' for x in range(3208,3252)) for z in range(3214,3250)))
