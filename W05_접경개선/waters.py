from revision import *
from scipy.interpolate import PchipInterpolator
from functools import lru_cache
from collections import defaultdict
ops=defaultdict(dict);bounds={};wetids={i for i,n in enumerate(names) if n=='water'};water0=getid('water')
waterfall=next(i for i,p in enumerate(pal) if p.get('Properties',{}).get('level')=='8' and p['Name']=='minecraft:water')
def flow(h):return next(i for i,p in enumerate(pal) if p.get('Properties',{}).get('level')==str(h) and p['Name']=='minecraft:water')
def setb(x,y,z,k):ops[x//16,z//16][(int(x%16),int(y+64),int(z%16))]=int(k)
def channel(name,controls,radii,levels,falls=False):
 ctrl=np.array(controls);ts=np.r_[0,np.cumsum(np.hypot(*np.diff(ctrl,axis=0).T))];t=np.linspace(0,ts[-1],int(ts[-1]*4)+1)
 path=PchipInterpolator(ts,ctrl,axis=0)(t);radius=np.interp(t,ts,radii)
 level=np.rint(np.interp(t,ts,levels)).astype(int)
 if falls:
  # Stable pool lips and a short continuous falling curtain at the steep reach.
  hi,lo=levels[0],levels[-1];dist=t/ts[-1];level=np.where(dist<.4,hi,np.where(dist<.5,hi-1,np.where(dist<.55,hi-3,lo)))
 mins=np.floor(path.min(0)-max(radii)-9).astype(int);maxs=np.ceil(path.max(0)+max(radii)+9).astype(int)
 z,x=np.mgrid[mins[1]:maxs[1]+1,mins[0]:maxs[0]+1];ds,idx=cKDTree(path).query(np.c_[x.ravel(),z.ravel()]);ds=ds.reshape(x.shape);idx=idx.reshape(x.shape);r=radius[idx];surf=level[idx];u=t[idx]/ts[-1];active=ds<r;edge=ds-r;ground=g[z,x];depth=np.where(ds<r*.62,3 if not falls else 2,1)
 # A sloped bank reaches the original terrain at the edge of the edit.
 bank=(~active)&(edge<6)&(water[z,x]<ground)
 floors=np.where(active,surf-depth,np.rint((surf+1)*(1-np.clip(edge/6,0,1))+ground*np.clip(edge/6,0,1))).astype(int)
 for i,j in zip(*np.where(active|bank)):
  X,Z=int(x[i,j]),int(z[i,j]);Y=int(surf[i,j]);bed=int(floors[i,j]);old=int(ground[i,j]);hi=max(old,int(water[Z,X]),Y)
  # Respect paths/bridges above the channel and place timber crossings only at existing road intersections.
  for y in range(min(old,bed),max(hi+1,bed+1)):
   setb(X,y,Z,0 if y>bed else getid('dirt') if y<bed else getid('gravel') if active[i,j] else getid('grass_block'))
  if active[i,j]:
   for y in range(bed+1,Y+1):setb(X,y,Z,water0)
   if falls and .36<u[i,j]<.59:
    up=int(surf[max(0,i-1):i+2,max(0,j-1):j+2].max())
    for y in range(Y+1,up+1):setb(X,y,Z,waterfall)
    if up==Y:setb(X,Y,Z,flow(1 if u[i,j]<.45 else 2))
   if names[top[Z,X]]=='dirt_path' and name.startswith('elf') and hh[Z,X]<=Y+3:setb(X,Y+3,Z,getid('dark_oak_planks'))
 bounds[name]=dict(xz=controls,levels=levels,widths=[round(2*q,1) for q in radii],water_columns=int(active.sum()))
 return x,z,active|bank
def main():
 channel('elf_trunk',[(1404,3198),(1398,3214),(1391,3234),(1388,3252)],[6,7,7,4],[67,67,66,66])
 x,z,w=channel('elf_west',[(1391,3234),(1373,3251),(1342,3262),(1320,3279),(1280,3294),(1253,3320),(1260,3349),(1248,3372),(1218,3397),(1196,3436),(1208,3467),(1234,3494),(1255,3525),(1248,3559)],[4,5,5,5,6,5,4,5,6,5,5,4,4,3],[66,66,66,66,66,65,65,65,65,64,64,64,63,63])
 # Remove whole tree skeletons rooted in a newly carved bank, with their crowns apportioned by trunk proximity.
 from fieldqa05 import grid
 box=(int(x.min())-24,int(z.min())-24,int(x.max())+24,int(z.max())+24)
 v=grid(OUT,box,60,130);zz,xx=np.mgrid[box[1]:box[3]+1,box[0]:box[2]+1];roots=np.zeros(xx.shape,bool);ground=g[zz,xx];iy=np.clip(ground+1-60,0,70);iz,ix=np.indices(xx.shape);roots=logs[v[iy,iz,ix]];rm=np.zeros_like(roots);rm[24:-24,24:-24]=w
 if roots.any():
  dist,ind=nd.distance_transform_edt(~roots,return_indices=True);owned=rm[tuple(ind)]&(dist<16)
  for iy,iz,ix in zip(*np.where((logs[v]|leaves[v])&owned[None]&(np.arange(60,131)[:,None,None]>ground))):
   X,Y,Z=int(xx[iz,ix]),iy+60,int(zz[iz,ix]);row=ops[X//16,Z//16];row.setdefault((X%16,Y+64,Z%16),0)
 for name,pts,ys in [('akala_high',[(3420,5009),(3433,5004),(3438,4996),(3443,4987),(3450,4979)],[85,85,82,77,77]),('akala_mid',[(3455,4933),(3442,4933),(3434,4928),(3426,4923),(3415,4917)],[77,77,74,69,69]),('akala_low',[(3380,4898),(3383,4890),(3385,4884),(3388,4879),(3393,4871)],[69,69,66,62,62])]:
  channel(name,pts,[3.5,4.2,3.3,4,5.2],ys,True)
 # Compact quay from the retained boat endpoint onto W05's western shore.
 for x in range(3835,3845):
  for z in range(4483,4489):
   setb(x,63,z,getid('dark_oak_planks'))
 for x in range(3843,3857):
  for z in range(4483,4488):
   ground=int(G[z+192,x+512]);y=63+min((x-3843)//5,2);setb(x,y,z,getid('dark_oak_planks') if ground<y else getid('dirt_path'))
   for q in range(y+1,max(y+4,ground+2)):setb(x,q,z,0)
 for x in [3836,3843]:
  for z in [4484,4488]:
   for y in range(int(G[z+192,x+512])+1,63):setb(x,y,z,getid('spruce_log'))
 # Volcanic roads use fitted polished andesite with narrow groups of worn tuff masonry.
 sl=np.s_[180:2050,180:1980];a=arrgrade[sl];zz,xx=np.where((a==getid('andesite'))|(a==getid('stone')));vp=Counter()
 for z,x in zip(zz+180,xx+180):
  y=int(arr('ground')[z,x]) if False else int(g[z,x]);n='tuff_bricks' if np.sin(x/57+z/36)+.45*np.cos(z/72)>.91 else 'polished_andesite';setb(x,y,z,getid(n));vp[n]+=1
 save(WORK/'hydrology.json',dict(channels=bounds,volcano=dict(vp)))
 commit(ops)
def commit(ops):
 by=defaultdict(list)
 for cx,cz in ops:by[cx//32,cz//32].append((cx,cz))
 for (rx,rz),chunks in by.items():
  path=OUT/REG/f'r.{rx}.{rz}.mca';dat=path.read_bytes();out=bytearray(dat[:8192])
  for i in range(1024):
   rec=payload(dat,i)
   if rec is None:continue
   cx=rx*32+i%32;cz=rz*32+i//32
   if (cx,cz) in ops:
    rt=parse(zlib.decompress(rec));v,_=volumes(rt);old=v.copy()
    for (a,y,c),k in ops[cx,cz].items():v[y,c,a]=k
    for sec in rt['sections'][1][1]:
     s=(sec['Y'][1]+4)*16
     if np.any(old[s:s+16]!=v[s:s+16]):sec['block_states']=(10,local(v[s:s+16],states))
    ticks=rt['fluid_ticks'][1][1];existing={(e['x'][1],e['y'][1],e['z'][1]) for e in ticks}
    for (a,y,c),k in ops[cx,cz].items():
     pos=(cx*16+a,y-64,cz*16+c)
     if k in wetids and k!=water0 and pos not in existing:ticks.append({'i':(8,'minecraft:water'),'x':(3,pos[0]),'y':(3,pos[1]),'z':(3,pos[2]),'t':(3,5),'p':(3,0)})
    rt['Heightmaps'][1]['WORLD_SURFACE']=(12,packed(384-np.argmax((v!=0)[::-1],axis=0),9));rec=zlib.compress(serialize(rt),4)
   n=(len(rec)+4100)//4096;struct.pack_into('>I',out,i*4,len(out)//4096*256+n);out.extend(struct.pack('>IB',len(rec)+1,2)+rec+bytes(n*4096-len(rec)-5))
  temp=path.with_suffix('.part');temp.write_bytes(out);temp.replace(path)
if __name__=='__main__':main()


