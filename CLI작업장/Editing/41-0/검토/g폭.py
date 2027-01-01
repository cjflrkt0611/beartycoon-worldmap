from 걷 import *
import pickle
R,RV=pickle.load(open(H+'/_서는자리.pkl','rb'))
Z,X=N.shape[1:]; w=np.zeros((Z,X),bool)
for (x,z),r in R.items():
    if any(f in(50,50.5,51) for f in r): w[z,x]=1
print('길칸(발 90~91)',int(w.sum()))
g=lambda x,z:(z-OZ,x-OX)
def reach(k,s,t):
    # k×k 사람이 지나가는지: k×k 창이 다 길인 왼위 자리
    e=w.copy()
    for a in range(k):
        for b in range(k): e&=np.roll(np.roll(w,-a,0),-b,1)
    l,n=ND.label(e); 
    def c(p): 
        q=[l[p[0]-a,p[1]-b] for a in range(k) for b in range(k) if l[p[0]-a,p[1]-b]]; return set(map(int,q))
    return bool(c(s)&c(t)),e
S=[('서못 북 3168',g(3168,3206)),('굴 3186',None),('굴 가운데 3229',g(3229,3176)),('동못 3293',g(3293,3179)),('호숫가 3312',g(3312,3173))]
for a,b in((0,2),(2,3),(3,4),(0,4)):
    print(S[a][0],'→',S[b][0],{k:reach(k,S[a][1],S[b][1])[0] for k in(1,2,3,4,5)})
# x 마다 북쪽 물가 길 너비(z 방향 이어진 칸), 물 바로 북쪽
wt=WATt[N][49]; pr=[]
comp=ND.label(w)[0]; main=comp[g(3229,3176)]
for x in range(3162,3318):
    c=[z for z in range(3165,3215) if comp[z-OZ,x-OX]==main and not (NM[N[50,z-OZ,x-OX]].endswith('_slab'))]; pr.append((len(c),x,min(c)if c else 0,max(c) if c else 0))
print('x별 길 칸수 적은 곳',sorted(pr)[:25])
# 가장 가까운 물 아닌 막힘까지 폭(대각 포함): 거리변환으로 최소 폭
d=ND.distance_transform_cdt(np.pad(w&(comp==main),1),'chessboard')[1:-1,1:-1]
def widest(s,t):
    for k in range(1,9): pass
# 좁은 곳: 3칸 폭 통로가 끊기는 자리
ok,e=reach(3,S[0][1],S[4][1]); 
E3=ND.binary_dilation(e,np.ones((3,3)),origin=0); 
op=np.zeros_like(w)
for a in range(3):
    for b in range(3): op|=np.roll(np.roll(e,a,0),b,1)
thin=w&~op&(comp==main); l,n=ND.label(thin,np.ones((3,3))); z_=[(int((l==i).sum()),C((50,*np.argwhere(l==i).min(0))),C((50,*np.argwhere(l==i).max(0)))) for i in range(1,n+1) if (l==i).sum()>=6]; print('3칸 폭이 안 되는 자리',z_[:20])
def hm(x0,x1,z0,z1):
    print('x',x0,'~',x1-1)
    for z in range(z0,z1):
        s=''
        for x in range(x0,x1):
            r=[f for f in R.get((x-OX,z-OZ),[]) if 50<=f<=53]; t=NM[N[50,z-OZ,x-OX]]
            s+=('0' if min(r)==50 else '.' if min(r)==50.5 else str(int(min(r)-50))) if r else '~' if wt[z-OZ,x-OX] and t in('air',) else 'o' if wt[z-OZ,x-OX] else 'f' if t in('spruce_fence','candle') else ' '
        print(z,s)
hm(3178,3262,3172,3212); hm(3250,3332,3164,3206)
# 머리 높이
mh=[]
for z,x in np.argwhere(w&(comp==main)):
    y=51 
    if x+OX<3174 or x+OX>3276: continue
    k=50
    while k<80 and NOEMP[N[k,z,x]]==False: k+=1
    mh.append((k-50,x+OX,z+OZ,NM[N[k,z,x]]))
mh.sort(); print('머리 위 빈 높이 분포',collections.Counter(a for a,*_ in mh)); print(mh[:10])
# 물에서 나오기
ex=np.zeros_like(w)
for (x,z),r in R.items():
    if any(49.5<=f<=50.5 for f in r): ex[z,x]=1
surf=wt&AIRt[N[50]]; near=ND.binary_dilation((N!=V).any(0),iterations=1); o=surf&ND.binary_dilation(ex)
l,n=ND.label(wt); D=np.full(wt.shape,-1); D[o]=0; Q=collections.deque(map(tuple,np.argwhere(o)))
while Q:
    a,b=Q.popleft()
    for i,j in((1,0),(-1,0),(0,1),(0,-1)):
        p=(a+i,b+j)
        if 0<=p[0]<Z and 0<=p[1]<X and wt[p] and D[p]<0: D[p]=D[a,b]+1; Q.append(p)
q=near&wt; print('새 물에서 뭍까지 최대',D[q].max(),'못 나옴',int((D[q]<0).sum()),[(C((49,*p)),int(D[tuple(p)])) for p in np.argwhere(q&(D==D[q].max()))][:3])
