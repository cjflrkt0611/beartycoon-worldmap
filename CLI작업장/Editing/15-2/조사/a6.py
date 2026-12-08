import numpy as np, json
from scipy import ndimage as ndi
d=np.load("Editing/15-1/모자이크_후.npz")
hg=d['hg'].astype(np.int16); art=d['art']; tree=d['tree']; hf=d['hf']
ocean=np.load("Editing/15-2/조사/ocean.npy"); R=np.load("Editing/15-2/조사/road_all.npy")
wet=(hf>hg)
B=16; n6=375
def blk(a,f): return f(a.reshape(n6,B,n6,B),axis=(1,3))
relief=blk(hg,np.max)-blk(hg,np.min); artb=blk(art,np.any); treeb=blk(tree,np.mean); wetb=blk(wet,np.any); roadb=blk(R,np.any)
near=ndi.binary_dilation(artb|wetb,iterations=3)
empty=(relief<=6)&(treeb<0.05)&~near&~roadb
dist=ndi.distance_transform_edt(empty)*B
D=dist.copy(); res=[]
gm=blk(hg,np.mean)
for _ in range(6):
    p=np.unravel_index(np.argmax(D),D.shape); r=D[p]; x=p[1]*B+8; z=p[0]*B+8
    rr=int(r/B); s=np.s_[max(0,p[0]-rr):p[0]+rr+1,max(0,p[1]-rr):p[1]+rr+1]
    res.append(dict(원중심=[int(x),int(z)],빈원반지름=int(r),원넓이=int(np.pi*r*r),원안땅높이=[int(gm[s].min()),int(gm[s].max())]))
    k=int(700/B); D[max(0,p[0]-k):p[0]+k+1,max(0,p[1]-k):p[1]+k+1]=0
print(res)
x0,x1,z0,z1=1350,2800,1650,2900
print('상자 안 빈평지 비율', float(empty[z0//B:z1//B,x0//B:x1//B].mean()))
# 본류
s=np.s_[1400:4000,3700:4300]; w=wet[s]&~(hg[s]<40)
print('본류 상자 물칸',int(w.sum()), '수면Y중앙', int(np.median(hf[s][w])))
rows=[]
for z in range(1500,4000,250):
    xs=np.nonzero(wet[z,3600:4400])[0]+3600
    rows.append((z,int(xs.min()) if len(xs) else None,int(xs.max()) if len(xs) else None,len(xs)))
print(rows)
json.dump(dict(빈원=res,상자빈비율=float(empty[z0//B:z1//B,x0//B:x1//B].mean()),본류줄=rows),open("Editing/15-2/조사/a6.json","w",encoding="utf-8"),ensure_ascii=False,indent=1)
