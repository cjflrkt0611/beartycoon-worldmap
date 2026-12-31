"""38-0 맵이 얼마나 비었나(12/29 전체 판독, 읽기만). 볼거리까지 걷는 시간·눈높이에서 보이는 것·가장 빈 곳. python 빈맵재기.py"""
import sys,os,json,math; os.chdir(os.path.dirname(os.path.abspath(__file__))); sys.path[:0]=['../35-0','../37-1']; import numpy as np, scipy.ndimage as ND; from scipy.spatial import cKDTree
from 구조물 import G as SG; Z=np.load('../35-0/판독_전체_20261229.npz',allow_pickle=True); g,top,fl,art,tree,lava=[Z[k] for k in('ground','top','fluid','art','tree','lava')]; print('art',int(art.sum()),'tree',int(tree.sum()))
P=[]; 
for a,L in SG:
    for r,n,_,_,q in L: P+=[(x,z,n,'구조물') for x,z in q]
for i in range(1,36):
    f=f'../24-1/입구_{i}.json'
    if os.path.exists(f): d=json.load(open(f,encoding='utf8')); d and P.append((np.mean([q['x'] for q in d]),np.mean([q['z'] for q in d]),f'사당{i}','사당'))
마을=dict(새벽녘=(3145,3170,190),매마린=(5205,3095,130),모락모락=(1055,1125,130),재투성이=(995,1545,130),소곤잎새=(1410,2765,85),그믐달=(2040,4225,120),휘파람=(5062,1776,150),잠긴종=(1615,4225,100),삐거덕=(3065,4495,200),뭉게굴뚝=(3145,5090,220),꽃바람=(3860,5330,60),호호입김=(3750,370,60))
P+=[(x,z,k,'마을') for k,(x,z,_) in 마을.items()]
P+=[(x,z,n,'던전·광산') for x,z,n in[(3411,3146,'던1'),(1022,2884,'던2'),(4968,3400,'던3'),(2878,1611,'던9'),(3241,3242,'광1'),(1136,2525,'광3'),(4974,2863,'광4'),(4312,1928,'광6'),(4056,505,'광7'),(3309,5210,'광8'),(1866,4467,'광9'),(2861,1372,'광10')]]
P+=[(x,z,f'방랑자{i}','사람') for i,(x,z) in enumerate([(2819,2654),(1838,3037),(4378,3186),(1526,1849),(4248,2112),(3825,1191),(2033,3748),(2819,2004),(3561,4226)],1)]
if __name__=='__main__':
    land=(fl<=g)&(g>-22)&~lava; out=np.ones_like(land); yy,xx=np.mgrid[0:6000,0:6000]
    for k,(x,z,r) in 마을.items(): out&=(xx-x)**2+(yy-z)**2>r*r
    print('뭍',round(land.sum()/1e6,1),'km²  마을 밖 뭍',round((land&out).sum()/1e6,1)); import collections; c=collections.Counter(p[3] for p in P); print('볼거리',len(P),dict(c),'뭍 1km²마다',round(len(P)/(land.sum()/1e6),1))
    T=cKDTree([p[:2] for p in P]); rng=np.random.default_rng(1); q=np.argwhere(land&out); q=q[rng.choice(len(q),6000,replace=False)]; d,_=T.query(q[:,::-1]); 
    for v,n in((4.317,'걷기'),(5.612,'달리기')): s=d/v; print(n,'가장 가까운 볼거리까지 초: 가운데',round(np.median(s)),'90%',round(np.percentile(s,90)),'최대',round(s.max()),'| 40초 넘게 가야 하는 땅',f'{(s>40).mean():.0%}')
    # 곧게 달릴 때 볼거리(48칸 안으로 지나감) 사이 간격: 아무 두 뭍 자리 1500칸 길
    gaps=[]; 
    for k in range(400):
        a=q[rng.integers(len(q))][::-1].astype(float); th=rng.random()*2*math.pi; L=a+np.arange(0,1500,4)[:,None]*np.array([math.cos(th),math.sin(th)]); ok=((L>0)&(L<5999)).all(1); L=L[ok]; L=L[land[L[:,1].astype(int),L[:,0].astype(int)]]
        if len(L)<200: continue
        near=T.query(L)[0]<48; run=0; m=0
        for b in near: run=0 if b else run+4; m=max(m,run); 
        gaps.append((m,near.mean()))
    G_=np.array(gaps); print('1500칸 곧게 갈 때: 볼거리 곁(48칸)을 지나는 때',f'{G_[:,1].mean():.0%}','가장 긴 빈 구간 가운데값',np.median(G_[:,0]),'칸 = 달려서',round(np.median(G_[:,0])/5.612),'초')
    # 눈높이에서 보이는 지은 것
    H=np.maximum(top,g).astype(np.int32); q2=q[:3000]; seen={64:0,128:0,256:0}; n=0; sky=[]
    lb,_=ND.label(ND.binary_dilation(art,iterations=2)); sz=np.bincount(lb.ravel()); big=(sz[lb]>=60)&(lb>0)&art; R=np.arange(3,257)
    A=np.linspace(0,2*np.pi,120,endpoint=False); C,S=np.cos(A)[:,None]*R,np.sin(A)[:,None]*R; far=[]
    for z,x in q2:
        X=np.clip((x+C).astype(int),0,5999); Zz=np.clip((z+S).astype(int),0,5999); e=g[z,x]+2.62; sl=(H[Zz,X]+1-e)/R; mx=np.maximum.accumulate(sl,1); vis=sl>=mx-1e-9; hit=(vis&big[Zz,X]); far.append((np.where(vis,R,0).max(1)).mean())
        w=np.where(hit.any(0))[0]; dmin=R[w[0]] if len(w) else 999
        for k in seen: seen[k]+=dmin<=k
    print('눈높이(120방향)에서 지은 것이 하나라도 보이는 땅',{f'{k}칸 안':f'{v/len(q2):.0%}' for k,v in seen.items()},'눈길이 닿는 거리 평균',round(np.mean(far)))
    # 가장 빈 곳 열둘
    s=16; gx,gz=np.meshgrid(np.arange(8,6000,s),np.arange(8,6000,s)); lm=land[gz,gx]&out[gz,gx]; D=T.query(np.c_[gx.ravel(),gz.ravel()])[0].reshape(gx.shape)*lm; E=[]; D2=D.copy()
    for _ in range(14): i=np.unravel_index(D2.argmax(),D2.shape); E.append((int(gx[i]),int(gz[i]),int(D2[i]))); D2[(gx-gx[i])**2+(gz-gz[i])**2<350**2]=0
    print('가장 빈 곳(x,z,가장 가까운 볼거리까지)',E)
    from collections import Counter; bn=Z['biomes'][Z['biome']]; 
    np.savez('_빈맵.npz',D=D,E=np.array(E))
