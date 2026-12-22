"""서쪽 구역과 나머지 구역 사이: 전에 걸어지던 가장 짧은 길과 거기서 꺼진 칸, 후에 남은 가장 좁은 틈."""
from 공통 import *
from collections import deque
src=(HERE/'r12_걷기.py').read_text(encoding='utf8').split('deck=')[0]; exec(src)
H0,H1=Hs; C0,C1=Cs; u,c=np.unique(C1[(H1>100)&K],return_counts=True); o=np.argsort(c)[::-1]; big,west=u[o[0]],u[o[1]]; print('구역',c[o[:3]])
Wm,Bm=C1==west,C1==big; print('서쪽 구역 범위 x',np.nonzero(Wm)[1].min()+X0,np.nonzero(Wm)[1].max()+X0,'z',np.nonzero(Wm)[0].min()+Z0,np.nonzero(Wm)[0].max()+Z0)
dt,ii=ndi.distance_transform_edt(~Bm,return_indices=True); q=np.where(Wm&(H1>100),dt,1e9); 
L,_=ndi.label(q<16); 
for j in range(1,L.max()+1):
    p=np.unravel_index(np.argmin(np.where(L==j,q,1e9)),q.shape); b=ii[:,p[0],p[1]]; 
    if abs(int(H1[p])-int(H1[tuple(b)]))<12: print('가까운 틈: 서쪽',(p[1]+X0,int(H1[p])+1,p[0]+Z0),'나머지',(b[1]+X0,int(H1[tuple(b)])+1,b[0]+Z0),'사이',round(float(q[p]),1),'칸, 사이 바닥 전/후',int(H0[(p[0]+b[0])//2,(p[1]+b[1])//2]),int(H1[(p[0]+b[0])//2,(p[1]+b[1])//2]))
# 전 세계에서 서쪽→나머지 최단 길(여러 갈래: 한 번 찾은 자리 둘레 30칸을 막고 다시)
ban=np.zeros(K.shape,bool)
for t in range(4):
    S=Wm&~ban; pr=np.full(K.shape,-1,np.int64); W=K.shape[1]; dq=deque(); 
    for z,x in np.argwhere(S&ndi.binary_dilation(~Wm)): pr[z,x]=z*W+x; dq.append((z,x))
    end=None
    while dq:
        z,x=dq.popleft()
        if Bm[z,x]: end=(z,x); break
        for a,b in ((1,0),(-1,0),(0,1),(0,-1)):
            r,s=z+a,x+b
            if 0<=r<K.shape[0] and 0<=s<W and pr[r,s]<0 and K[r,s] and not ban[r,s] and not Wm[r,s] and abs(int(H0[r,s])-int(H0[z,x]))<=1: pr[r,s]=z*W+x; dq.append((r,s))
    if end is None: print('더 없음'); break
    path=[end]
    while pr[path[-1]]!=path[-1][0]*W+path[-1][1]: path.append(divmod(int(pr[path[-1]]),W))
    path=path[::-1]; m=path[len(path)//2]; print('전 길',t+1,'길이',len(path),'시작',(path[0][1]+X0,int(H0[path[0]])+1,path[0][0]+Z0),'끝',(path[-1][1]+X0,int(H0[path[-1]])+1,path[-1][0]+Z0),'꺼진 깊이',[int(H0[p]-H1[p]) for p in path][:40]); 
    ban[max(m[0]-30,0):m[0]+30,max(m[1]-30,0):m[1]+30]=True
