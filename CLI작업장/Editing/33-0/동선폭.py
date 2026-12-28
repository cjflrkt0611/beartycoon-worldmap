"""문·어귀마다 광장까지 가장 넓은 길의 가장 좁은 곳과 뛰어야 하는 턱 수. 인자: [목록.npz ...]"""
from 도구 import *; import heapq
b=(1300,1500,2660,2850,-45,90); V=rdw(*b); O=(b[0],b[4],b[2])
for f in sys.argv[1:]:
    d=np.load(f); c=d['c']-np.array(O); K=[]
    K=ids(d['keys'])
    ok=((c>=0)&(c<np.array([V.shape[2],V.shape[0],V.shape[1]]))).all(1); V[c[ok,1],c[ok,2],c[ok,0]]=K[d['a'][ok]]
n=names(V); H,Z,X=V.shape; C=V.copy(); C[n=='cave_air']=AIR
k=[y for y in range(1,H-2) if C[y,2776-O[2],1410-O[0]]==AIR and C[y-1,2776-O[2],1410-O[0]]!=AIR and y+O[1]>-12][0]; D,st=walk(C,(k,2776-O[2],1410-O[0])); W=D>=0
# 층마다 옆으로 트인 정도(걷는 칸에서 못 걷는 칸까지 거리, 위아래 1칸 허용)
W1=ND.binary_dilation(W,np.ones((7,1,1))); cl=np.zeros(W.shape,np.int16)
for y in range(H):
    if W[y].any():
        m=np.pad(W1[y],1); 
        for w_ in range(1,8):          # w_ x w_ 네모가 들어가는 칸 = 폭 w_
            o=ND.binary_opening(m,np.ones((w_,w_)))[1:-1,1:-1]; cl[y][o]=w_
cl[~W]=0
best={}; s=(k,2776-O[2],1410-O[0]); pq=[(-99,s)]; best[s]=99; par={}
while pq:
    c,u=heapq.heappop(pq); c=-c
    if c<best[u]: continue
    y,z,x=u
    for a,e in((1,0),(-1,0),(0,1),(0,-1)):
        for dy in(0,1,-1,-2):
            v=(y+dy,z+a,x+e)
            if 0<=v[0]<H and 0<=v[1]<Z and 0<=v[2]<X and W[v]:
                q=min(c,int(cl[v])); 
                if q>best.get(v,0): best[v]=q; par[v]=u; heapq.heappush(pq,(-q,v))
SV=dict(np.load('_동선.npz')) if 0 else {}
drs=[(int(x+O[0]),int(y+O[1]),int(z+O[2])) for y,z,x in np.argwhere(np.char.endswith(n,'_door')) if 1335<=x+O[0]<=1470 and 2685<=z+O[2]<=2815 and not nx(V[y-1,z,x]).endswith('_door')]
G=[('동문',1470,2774),('서문',1342,2791),('북문 굴',1368,2714),('북쪽 풀밭',1404,2697),('부두(남)',1400,2803)]
def tgt(x,y,z):
    q=[v for v in best if abs(v[2]+O[0]-x)<=1 and abs(v[1]+O[2]-z)<=1 and (y is None or abs(v[0]+O[1]-y)<=1)]; return max(q,key=lambda v:best[v]) if q else None
low=np.array([('_slab' in k or '_stairs' in k) for k in names(V).ravel()]).reshape(V.shape)
for t in [('문',)+d for d in drs]+[(a,x,None,z) for a,x,z in G]:
    v=tgt(t[1],t[2],t[3])
    if v is None: print(t,'**못 감**'); continue
    p=[v]; 
    while p[-1] in par: p.append(par[p[-1]])
    # 문에서 4칸 안은 문 폭이라 뺌
    q=[(int(cl[a]),(a[2]+O[0],a[0]+O[1],a[1]+O[2])) for a in p if abs(a[2]+O[0]-t[1])+abs(a[1]+O[2]-t[3])>4]; m=min(q) if q else (0,0); jump=sum(1 for a,b_ in zip(p[1:],p[:-1]) if b_[0]-a[0]==1 and not low[b_[0]-1,b_[1],b_[2]] and not low[a[0],b_[1],b_[2]] or False); nar=[tuple(int(i) for i in e[1]) for e in q if e[0]<=1]
    print(t,'길이',len(p),'가장 좁은 폭',m[0],'뛰는 턱',jump,'폭1 칸',len(nar),nar[::4][:4])

    SV[' '.join(map(str,t))]=np.array([(a[2]+O[0],a[0]+O[1],a[1]+O[2]) for a in p])
np.savez('_동선.npz',**SV)
