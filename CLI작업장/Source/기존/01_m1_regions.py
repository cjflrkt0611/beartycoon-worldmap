import sys; sys.path.insert(0,'/home/claude/scripts')
from common import *
from scipy import ndimage as nd
g=np.load('rb_ground.npy');h=np.load('rb_height.npy');f=np.load('rb_fluid.npy');t=np.load('rb_topid.npy')
o=np.load('m/owner05.npy')
WATER=np.array([n=='water' for n in names]);LAVA=np.array([n=='lava' for n in names])
water=WATER[t]; lava=LAVA[t]
road=np.array([n=='dirt_path' for n in names])[t]
np.save('m/water.npy',water);np.save('m/lava.npy',lava);np.save('m/road.npy',road)
out=[]
for k,nm in IDS.items():
    m=o==k; zz,xx=np.nonzero(m)
    land=m&~water&~lava
    gl=g[land]
    wl=f[m&water]; vals,cnt=np.unique(wl,return_counts=True); order=np.argsort(-cnt)[:4]
    lv=f[m&lava]; lvals,lcnt=np.unique(lv,return_counts=True); lorder=np.argsort(-lcnt)[:3]
    # entry endpoints: road cells within 0..6 blocks outside or on owner edge
    ring=nd.binary_dilation(m,iterations=6)&~nd.binary_erosion(m,iterations=2)
    rr=road&ring; lab,n=nd.label(rr,structure=np.ones((3,3)))
    ents=[]
    for i in range(1,n+1):
        z2,x2=np.nonzero(lab==i)
        if len(x2)<15: continue
        cx,cz=int(np.median(x2)),int(np.median(z2)); ents.append([cx,int(g[cz,cx]),cz,len(x2)])
    ents.sort(key=lambda e:-e[3])
    r=dict(id=k,name=nm,bbox_xz=[int(xx.min()),int(zz.min()),int(xx.max()),int(zz.max())],owner_area=int(m.sum()),land_area=int(land.sum()),
      ground_p5=int(np.percentile(gl,5)),ground_p50=int(np.percentile(gl,50)),ground_p95=int(np.percentile(gl,95)),ground_max=int(gl.max()),
      surface_max=int(h[m].max()),ground_mean=round(float(gl.mean()),1),
      water_levels=[[int(vals[i]),int(cnt[i])] for i in order],lava_levels=[[int(lvals[i]),int(lcnt[i])] for i in lorder],
      road_columns=int((road&m).sum()),entries=ents[:8])
    gm=np.unravel_index(np.argmax(np.where(land,g,-999)),g.shape); r['ground_max_xz']=[int(gm[1]),int(gm[0])]
    out.append(r); print(json.dumps(r,ensure_ascii=False))
json.dump(out,open('m/regions.json','w'),ensure_ascii=False,indent=1)
