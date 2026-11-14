"""F6 Akala: three irregular round pools, connected overflow cascades to sea.
Also remove the old twelve rounded reef pedestals; retain coral placement.
All inputs are F5 snapshots so rebuilding is deterministic/idempotent.
"""
from pathlib import Path
import numpy as np,json
from scipy.ndimage import distance_transform_edt,gaussian_filter,maximum_filter,label,binary_dilation
from PIL import Image
D=Path(__file__).resolve().parent
a=dict(np.load(D/'f5_terrain_data.npz'));h=a['height'].copy();w=a['water'].copy();tc=a['terrain'].copy();ids=a['islands'];N=len(h);z,x=np.mgrid[:N,:N]
rng=np.random.default_rng(2026102806)
baseh=np.load(D/'f2_source.npz')['height']
removed=a['reef'].copy()&(ids==0)
h[removed]=baseh[removed]
# Coral colonies keep their plan positions and shapes, and follow the restored bed.
coral=np.load(D/'f5_reef_blocks.npy').copy();oldh=a['height']
for row in coral:row[1]+=int(h[row[2],row[0]]-oldh[row[2],row[0]])
np.save(D/'reef_blocks.npy',coral)
a['reef']=np.zeros_like(removed);a['reef_groups']=np.zeros_like(ids);a['reef_channel']=np.zeros_like(removed)

# Remove the old sliced pond and ledges before rebuilding separate pools.
ak=ids==3;oldpond=a['pond'];oldzone=binary_dilation(oldpond|a['lake_ledges'],iterations=5)&ak
_,near=distance_transform_edt(oldzone,return_indices=True)
inpaint=gaussian_filter(h[tuple(near)].astype(float),9)
h[oldzone]=np.rint(inpaint[oldzone]).astype(h.dtype);w[oldzone]=0;tc[oldzone]=0
noise=gaussian_filter(rng.normal(size=(N,N)),5);noise/=noise.std()
specs=[{'name':'upper','cx':480,'cz':850,'rx':58,'rz':39,'level':86},
       {'name':'middle','cx':385,'cz':933,'rx':53,'rz':42,'level':78},
       {'name':'lower','cx':488,'cz':979,'rx':46,'rz':27,'level':70}]
pond=np.zeros((N,N),bool);tier=np.zeros((N,N),np.uint8);pools=[]
for j,s in enumerate(specs):
    dx=x-s['cx'];dz=z-s['cz'];ang=np.arctan2(dz/s['rz'],dx/s['rx'])
    radius=1+.10*np.sin(3*ang+j)+.065*np.sin(5*ang+1.3*j)+.035*np.sin(9*ang+.6*j)
    field=(dx/s['rx'])**2+(dz/s['rz'])**2
    mask=(field<radius**2+.045*noise)&ak
    assert not (mask&pond).any();pools.append(mask);pond|=mask;tier[mask]=j+1

