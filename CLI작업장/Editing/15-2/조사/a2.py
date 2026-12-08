import numpy as np, json, collections
from scipy import ndimage as ndi
d=np.load("Editing/15-1/모자이크_후.npz")
hg=d['hg'].astype(np.int16); hga=d['hga'].astype(np.int16); hs=d['hs'].astype(np.int16); hf=d['hf'].astype(np.int16)
art=d['art']; tree=d['tree']; top=d['top']; names=d['names']; gbio=d['gbio']; bn=d['bnames']
R=np.load("Editing/15-2/조사/road_all.npy"); ocean=np.load("Editing/15-2/조사/ocean.npy")
wet=hf>hg
x0,x1,z0,z1=1350,2800,1650,2900
sl=np.s_[z0:z1,x0:x1]
g=hg[sl]; L=~ocean[sl]; W=wet[sl]&L; dry=L&~W
o={}
o['상자']=[x0,x1,z0,z1]; o['상자넓이']=(x1-x0)*(z1-z0); o['육지']=int(L.sum()); o['물']=int(W.sum())
gv=g[dry]
o['땅높이']=dict(최저=int(gv.min()),최고=int(gv.max()),평균=round(float(gv.mean()),1),표준편차=round(float(gv.std()),1),p5=int(np.percentile(gv,5)),p25=int(np.percentile(gv,25)),p50=int(np.percentile(gv,50)),p75=int(np.percentile(gv,75)),p95=int(np.percentile(gv,95)))
mi=np.unravel_index(np.argmin(np.where(dry,g,999)),g.shape); ma=np.unravel_index(np.argmax(np.where(dry,g,-999)),g.shape)
o['최저자리']=[int(mi[1]+x0),int(mi[0]+z0)]; o['최고자리']=[int(ma[1]+x0),int(ma[0]+z0)]
# 64x64 칸 높낮이
gb=g[:1248//64*64,:1450//64*64]
rel=[]
for i in range(0,gb.shape[0],64):
    for j in range(0,gb.shape[1],64):
        b=gb[i:i+64,j:j+64]; rel.append(int(b.max()-b.min()))
rel=np.array(rel); o['64칸덩이_높낮이']=dict(개수=len(rel),중앙=int(np.median(rel)),p90=int(np.percentile(rel,90)),최대=int(rel.max()),비율_8이하=round(float((rel<=8).mean()),3),비율_15이하=round(float((rel<=15).mean()),3))
# 경사
gy,gx=np.gradient(g.astype(np.float32)); slope=np.hypot(gx,gy)
o['경사']=dict(평균=round(float(slope[dry].mean()),3),비율_0_2미만=round(float((slope[dry]<0.2).mean()),3),비율_1이상=round(float((slope[dry]>=1).mean()),3))
c=collections.Counter(top[sl][dry].ravel().tolist()); tot=dry.sum()
o['지면재질']=[[str(names[k]),round(v/tot,4)] for k,v in c.most_common(10)]
bb=gbio[z0//4:z1//4,x0//4:x1//4]; c=collections.Counter(bb.ravel().tolist()); tot2=bb.size
o['바이옴']=[[str(bn[k]),round(v/tot2,4)] for k,v in c.most_common(10)]
o['나무칸비율']=round(float(tree[sl][dry].mean()),4); o['인공칸비율']=round(float(art[sl][dry].mean()),4); o['길칸']=int(R[sl].sum())
dR=ndi.distance_transform_edt(~R[sl])
o['길에서거리']=dict(중앙=int(np.median(dR[dry])),최대=int(dR[dry].max()),비율_100초과=round(float((dR[dry]>100).mean()),3),비율_250초과=round(float((dR[dry]>250).mean()),3))
fa=np.unravel_index(np.argmax(np.where(dry,dR,0)),dR.shape); o['길에서가장먼자리']=[int(fa[1]+x0),int(fa[0]+z0),int(dR[fa])]
# 국지 기준면: 129칸 중앙값(4배 축소)
S=4; G4=hg[::S,::S].astype(np.float32)
base=ndi.median_filter(G4,size=33)  # 132칸
np.save("Editing/15-2/조사/base4.npy",base)
bs=base[z0//4:z1//4,x0//4:x1//4]
HS4=ndi.maximum_filter(hs,size=4)[::S,::S][z0//4:z1//4,x0//4:x1//4]
HG4=ndi.maximum_filter(hg,size=4)[::S,::S][z0//4:z1//4,x0//4:x1//4]
HA4=ndi.maximum_filter(hga,size=4)[::S,::S][z0//4:z1//4,x0//4:x1//4]
for nm,arr in [('자연땅',HG4),('인공포함땅',HA4),('나무포함윗면',HS4)]:
    for th in (10,20,30):
        m=(arr-bs)>=th; lb,n=ndi.label(m,np.ones((3,3)))
        o.setdefault('기준면대비솟은덩이',{})[f'{nm}_+{th}']=int(n)
    m=(arr-bs)>=20; lb,n=ndi.label(m,np.ones((3,3))); objs=ndi.find_objects(lb); lst=[]
    for i,s in enumerate(objs):
        sub=np.where(lb[s]==i+1,arr[s]-bs[s],-99); p=np.unravel_index(np.argmax(sub),sub.shape)
        zz=(s[0].start+p[0])*4+z0; xx=(s[1].start+p[1])*4+x0
        lst.append([int(xx),int(zz),int(arr[s][p]),int(sub[p]),int((lb[s]==i+1).sum()*16)])
    lst.sort(key=lambda r:-r[3]); o.setdefault('솟은덩이_+20목록(x,z,꼭대기Y,기준면위,넓이)',{})[nm]=lst[:25]
json.dump(o,open("Editing/15-2/조사/a2.json","w",encoding="utf-8"),ensure_ascii=False,indent=1)
print(json.dumps(o,ensure_ascii=False,indent=0)[:6000])
