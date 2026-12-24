"""문을 연 방에서 도착 자리 → 각 단계 → 제단까지 걸어지는지, 누르는 자리 옆에 설 수 있는지, 바닥 밝기"""
from collections import deque; import 사당퍼즐 as Q2, 사당퍼즐3; from 사당방 import *; import sys
for s in (int(v) for v in sys.argv[1:]):
    m=getattr(Q2,f'room{s}')(); V=m.V; K_=Q2.io.REG.keys; nm=np.array([k.split('[')[0].replace('minecraft:','') for k in K_]); N_=nm[V]; g=Q2.THEME[s][0]+'_stained_glass'; free=np.isin(N_,['air','light','lantern','end_rod','light_blue_carpet']); door=np.zeros(V.shape,bool)
    for a,e in m.st: door[m.Y0:m.Y0+5,e+2+12,13:17]=1
    free|=door
    if s==6: free|=(m.ax<2)&(m.y>=0)&(m.y<4)&np.isin(N_,[c+'_stained_glass' for c in Q2.GC])
    if s in(4,8,20,21,25,27,30,31):
        for a,e in m.st: free&=~((m.z>=a+3)&(m.z<=e-2)&(m.y==-1))       # 건너는 곳은 다리로 봄
    if s==15: free|=np.isin(N_,Q2.MC)&(m.y>=0)
    st=lambda y,z,x: 0<=x<30 and free[y,z,x] and free[y+1,z,x] and not free[y-1,z,x]
    S={(m.Y0,12,15)}; q=deque(S)
    while q:
        y,z,x=q.popleft()
        for dz,dx in((0,1),(1,0),(0,-1),(-1,0)):
            for dy in(0,1,-1):
                c=(y+dy,z+dz,x+dx)
                if c not in S and 0<=c[1]<V.shape[1]-1 and st(*c) and (dy<1 or free[y+2,z,x]): S.add(c); q.append(c); break
    r=[(m.Y0,e+12,15) in S for a,e in m.st]; al=any(z-12>=m.za+8 and y>m.Y0+1 for y,z,x in S); L=np.where(N_=='light',13,0)
    lv=np.zeros(V.shape,int); names=[K_[i] for i in np.unique(V)]
    for i in np.unique(V):
        k=K_[i]; n=k.split('[')[0]
        if n.endswith(':light') or n=='light': lv[V==i]=int(__import__('re').search('level[^0-9]*([0-9]+)',k)[1])
        elif any(t in n for t in('froglight','sea_lantern','shroomlight','lava','lantern','glowstone')): lv[V==i]=15
    tr=free|np.isin(N_,['water','glass'])|(np.char.find(N_.astype(str),'stained_glass')>=0)
    for _ in range(14):
        b=lv.copy(); 
        for ax in range(3):
            for d in(1,-1): b=np.maximum(b,np.roll(lv,d,ax)-1)
        lv=np.where(tr|(lv>=12),np.maximum(lv,b),lv)
    F=[lv[c] for c in S]; print(s,'단계 문까지',r,'제단',al,'어두운 바닥(7 아래)',f'{100*np.mean(np.array(F)<7):.1f}%',min(F),'용암',int((N_=='lava').sum()),'물',int((N_=='water').sum()))
