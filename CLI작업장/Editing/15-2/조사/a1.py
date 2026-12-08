import numpy as np, json
from scipy import ndimage as ndi
d=np.load("Editing/15-1/모자이크_후.npz")
hg=d['hg'].astype(np.int16); hga=d['hga'].astype(np.int16); hs=d['hs'].astype(np.int16); hf=d['hf'].astype(np.int16)
art=d['art']; tree=d['tree']; top=d['top']; names=d['names']; gbio=d['gbio']; bn=d['bnames']
R=np.load("Editing/15-2/조사/road_all.npy")
wet=hf>hg
# ocean = wet/low connected to corner
low=wet|(hg<62)
lab,n=ndi.label(low); ocean=lab==lab[0,0]
land=~ocean
np.save("Editing/15-2/조사/ocean.npy",ocean)
out={}
out['land_area']=int(land.sum())
SEEDS = {'화산': (1080, 1114), '황혼의 숲': (2800, 1000), '북부 툰드라': (4300, 800), '바람 고원': (4950, 1950), '엘프': (700, 2900), '로비': (3100, 3250), '중앙 들판': (2900, 2100), '사막': (4900, 3900), '쌍둥이산·늪': (1750, 4300), '바다 섬': (3100, 5100), '남동 해안': (4800, 5300), '남서 해안': (700, 5300)}
S=4
Z,X=np.mgrid[0:6000:S,0:6000:S]
k=list(SEEDS); D=np.stack([np.hypot(X-SEEDS[n][0],Z-SEEDS[n][1]) for n in k]); own=np.argmin(D,0)
L=land[::S,::S]; G=hg[::S,::S]; GA=hga[::S,::S]; HS=hs[::S,::S]; A=art[::S,::S]; T=tree[::S,::S]; W=wet[::S,::S]&L
reg={}
for i,n in enumerate(k):
    m=(own==i)&L
    if m.sum()==0: continue
    xs=X[m]; zs=Z[m]
    gi=np.argmax(np.where(m,G,-999)); ai=np.argmax(np.where(m,GA,-999)); si=np.argmax(np.where(m&A,HS,-999))
    reg[n]=dict(넓이=int(m.sum()*S*S), x범위=[int(np.percentile(xs,2)),int(np.percentile(xs,98))], z범위=[int(np.percentile(zs,2)),int(np.percentile(zs,98))],
      땅높이_중앙=int(np.median(G[m])), 땅높이_p90=int(np.percentile(G[m],90)), 자연최고=[int(X.flat[gi]),int(Z.flat[gi]),int(G.flat[gi])],
      인공포함최고=[int(X.flat[ai]),int(Z.flat[ai]),int(GA.flat[ai])], 인공물최고=[int(X.flat[si]),int(Z.flat[si]),int(HS.flat[si])],
      나무비율=round(float(T[m].mean()),3), 물비율=round(float(W[m].mean()),3), 인공비율=round(float(A[m].mean()),4), 길칸=int(R[::S,::S][m].sum()*16))
out['지역(씨앗점 최근접, 추정 경계)']=reg
json.dump(out,open("Editing/15-2/조사/a1.json","w",encoding="utf-8"),ensure_ascii=False,indent=1)
for n,v in reg.items(): print(n,v)
