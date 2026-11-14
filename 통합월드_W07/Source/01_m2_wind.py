import sys; sys.path.insert(0,'/home/claude/scripts')
from common import *
from scipy import ndimage as nd
g=np.load('rb_ground.npy');t=np.load('rb_topid.npy');h=np.load('rb_height.npy')
o=np.load('m/owner05.npy'); road=np.load('m/road.npy')
x0,z0,x1,z1=4200,1250,5700,2650
G=g[z0:z1,x0:x1].astype(int); B=o[z0:z1,x0:x1]==5; T=t[z0:z1,x0:x1]; H=h[z0:z1,x0:x1]
for thr in (140,160,180,200):
    lab,n=nd.label(B&(G>=thr)); s=np.bincount(lab.ravel());s[0]=0
    print(thr,n,sorted(s[s>2000],reverse=True)[:10])
thr=160
lab,n=nd.label(B&(G>=thr)); s=np.bincount(lab.ravel());s[0]=0
keep=[i for i in np.argsort(-s) if s[i]>5000]
pl=[]
for i in keep:
    m=lab==i; zz,xx=np.nonzero(m)
    top=int(np.percentile(G[m],95)); mx=int(G[m].max())
    up=m&(G>=top-12)   # upper surface
    cx,cz=float(xx.mean())+x0,float(zz.mean())+z0
    pl.append(dict(label=int(i),centroid_xz=[round(cx),round(cz)],bbox_xz=[int(xx.min())+x0,int(zz.min())+z0,int(xx.max())+x0,int(zz.max())+z0],area_ge160=int(m.sum()),upper_area=int(up.sum()),top_p95=top,top_max=mx,top_median=int(np.median(G[m]))))
pl.sort(key=lambda p:-p['area_ge160'])
# naming by position relative to central (largest)
c=pl[0]['centroid_xz']; pl[0]['name']='CENTRAL'
import math
for p in pl[1:]:
    dx=p['centroid_xz'][0]-c[0]; dz=p['centroid_xz'][1]-c[1]
    ang=(math.degrees(math.atan2(dx,-dz))+360)%360
    dirs=['N','NE','E','SE','S','SW','W','NW']; p['name']=dirs[int((ang+22.5)//45)%8]; p['bearing_from_central_deg']=round(ang)
# distance to tundra (owner 4) and lobby (owner 6) and to the west/southwest
from scipy.ndimage import distance_transform_edt as edt
O=o[::4,::4]
dT=edt(O!=4)*4; dA=edt(O!=6)*4
for p in pl:
    m=lab==p['label']; zz,xx=np.nonzero(m); zz=(zz+z0)//4; xx=(xx+x0)//4
    p['min_dist_to_tundra']=int(dT[zz,xx].min()); p['min_dist_to_lobby']=int(dA[zz,xx].min())
    p['west_edge_x']=p['bbox_xz'][0]; p['southwest_score']=round((p['centroid_xz'][0]-c[0])-(p['centroid_xz'][1]-c[1]))
# bridges: elevated non-natural surface columns spanning between plateaus (height>>ground and outside plateau mask)
plate=np.isin(lab,[p['label'] for p in pl])
br_names=set(names[i] for i in np.unique(T[(H-G>30)&B]))
print('elevated top blocks:',sorted(br_names)[:40])
deck=B&(H-G>25)&~nd.binary_dilation(plate,iterations=1)
deckblocks=['stone_brick_slab','stone_bricks','smooth_stone','smooth_stone_slab','cobblestone','andesite','polished_andesite','stone','stone_slab','oak_planks','spruce_planks','dark_oak_planks','spruce_slab','oak_slab','dark_oak_slab','stone_brick_wall','cobblestone_wall','polished_andesite_slab','andesite_slab','deepslate_bricks','spruce_fence','oak_fence','dirt_path']
isdeck=isin_names(T,deckblocks)&deck
lab2,n2=nd.label(isdeck,structure=np.ones((3,3)));s2=np.bincount(lab2.ravel());s2[0]=0
bridges=[]
for i in np.argsort(-s2):
    if s2[i]<150: break
    zz,xx=np.nonzero(lab2==i); w=xx.max()-xx.min()+1; l=zz.max()-zz.min()+1
    bridges.append(dict(bbox_xz=[int(xx.min())+x0,int(zz.min())+z0,int(xx.max())+x0,int(zz.max())+z0],columns=int(s2[i]),axis='Z' if l>w else 'X',length=int(max(w,l)),width=int(min(w,l)),deck_y=[int(H[lab2==i].min()),int(H[lab2==i].max())],below_ground_min=int(G[lab2==i].min())))
for b in bridges: print('bridge',b)
# entries: roads in B touching ground below 90 at plateau foot connecting to upper surface
json.dump(dict(threshold=thr,plateaus=pl,bridges=bridges),open('m/wind.json','w'),ensure_ascii=False,indent=1)
for p in pl: print({k:v for k,v in p.items() if k!='label'})
np.save('m/wind_lab.npy',lab.astype('u1'))
