"""지금 걸어서 학원 건물 바닥으로 들어가는 길 자리 → _학원길.npy (x,z)"""
from 도구 import *; b=(1690,1910,4700,4940,-24,110); A=rdw(*b); O=(b[0],b[4],b[2]); art=TT['art'][A]; p=(TT['air']|TT['plant'])[A]
starts={'북':(1840,4704,0),'서':(1696,4790,-3),'남':(1770,4934,-7),'동':(1862,4790,-5)}; C=set(); H,Z,X=A.shape
def snap(x,z,y): i,j=z-O[2],x-O[0]; ys=[k for k in range(1,H-2) if p[k,i,j] and p[k+1,i,j] and not p[k-1,i,j]]; return (min(ys,key=lambda k:abs(k+O[1]-y)),i,j)
s=snap(*starts['북']); D=walk(A,s)[0]; R=D>=0; print({k:bool(R[snap(*v)]) for k,v in starts.items()})
fl=np.zeros_like(art); fl[1:]=art[:-1]; T_=R&fl; l,k=ND.label(T_,np.ones((3,3,3))); sz=np.bincount(l.ravel()); sz[0]=0; print('닿는 건물 바닥 덩이(20칸↑)',int((sz>=20).sum()))
def back(D,q):
    P=[q]
    while D[q]>0:
        y,i,j=q; f=None
        for a,c in((1,0),(-1,0),(0,1),(0,-1)):
            ii,jj=i+a,j+c
            if 0<=ii<Z and 0<=jj<X:
                for yy in range(max(y-1,0),min(y+4,H)):
                    if D[yy,ii,jj]==D[q]-1: f=(yy,ii,jj); break
            if f: break
        if not f:
            for yy in(y-1,y+1):
                if D[yy,i,j]==D[q]-1: f=(yy,i,j)
        if not f: break
        q=f; P.append(q)
    return P
import heapq
nat=np.isin(names(A),['stone','andesite','granite','diorite','tuff','grass_block','dirt','coarse_dirt','rooted_dirt','podzol','gravel','mud','packed_mud','copper_ore','moss_block','cobblestone','mossy_cobblestone','deepslate','calcite','coal_ore','iron_ore','clay','sand']); zz=np.zeros((Z,X))
ns=ND.gaussian_filter(np.random.default_rng(17).normal(0,1,(Z,X)),5); ns/=ns.std(); cost=1+3.2/(1+np.exp(-2.2*ns))
def wander(D,ent):
    """들판 쪽은 구불구불하게: 땅 높이를 1칸 이하로 오르내리며 잡음 값이 낮은 데로"""
    pass
E=[]                                              # 들어가는 자리 = 옛 길이 자연 땅에서 건물 바닥으로 바뀌는 칸
gy=np.full((Z,X),-1)
for nm,v in starts.items():
    s=snap(*v); D=walk(A,s)[0]
    for t in [j for j in np.argsort(-sz) if sz[j]>=(20 if nm=='북' else 120)]:
        q=np.argwhere(l==t); d=D[tuple(q.T)]; d=np.where(d<0,1<<30,d); m=d.argmin()
        if d[m]>=1<<30: continue
        pt=back(D,tuple(int(a) for a in q[m]))[::-1]; n0=[bool(nat[y-1,i,j]) for y,i,j in pt]; k=n0.index(False) if False in n0 else len(pt)
        e=pt[max(k-1,0)]; E.append((nm,s,e)); C|={(j+O[0],i+O[2]) for y,i,j in pt[max(k-4,0):]}      # 건물 안쪽 길은 그대로
U={}
for nm,s,e in E: U.setdefault(nm,{}).setdefault((e[1]//6,e[2]//6),e)
S_=np.zeros_like(p); S_[1:-1]=p[1:-1]&p[2:]&~p[:-2]&~TT['fluid'][A][:-2]&nat[:-2]
for nm,es in U.items():
    s=snap(*starts[nm]); dist={s:0.}; pr={}; h=[(0.,s)]; want=set(es.values()); 
    while h and want:
        d,u=heapq.heappop(h)
        if d>dist[u]: continue
        want.discard(u); y,i,j=u
        for a,c in((1,0),(-1,0),(0,1),(0,-1)):
            ii,jj=i+a,j+c
            if not(1<=ii<Z-1 and 1<=jj<X-1): continue
            for yy in(y+1,y,y-1):
                if 1<=yy<H-1 and S_[yy,ii,jj] and (yy<=y or p[y+2,i,j]) and (yy>=y or p[y+1,ii,jj]):
                    nd=d+cost[ii,jj]*(1.41 if a and c else 1)*(1+.6*(yy!=y)); w=(yy,ii,jj)
                    if nd<dist.get(w,1e9): dist[w]=nd; pr[w]=u; heapq.heappush(h,(nd,w))
                    break
    miss=0
    for e in es.values():
        if e not in dist: miss+=1; print('못 닿음',nm,e[2]+O[0],e[0]+O[1],e[1]+O[2]); continue
        u=e
        while u in pr: C.add((u[2]+O[0],u[1]+O[2])); u=pr[u]
    print(nm,'들어가는 자리',len(es),'못 닿음',miss,'길 칸',len(C))
np.save('_학원들머리.npy',np.array([(e[2]+O[0],e[0]+O[1],e[1]+O[2]) for es in U.values() for e in es.values()])); np.save('_학원길.npy',np.array(sorted(C),np.int32))