# Independent, bent links; the switch point sits in the land neck, so each
# transition contains a real vertical waterfall rather than a painted stripe.
def raster_link(points,firstmask,lastmask,high,low,index):
    pts=np.asarray(points,float);parts=[]
    for p,q in zip(pts[:-1],pts[1:]):
        steps=max(2,int(np.linalg.norm(q-p)*3));parts.append(np.linspace(p,q,steps,endpoint=False))
    pts=np.vstack([*parts,pts[-1:]])
    cum=np.r_[0,np.cumsum(np.linalg.norm(np.diff(pts,axis=0),axis=1))];cum/=cum[-1]
    infirst=firstmask[np.rint(pts[:,1]).astype(int),np.rint(pts[:,0]).astype(int)]
    inlast=lastmask[np.rint(pts[:,1]).astype(int),np.rint(pts[:,0]).astype(int)]
    lastfirst=float(cum[np.where(infirst)[0][-1]]);firstlast=float(cum[np.where(inlast)[0][0]])
    assert firstlast>lastfirst,(index,lastfirst,firstlast)
    switch=(lastfirst+firstlast)/2
    dist=np.full((N,N),999.,float);t=np.zeros((N,N),float)
    for (px,pz),u in zip(pts,cum):
        qx0=max(0,int(px-7));qx1=min(N,int(px+8));qz0=max(0,int(pz-7));qz1=min(N,int(pz+8));sl=np.s_[qz0:qz1,qx0:qx1]
        d=np.hypot(x[sl]-px,z[sl]-pz);better=d<dist[sl];dist[sl][better]=d[better];t[sl][better]=u
    width=3.1+.6*np.sin(t*22+index)+.35*noise
    m=(dist<width)&~pond&((ak)|(ids==0))
    # Keep offshore endpoint at ocean level, never create a raised sea platform.
    lev=np.where(t<switch,high,low).astype('uint8');m&=((ids!=0)|(lev==63))
    return m,lev,{'index':index,'switch_fraction':switch,'upstream_level':high,'downstream_level':low,'centerline_xz':pts[::max(1,len(pts)//12)].round(1).tolist()}

links=[([(480,850),(453,875),(435,889),(428,908),(385,933)],pools[0],pools[1],86,78),
       ([(385,933),(419,949),(437,962),(447,969),(488,979)],pools[1],pools[2],78,70),
       ([(488,979),(489,1003),(483,1014),(476,1046)],pools[2],ids==0,70,63)]
channels=np.zeros_like(pond);channelid=np.zeros_like(ids);waternew=np.zeros_like(w);linkreports=[]
for i,(points,first,last,high,low)in enumerate(links):
    mask,lev,rep=raster_link(points,first,last,high,low,i+1)
    assert not(mask&channels).any();channels|=mask;channelid[mask]=i+1;waternew[mask]=lev[mask];linkreports.append(rep)
for j,s in enumerate(specs):waternew[pools[j]]=s['level']
wetnew=pond|channels

# Natural bank flats, then a broad transition into the existing island.
# Surface convention: water array is the surface boundary; ground block Y=level
# puts its top one block above that boundary.
distance,nearest=distance_transform_edt(~wetnew,return_indices=True)
nearlevel=waternew[tuple(nearest)].astype(int)
blendzone=ak&~wetnew&(distance<=25)
smoothlevel=gaussian_filter(nearlevel.astype(float),8)
shorehold=np.clip((3-distance)/2,0,1)
target=shorehold*nearlevel+(1-shorehold)*smoothlevel+np.clip((distance-5)/16,0,1)*noise*.7
blend=np.clip((25-distance)/20,0,1);blend=blend*blend*(3-2*blend)
h[blendzone]=np.rint(h[blendzone]*(1-blend[blendzone])+target[blendzone]*blend[blendzone]).astype(h.dtype)
tc[blendzone&~((tc==3)&(z>1045))]=0
depth=np.zeros_like(h)
for j,s in enumerate(specs):
    m=pools[j];inside=distance_transform_edt(m)
    d=2+np.floor(inside/8).astype(int)+np.rint(np.clip(noise*.55,-1,1)).astype(int)
    d=np.clip(d,2,7);depth[m]=d[m];h[m]=s['level']-1-d[m];w[m]=s['level'];tc[m]=4
for i in range(1,4):
    m=channelid==i;d=2+(noise>.55).astype(int);depth[m]=d[m]
    land=m&ak;h[land]=waternew[land].astype(int)-1-d[land];w[land]=waternew[land];tc[land]=4
    offshore=m&(ids==0);w[offshore]=63;h[offshore]=np.minimum(h[offshore],60);tc[offshore]=4

# Cardinal bank cells are exactly one block above the adjacent water boundary,
# except the exposed face of the intentional cascade.
neighbor=np.maximum.reduce([np.roll(waternew,1,0),np.roll(waternew,-1,0),np.roll(waternew,1,1),np.roll(waternew,-1,1)])
bank=(neighbor>0)&ak&~wetnew
h[bank]=neighbor[bank];tc[bank]=0;w[bank]=0
falls=[];fallcolumns=np.zeros_like(pond)
for i in range(1,4):
    m=(channelid==i)|((ids==0)&(i==3)&binary_dilation(channelid==3,iterations=1))
    m&=(w>0)&(neighbor>w)
    for sz,sx in zip(*np.where(m)):
        for y in range(int(w[sz,sx]),int(neighbor[sz,sx])):falls.append((sx,y,sz,8))
    fallcolumns|=m
fallblocks=np.asarray(falls,np.int16);np.save(D/'waterfall_blocks.npy',fallblocks)

# Replace the old Akala upper trail portion only where the new pool system sits.
# A cost path on dry land skirts the lakes and joins the preserved south trail.
oldpath=(tc==3)&ak&(z<=1045);tc[oldpath]=0
from heapq import heappush,heappop
start=(803,535);goal=(1046,560)
avoid=binary_dilation(wetnew,iterations=7);dry=ak&~avoid&(w==0)
for point in [start,goal]:assert dry[point],point
distwet=distance_transform_edt(~wetnew)
cost=np.full((N,N),np.inf);cost[start]=0;prev={};heap=[(0,start)]
while heap:
    val,(sz,sx)=heappop(heap)
    if val!=cost[sz,sx]:continue
    if(sz,sx)==goal:break
    for dz,dx in [(1,0),(-1,0),(0,1),(0,-1)]:
        nz,nx=sz+dz,sx+dx
        if not dry[nz,nx]:continue
        # Prefer a shoreline walk at a useful offset, with broad corners.
        add=1+.025*abs(distwet[nz,nx]-14)+.45*abs(int(h[nz,nx])-int(h[sz,sx]))
        nv=val+add
        if nv<cost[nz,nx]:cost[nz,nx]=nv;prev[(nz,nx)]=(sz,sx);heappush(heap,(nv,(nz,nx)))
assert np.isfinite(cost[goal]);route=[goal]
while route[-1]!=start:route.append(prev[route[-1]])
route=route[::-1];routearray=np.asarray(route)
from scipy.ndimage import gaussian_filter1d
smoothed=np.rint(gaussian_filter1d(routearray.astype(float),10,axis=0,mode='nearest')).astype(int)
clear=distance_transform_edt(~wetnew)
valid=clear[smoothed[:,0],smoothed[:,1]]>5
smoothed[~valid]=routearray[~valid];smoothed[0]=routearray[0];smoothed[-1]=routearray[-1]
routearray=smoothed;route=[tuple(v)for v in routearray]
center=np.zeros_like(pond);center[routearray[:,0],routearray[:,1]]=1
dr,nearestpath=distance_transform_edt(~center,return_indices=True)
path=(dr<=3.5)&ak&~wetnew
# A Lipschitz envelope of center heights gives every adjacent path column a
# walkable <=1 change in every direction, without using stair blocks.
profile=np.array([h[pz,px]for pz,px in route],float)
profile=gaussian_filter(profile,5)
for _ in range(3):
 for j in range(1,len(profile)):profile[j]=np.clip(profile[j],profile[j-1]-1,profile[j-1]+1)
 for j in range(len(profile)-2,-1,-1):profile[j]=np.clip(profile[j],profile[j+1]-1,profile[j+1]+1)
ch=np.zeros_like(h);ch[routearray[:,0],routearray[:,1]]=np.rint(profile).astype(int)
pathheight=ch[tuple(nearestpath)];h[path]=pathheight[path];tc[path]=3
# Preserve the south part of the old trail, blending its join locally.
join=path|((tc==3)&ak);points=np.argwhere(join)
for _ in range(8):
    changes=0
    for sz,sx in points:
        vals=[int(h[nz,nx])for nz,nx in [(sz-1,sx),(sz+1,sx),(sz,sx-1),(sz,sx+1)]if join[nz,nx]]
        if vals:
            lo=max(vals)-1;hi=min(vals)+1
            if lo<=hi:
                new=int(np.clip(h[sz,sx],lo,hi));changes+=int(new!=h[sz,sx]);h[sz,sx]=new
    if changes==0:break

a['height']=h;a['water']=w;a['terrain']=tc;a['pond']=pond;a['lake_tier']=tier;a['lake_ledges']=bank;a['channels']=channels;a['waterfall_columns']=fallcolumns;a['lake_depth']=depth
changedground=(h!=oldh)|(w!=a['water'])|(tc!=a['terrain'])
# Stop trees and ground plants from occupying new water or the bank transition.
edited=oldzone|blendzone|wetnew|path
a['forest'][edited]=False;a['flowers'][edited]=False
a['reserve'][wetnew|path]=True
upper=a['upper'].copy();upper&=~wetnew&~bank&(tc!=3)&(w==0)
dh=np.maximum.reduce([abs(h-np.roll(h,1,0)),abs(h-np.roll(h,-1,0)),abs(h-np.roll(h,1,1)),abs(h-np.roll(h,-1,1))])
upper&=~((ak&edited)&(dh>3));a['upper']=upper
# Preserve the established whole-map 97/2/1 gentle-ground target by adding
# coherent local shoulders on Akala only, away from lakes, banks and paths.
safe=ak&upper&(tc==0)&(distance>28)&(distance_transform_edt(tc!=3)>10)&(maximum_filter(dh,7)<=1)&(distance_transform_edt(upper)>5)
def smallnoise(scale,seed):
    from scipy.ndimage import zoom
    rr=np.random.default_rng(seed);f=zoom(rr.normal(size=(N//scale+2,N//scale+2)),scale,order=3)[:N,:N];return(f-f.mean())/f.std()
f2=smallnoise(12,20612);f3=smallnoise(11,20613);base=h.copy();t2=t3=4.;best=(1e9,h.copy())
def stats(v):
    ds=np.r_[abs(np.diff(v,axis=0))[upper[1:]&upper[:-1]],abs(np.diff(v,axis=1))[upper[:,1:]&upper[:,:-1]]];nz=ds[ds>0]
    return{j:float((nz==j).mean()*100)for j in [1,2,3,4,5]}
for sweep in range(3):
    for mode in [2,3]:
        lo,hi=.7,5.
        for _ in range(14):
            t=(lo+hi)/2
            if mode==2:t2=t
            else:t3=t
            q=base+np.where(safe&(f3>t3),3,np.where(safe&(f2>t2),2,0));pp=stats(q)
            err=sum(abs(pp[k]-v)for k,v in [(1,97),(2,2),(3,1)])+10*(pp[4]+pp[5])
            if err<best[0]:best=(err,q.copy())
            if pp[mode]>(2 if mode==2 else 1):lo=t
            else:hi=t
h=best[1];a['height']=h
for _ in range(4):
    for axis in [0,1]:
        ds=abs(np.diff(h,axis=axis));mm=(upper[1:]&upper[:-1])if axis==0 else(upper[:,1:]&upper[:,:-1])
        for sz,sx in np.argwhere((ds>3)&mm):
            nz,nx=(sz+1,sx)if axis==0 else(sz,sx+1)
            if safe[sz,sx]and h[sz,sx]>h[nz,nx]:h[sz,sx]=h[nz,nx]+3
            elif safe[nz,nx]and h[nz,nx]>h[sz,sx]:h[nz,nx]=h[sz,sx]+3

np.savez_compressed(D/'terrain_data.npz',**a)
for name,values in [('heightmap_16bit',(h*257).astype('uint16')),('water_levels',w),('terrain_classes',tc),('forest_mask',a['forest'].astype('uint8')*8),('flower_mask',a['flowers'].astype('uint8')*255),('upper_measurement_mask',upper.astype('uint8')*255),('lake_tier',tier),('reef_mask',np.zeros_like(w))]:
    target=D/(name+'.png');tmp=target.with_suffix('.tmp.png');Image.fromarray(values).save(tmp);Image.open(tmp).load();tmp.replace(target)
metrics={'seed':2026102806,'pools':[],'links':linkreports,'waterfall_blocks':len(fallblocks),'removed_reef_pedestal_columns':int(removed.sum()),'coral_blocks_regrounded':int(np.count_nonzero(coral[:,1]!=np.load(D/'f5_reef_blocks.npy')[:,1]))}
for j,s in enumerate(specs):
    m=pools[j];metrics['pools'].append({**s,'water_columns':int(m.sum()),'water_block_depth_range':[int(depth[m].min()),int(depth[m].max())]})
for name,m in [('whole_upper',upper),('akala_upper',upper&ak),('abandoned_upper',upper&(ids==4))]:
    delta=np.r_[abs(np.diff(h,axis=0))[m[1:]&m[:-1]],abs(np.diff(h,axis=1))[m[:,1:]&m[:,:-1]]];non=delta[delta>0]
    metrics[name]={'nonflat_pairs':len(non),'percent':{str(i):float((non==i).mean()*100)for i in [1,2,3]},'max_delta':int(non.max())}
(D/'f6_metrics.json').write_text(json.dumps(metrics,indent=2));print(json.dumps(metrics,indent=2))
