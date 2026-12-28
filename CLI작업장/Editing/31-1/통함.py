import sys; sys.path[:0]=['../28-0','../26-0']; from 짓기 import *; from 마무리도구 import *
V,O=rd('_자리.npz'); V=V[:110]; X0,Y0,Z0=O; d=np.load('_자리판.npz'); h,wt,tr=d['h'],d['wt'],d['tr']; N=Nm(V); P=N.isin(PLN)|N.end('_carpet'); wa=N.isin(['water'])
def gy(x,z,lim=20):
    c=P[:,z-Z0,x-X0]; s=~c&~wa[:,z-Z0,x-X0]; ys=[y for y in range(1,lim-Y0) if s[y-1] and c[y] and c[y+1]]; return ys[-1]
def bfs(swim):
    st=np.zeros(V.shape,bool); st[1:-1]=P[1:-1]&P[2:]&(~P[:-2]&(~wa[:-2]|swim))
    if swim: st[1:-1]|=wa[1:-1]&(P[2:]|wa[2:])      # 헤엄
    D=np.full(V.shape,-1,np.int32); s=(gy(1195,2905),2905-Z0,1195-X0); D[s]=0; q=deque([s]); pr={}
    while q:
        y,i,j=q.popleft()
        for a,c in((1,0),(-1,0),(0,1),(0,-1),(0,0)):
            ii,jj=i+a,j+c
            if not(0<=ii<V.shape[1] and 0<=jj<V.shape[2]): continue
            for dy in((1,0,-1,-2,-3) if (a or c) else ((1,-1) if swim and wa[y,i,j] else ())):
                yy=y+dy
                if 1<=yy<V.shape[0]-2 and st[yy,ii,jj] and D[yy,ii,jj]<0 and (dy<1 or P[y+2,i,j] or wa[y+2,i,j]): D[yy,ii,jj]=D[y,i,j]+1; pr[(yy,ii,jj)]=(y,i,j); q.append((yy,ii,jj)); break
    return D,pr
for sw in(False,True):
    D,pr=bfs(sw); t=(gy(1405,2905),2905-Z0,1405-X0); print('헤엄' if sw else '걷기','안쪽 → 호숫가 서쪽 선반',int(D[t]))
    if D[t]>=0:
        p=[t]
        while p[-1] in pr: p.append(pr[p[-1]])
        p=p[::-1]; print([(p_[2]+X0,p_[0]+Y0,p_[1]+Z0) for p_ in p[::max(1,len(p)//14)]],'물 칸',sum(bool(wa[q]) or bool(wa[q[0]-1,q[1],q[2]]) for q in p),'최고',max(q[0] for q in p)+Y0)
box=dict(가_서쪽선반=(1372,1445,2846,2950),나_앞물=(1440,1520,2850,3000),다_동쪽들=(1580,1680,2800,3010),라_북쪽물가=(1400,1520,2740,2800),마_남서물가=(1355,1500,3030,3110))
for k,(a,b,c,e) in box.items():
    s=np.s_[c-Z0:e-Z0,a-X0:b-X0]; H,w=h[s],wt[s]; dry=(w<H)&(H<12); print(k,'뭍',int(dry.sum()),'높이',np.percentile(H[dry],[5,50,95]).tolist() if dry.any() else '','나무 덮개',round(float(tr[s][dry].mean()),2) if dry.any() else '','물',int((w>=H).sum()),'깊이',np.percentile((w-H)[w>=H],[10,50,90]).tolist() if (w>=H).any() else '')
mu=np.argwhere(N.isin(['red_mushroom_block'])); print('붉은 버섯',(mu.min(0)[::-1]+[X0,0,0]).tolist() if len(mu) else 0, mu[:,2].min()+X0,mu[:,2].max()+X0,mu[:,1].min()+Z0,mu[:,1].max()+Z0) if len(mu) else 0
