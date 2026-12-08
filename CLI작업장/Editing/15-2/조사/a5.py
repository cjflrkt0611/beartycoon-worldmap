import numpy as np, json
from scipy import ndimage as ndi
d=np.load("Editing/15-1/모자이크_후.npz")
hg=d['hg'].astype(np.int16); hs=d['hs']; art=d['art']; tree=d['tree']; hf=d['hf']
ocean=np.load("Editing/15-2/조사/ocean.npy"); R=np.load("Editing/15-2/조사/road_all.npy")
wet=(hf>hg)&~ocean
o={}
# 길: 가운데 상자 안 길 덩어리
x0,x1,z0,z1=1350,2800,1650,2900
r=R[z0:z1,x0:x1]; lb,n=ndi.label(r,np.ones((3,3))); L=[]
for i,s in enumerate(ndi.find_objects(lb)):
    m=lb[s]==i+1; c=int(m.sum())
    if c<200: continue
    zz,xx=np.nonzero(m); zz=zz+s[0].start+z0; xx=xx+s[1].start+x0
    # 끝점 근사: z 최소/최대 점
    a=np.argmin(zz); b=np.argmax(zz); a2=np.argmin(xx); b2=np.argmax(xx)
    L.append(dict(칸=c,x범위=[int(xx.min()),int(xx.max())],z범위=[int(zz.min()),int(zz.max())],북끝=[int(xx[a]),int(zz[a])],남끝=[int(xx[b]),int(zz[b])],서끝=[int(xx[a2]),int(zz[a2])],동끝=[int(xx[b2]),int(zz[b2])]))
o['가운데상자_길덩이']=L
# z 줄마다 길 x 위치(200칸 간격)
prof={}
for z in range(z0,z1,100):
    xs=np.nonzero(R[z,x0:x1])[0]+x0
    prof[z]=[int(v) for v in xs[::4]][:12]
o['z줄별_길x']=prof
# 빈 땅: 16칸 칸
B=16; n6=6000//B
def blk(a,f): return f(a.reshape(n6,B,n6,B),axis=(1,3))
relief=blk(hg,np.max)-blk(hg,np.min)
artb=blk(art,np.any); treeb=blk(tree,np.mean); wetb=blk(wet|ocean,np.any); roadb=blk(R,np.any)
# 주변 인공·물 3칸(48칸) 안 없음
near=ndi.binary_dilation(artb|wetb,iterations=3)
empty=(relief<=6)&(treeb<0.05)&~near&~roadb
lab,n=ndi.label(empty)
sz=ndi.sum(empty,lab,range(1,n+1)); order=np.argsort(-sz)[:8]
dist=ndi.distance_transform_edt(empty)
top=[]
for k in order:
    m=lab==k+1; zz,xx=np.nonzero(m); di=np.where(m,dist,0); p=np.unravel_index(np.argmax(di),di.shape)
    g=blk(hg,np.mean)[m]
    top.append(dict(넓이=int(sz[k]*B*B),x범위=[int(xx.min()*B),int(xx.max()*B+B)],z범위=[int(zz.min()*B),int(zz.max()*B+B)],무게중심=[int(xx.mean()*B+8),int(zz.mean()*B+8)],
      안쪽최대원반지름=int(dist[p]*B),원중심=[int(p[1]*B+8),int(p[0]*B+8)],땅높이평균=round(float(g.mean()),1),땅높이범위=[int(g.min()),int(g.max())]))
o['빈평지_상위(16칸칸: 높낮이≤6, 나무<5%, 48칸안 인공·물 없음, 길 없음)']=top
o['빈평지_전체넓이']=int(empty.sum()*B*B); o['육지넓이']=int((~ocean).sum())
# 물: 육지 안 물 덩어리
lb,n=ndi.label(wet,np.ones((3,3))); sz=ndi.sum(wet,lb,range(1,n+1)); order=np.argsort(-sz)[:14]; W=[]; OB=ndi.find_objects(lb)
for k in order:
    s=OB[k]; m=lb[s]==k+1
    ws=hf[s][m]; h=s[0].stop-s[0].start; w=s[1].stop-s[1].start
    W.append(dict(넓이=int(sz[k]),x범위=[s[1].start,s[1].stop],z범위=[s[0].start,s[0].stop],수면Y중앙=int(np.median(ws)),길쭉함=round(max(h,w)**2/float(sz[k]),1)))
o['육지안_물덩이_상위']=W
o['육지안_물전체']=int(wet.sum())
json.dump(o,open("Editing/15-2/조사/a5.json","w",encoding="utf-8"),ensure_ascii=False,indent=1)
print(json.dumps(o,ensure_ascii=False))
