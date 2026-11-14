import sys; sys.path.insert(0,'/home/claude/scripts')
from common import *
from scipy import ndimage as nd
g=np.load('rb_ground.npy');water=np.load('m/water.npy');own=np.load('m/owner05.npy')
S=np.s_[2::4,2::4]
owner=own[S].copy(); isl_own=(owner>=8)&(owner<=11); owner[isl_own]=0
gg=g[S]; wt=water[S]
oc,_=nd.label((gg<62)|wt); sea=oc==oc[0,0]
landc,nl=nd.label(~sea); sz=np.bincount(landc.ravel()); sz[0]=0
islands=np.zeros_like(sea)
for k in (8,9,10,11):
    ids=np.unique(landc[(own[S]==k)&~sea]); ids=ids[ids>0]
    if len(ids): islands|=landc==ids[np.argmax(sz[ids])]
z,x=np.mgrid[:owner.shape[0],:owner.shape[1]]
ds={};pts={}
for k in [1,2,3,4,5,6,7,12]:
    d,ij=nd.distance_transform_edt(owner!=k,return_indices=True);ds[k]=d.astype('f4');pts[k]=ij
ids=list(ds);rank=np.argsort(np.stack([ds[k] for k in ids]),axis=0)[:2];first=np.take(ids,rank[0]);second=np.take(ids,rank[1])
pairs=[(1,2),(3,4),(4,5),(6,2),(6,5),(6,7),(2,12),(5,7)]
out=np.zeros(owner.shape,'u1');phase=np.zeros(owner.shape,'f4')
for j,(a,b) in enumerate(pairs,1):
    da,db=ds[a],ds[b];span=np.hypot(*(pts[a]-pts[b]))
    sel=((first==a)&(second==b))|((first==b)&(second==a))
    face=((pts[a][0]-z)*(pts[b][0]-z)+(pts[a][1]-x)*(pts[b][1]-x))<.15*da*db
    mask=sel&(owner==0)&~sea&~islands&((da+db)<1.35*span+5)&face
    out[mask]=j;phase[mask]=(da/(da+db+1e-6))[mask]
mainland=(~sea)&~islands
big=np.isin(landc,[i for i in range(1,nl+1) if sz[i]>2000])&mainland
coast=big^nd.binary_erosion(big);dc,pt=nd.distance_transform_edt(~coast,return_indices=True);di=nd.distance_transform_edt(~islands);idx=tuple(pt)
harbor=(di+dc<1.4*di[idx]+16)&(di[idx]<165)&(dc<di[idx]+14)&(z>850)
est=(z>pt[0]-14)&(ds[12][idx]<105)&(pt[0]>1060)&(dc<78)
for j,m in [(10,est),(9,harbor)]:
    ok=m&(out==0)&~islands&((sea)|(big&(dc<25)))&(owner==0)
    out[ok]=j
# W11: remaining land between regions (not sea, not region, not island, not W1-10)
w11=(owner==0)&~sea&~islands&(out==0)
out[w11]=11
full=out.repeat(4,0).repeat(4,1)[:6000,:6000]
full[np.isin(own,[1,2,3,4,5,6,7,12])]=0
full[np.isin(own,[8,9,10,11])&(full==11)]=0
np.save('m/wzones.npy',full); np.save('m/sea4.npy',sea); np.save('m/islands4.npy',islands)
print(np.bincount(full.ravel(),minlength=12))
