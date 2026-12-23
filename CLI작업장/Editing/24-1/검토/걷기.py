"""걸어서 원판까지(1칸 오르기, 1.8칸 키)와 굴이 새로 뚫렸는지. 인자: npz 폴더"""
import sys,numpy as np; from collections import deque
from scipy import ndimage as ND
N=48
for k in(1,2):
    d=np.load(f'{sys.argv[1]}/b{k}.npz'); A,B=d['A'],d['B']
    PL='air cave_air short_grass tall_grass cornflower wildflowers bush fern large_fern poppy dandelion'.split()
    p=lambda V:np.isin(V,PL)
    fl=[]
    for V in(A,B):
        lb,n=ND.label(p(V)); fl.append(lb==lb[-1,0,0])
    new=fl[1]&~fl[0]&p(A); q=np.argwhere(new); print(k,'하늘과 새로 이어진 빈칸(전에는 닫힌 굴)',len(q),q.min(0)-[30,N,N] if len(q) else '',q.max(0)-[30,N,N] if len(q) else '')
    # 옆으로 뚫린 구멍: 새 표면 아래로 하늘에서 6방으로 닿는 칸
    a=p(B); 
    roof=lambda V:np.maximum.accumulate(~p(V)[::-1],0)[::-1]
    u=[(f&roof(V)) for f,V in((fl[0],A),(fl[1],B))]; k2=u[1]&~u[0]; k2[:, :, :]&=True; z=np.arange(97)-N
    sel=k2[:, (z<-17),:]; q=np.argwhere(sel); print('  북쪽 턱 아래로 새로 열린 지붕 밑 빈칸',len(q),[(int(c)-N,int(a_)-30,int(b)-N) for a_,b,c in q[:20]])
    # 걷기: 원판에서 거꾸로 퍼짐(내려갈 때 3칸, 오를 때 1칸 = 거꾸로)
    slab=np.isin(B,['andesite_slab']); top=lambda y,z,x:(y+.5) if slab[y,z,x] else y+1
    solid=~p(B)&(B!='water'); H={}
    def stands(z,x):
        if (z,x) not in H: H[z,x]=[y+(0.5 if slab[y,z,x] else 1) for y in range(0,60) if solid[y,z,x] and not solid[y+1,z,x] and not solid[y+2,z,x]]
        return H[z,x]
    zf={1:0,2:0}; import re
    s=(None)
    for cz in range(N,N+20):
        if B[31,cz,N]=='light_blue_stained_glass' or B[31,cz,N]=='lime_stained_glass': s=cz
    start=(s,N,32.0); print('  원판 높이칸',stands(s,N)); Q=deque([start]); S={start}; far=0; dirs={}
    while Q:
        z0,x0,h=Q.popleft()
        if max(abs(z0-N),abs(x0-N))>=40: dirs[('북' if z0-N<-39 else '남' if z0-N>39 else '서' if x0<N else '동')]=1; continue
        for dz,dx in((0,1),(0,-1),(1,0),(-1,0)):
            for hh in stands(z0+dz,x0+dx):
                if h-hh<=1.0 and hh-h<=1.0 and (z0+dz,x0+dx,hh) not in S: S.add((z0+dz,x0+dx,hh)); Q.append((z0+dz,x0+dx,hh))
    print('  오르내림 1칸으로 원판과 이어진 방향',list(dirs),'닿는 칸',len(S))
    # 반블록만(점프 없이)
    Q=deque([start]); S={start}
    while Q:
        z0,x0,h=Q.popleft()
        if max(abs(z0-N),abs(x0-N))>=40: continue
        for dz,dx in((0,1),(0,-1),(1,0),(-1,0)):
            for hh in stands(z0+dz,x0+dx):
                if abs(h-hh)<=.6 and (z0+dz,x0+dx,hh) not in S: S.add((z0+dz,x0+dx,hh)); Q.append((z0+dz,x0+dx,hh))
    print('  점프 없이 원판과 이어진 칸',len(S),'앞 계단 z',max(q[0] for q in S)-N)
    print('  돌아올 자리',[str(v) for v in B[29:33,s+10:s+16,N].T.ravel()][:0], s-N)
