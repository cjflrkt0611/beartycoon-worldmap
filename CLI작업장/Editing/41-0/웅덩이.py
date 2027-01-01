"""물이 저절로 고일 오목한 자리와 물길 후보(4칸 간격). 읽기만"""
import numpy as np, heapq, json
from scipy import ndimage as ND
q=np.load('_물전체.npz'); S=4; g=q['g'][:6000:S,:6000:S].astype(float); w=q['w'][:6000:S,:6000:S]; wet=w>-999; g=ND.median_filter(g,3); g=np.where(wet,w,g); H,W=g.shape
F=np.full((H,W),np.inf); par=np.full((H,W),-1,np.int32); hp=[]; seen=np.zeros((H,W),bool)
lab,_=ND.label(wet,np.ones((3,3))); sz=np.bincount(lab.ravel()); sz[0]=0; out=np.isin(lab,np.nonzero(sz>200)[0])   # 바다·강·큰 호수로 나감
for z,x in np.argwhere(out): F[z,x]=g[z,x]; seen[z,x]=1; hp.append((g[z,x],int(z),int(x)))
heapq.heapify(hp)
while hp:
    h,z,x=heapq.heappop(hp)
    for a,b in ((1,0),(-1,0),(0,1),(0,-1),(1,1),(1,-1),(-1,1),(-1,-1)):
        i,j=z+a,x+b
        if 0<=i<H and 0<=j<W and not seen[i,j]: seen[i,j]=1; F[i,j]=max(h,g[i,j]); par[i,j]=z*W+x; heapq.heappush(hp,(F[i,j],i,j))
dep=F-g; l,n=ND.label(dep>=2); R=[]; D=np.load('_거리.npz')['D']
for i,s in enumerate(ND.find_objects(l),1):
    m=l[s]==i; a=int(m.sum())*S*S
    if a<400: continue
    z,x=ND.center_of_mass(np.where(m,dep[s],0)); z,x=int(z+s[0].start)*S,int(x+s[1].start)*S; R.append(dict(x=x,z=z,넓이=a,깊이=int(dep[s][m].max()),수면=int(F[s][m].min()),거리=int(D[min(z//5,1199),min(x//5,1199)])))
np.savez_compressed('_흐름.npz',F=F.astype(np.float32),par=par,dep=dep.astype(np.float32),g=g.astype(np.float32)); json.dump(R,open('_웅덩이.json','w'),ensure_ascii=False)
H_=[r for r in R if 2450<r['x']<3820 and 2690<r['z']<3700]; print('언덕',len(H_)); [print(r) for r in sorted(H_,key=lambda r:-r['넓이'])[:18]]
print('맵 전체, 물에서 250칸↑ 먼 곳',len(R)); [print(r) for r in sorted([r for r in R if r['거리']>250 and r not in H_],key=lambda r:-r['넓이'])[:34]]
def path(x,z):
    p=[]; c=(z//S)*W+x//S
    while c>=0 and not out[c//W,c%W]: p.append((c%W*S,c//W*S)); c=par[c//W,c%W]
    return p
for t,x,z in (('언덕 북쪽 벼랑 밑',2639,2616),('북벼랑 계단밭 밑',3330,2640),('들판 남',2350,2418),('들판',2840,2329),('화산 남들',1959,2152),('화산 서',848,2313),('화산 북동',1577,834),('설원 협곡',4159,839),('설원 남',4291,1164),('사막 서',4634,3277),('사막 남',4756,3606),('사막 동',5290,3654),('사막 북들',4669,2720),('언덕 서쪽 밖',2435,3223)):
    p=path(x,z); print(t,(x,z),'물길 길이',len(p)*S,'→',p[-1] if p else None,'지나는 낮은 턱',int(max([dep[b//S,a//S] for a,b in p]+[0])))
