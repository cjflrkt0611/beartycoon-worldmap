"""Independent saved-chunk decode. Verifies geometry, not client movement or live ticks."""
import csv,json,sys,tempfile,os
from pathlib import Path
from collections import Counter,deque
import numpy as np
from terrain import D,WP,QA,W,H,SEA,BR
from audit import getchunk,decode,save
from landmarks import NAMES
from export_world import WORLD,MATERIAL,BIOMES,group_objects,palette
def main():
 a=dict(np.load(WP/'terrain.npz'));h=a['height'];g=a['terrain'];road=a['road'];lake=a['ice'];routes=dict(np.load(WP/'routes.npz'));objects=group_objects(np.load(WP/'objects.npz')['blocks'])
 names={s:i for i,s in enumerate(NAMES) if i<39 or i in (43,44,45,46,51,52,53,54,55)}
 ns={str((v['Name'][1],sorted((k,q[1]) for k,q in v.get('Properties',(10,{}))[1].items()))):i for i in range(len(NAMES)) for v in [palette(i)]}
 loc=Path(sys.argv[1]) if len(sys.argv)>1 else Path(tempfile.gettempdir())/'BearTycoon_TN01_scene.raw'
 vox=np.memmap(loc,mode='w+',dtype='uint8',shape=(256,H,W))
 top=np.zeros_like(h);walk=np.full_like(h,-100);topt=np.zeros_like(g);counts=Counter();errors=Counter();bios=Counter();xx,zz=np.meshgrid(np.arange(16),np.arange(16))
 for cz in range(H//16):
  for cx in range(W//16):
   c=getchunk(WORLD,cx,cz);s=np.s_[cz*16:cz*16+16,cx*16:cx*16+16];hh=h[s];ic=lake[s];want=MATERIAL[g[s]];v=np.zeros((384,16,16),np.uint8)
   assert (c['DataVersion'][1],c['xPos'][1],c['zPos'][1],c['Status'][1])==(4903,cx,cz,'minecraft:full')
   for sec in c['sections'][1][1]:
    sy=sec['Y'][1];st=sec['block_states'][1];p,idx=decode(st,'block_states');keys=[str((o['Name'][1],sorted((k,q[1]) for k,q in o.get('Properties',(10,{}))[1].items()))) for o in st['palette'][1][1]];tab=np.array([ns[k] for k in keys],np.uint8);v[(sy+4)*16:(sy+5)*16]=tab[idx]
    bp,bi=decode(sec['biomes'][1],'biomes');bt=np.array([BIOMES.index(name.split(':')[1]) for name in bp]);expected=a['biome'][cz*16+2:cz*16+16:4,cx*16+2:cx*16+16:4]
    errors['biome_cells']+=int(np.count_nonzero(bt[bi]!=expected[None]))
   ov=objects.get(cz*(W//16)+cx)
   if ov is not None:
    ox,oy,oz,oid=ov.T;errors['overlay_states']+=int(np.count_nonzero(v[oy+64,oz%16,ox%16]!=oid));touch=oy==hh[oz%16,ox%16];want[oz[touch]%16,ox[touch]%16]=oid[touch]
   errors['ground_surface']+=int(np.count_nonzero(v[hh+64,zz,xx]!=want)); errors['missing_ice']+=int(np.count_nonzero(~np.isin(v[SEA+64][ic],[12,13])))
   yy=np.arange(-64,320)[:,None,None]; expectedwater=ic[None]&(yy>hh)&(yy<SEA)
   errors['water_extent']+=int(np.count_nonzero((v==11)!=expectedwater))
   counts['water_sources']+=int(np.count_nonzero(v==11));counts['chunks']+=1
   surf=319-np.argmax(v[::-1]!=0,axis=0);top[s]=surf;topt[s]=v[surf+64,zz,xx];vox[:,s[0],s[1]]=v[64:320]
   deck=hh.copy();bridge=np.s_[max(0,BR[2]-5-cz*16):max(0,BR[2]+6-cz*16),max(0,BR[0]-cx*16):max(0,BR[1]+1-cx*16)]
   deck[bridge]=BR[3];sp=v[deck+64,zz,xx];safe=np.isin(sp,[5,16,19,43])&(v[deck+65,zz,xx]==0)&(v[deck+66,zz,xx]==0)
   walk[s]=np.where(safe,deck,-100)
   if np.any(surf>255):raise AssertionError('preview clipping')
 vox.flush();np.savez_compressed(QA/'surface_readback.npz',height=top,material=topt)
 # Check source block level and dry banks. Layered water in all wet columns already verified.
 shore=np.zeros_like(lake)
 for dz,dx in [(1,0),(-1,0),(0,1),(0,-1)]:shore|=np.roll(lake,(dz,dx),(0,1))
 errors['ordinary_shore_y']+=int(np.count_nonzero(shore&~lake&(h!=SEA)))
 # Unique cardinal road component; dry headroom and <=1-block step required.
 vis=np.zeros((H,W),bool);q=deque([(150,1023)]);vis[1023,150]=True
 while q:
  x,z=q.popleft();val=int(walk[z,x])
  for nx,nz in [(x-1,z),(x+1,z),(x,z-1),(x,z+1)]:
   if 0<=nx<W and 0<=nz<H and not vis[nz,nx] and walk[nz,nx]>=0 and abs(int(walk[nz,nx])-val)<=1:vis[nz,nx]=True;q.append((nx,nz))
 endpoints={};samples=set();widths={};route_fail={}
 for key,path in routes.items():
  pts=np.unique(np.rint(path[:,:2]).astype(int),axis=0);px,pz=pts.T;route_fail[key]=int(np.count_nonzero(~vis[pz,px]));errors['route_center']+=route_fail[key]
  for j in (0,-1):
   x,z=np.rint(path[j,:2]).astype(int);endpoints[key+str(j)]=[int(x),int(walk[z,x]),int(z),bool(vis[z,x])]
  for x,z in pts:
   if walk[z,x]>=0:samples.add((x+.5,z+.5,int(walk[z,x])+1))
  widths[key]=[]
  for j in range(24,len(path)-24,27):
   x,z=np.rint(path[j,:2]).astype(int);dx,dz=path[j+1,:2]-path[j-1,:2];ll=np.hypot(dx,dz);w=0
   for offset in range(-12,13):
    xx0=int(round(x-offset*dz/ll));zz0=int(round(z+offset*dx/ll))
    if 0<=xx0<W and 0<=zz0<H and road[zz0,xx0] and walk[zz0,xx0]>=0:w+=1
   widths[key].append(w)
 for x in range(BR[0],BR[1]+1):
  for z in range(BR[2]-5,BR[2]+6):
   errors['bridge_deck']+=int(not vis[z,x] or walk[z,x]!=BR[3]);samples.add((x+.5,z+.5,BR[3]+1))
 with (QA/'collision_samples.csv').open('w',newline='') as f:csv.writer(f).writerows(sorted(samples))
 report={'errors':dict(errors),'measurements':dict(counts),'min_max_ground_y':[int(h.min()),int(h.max())],'max_built_y':int(top.max()),'ice_columns':int(lake.sum()),'shore_columns':int((shore&~lake).sum()),'road_connected_columns':int(vis.sum()),'centerline_failures':route_fail,'endpoints_xyz_surfaceY':endpoints,'route_width_perpendicular_sample_including_intersections':{k:[min(v),max(v)] for k,v in widths.items()},'collision_samples':len(samples),'n_biome_cells':W*H*384//64,'client_playtest':False}
 save('world_checks.json',report);print(json.dumps(report));assert not any(errors.values()),errors
if __name__=='__main__':main()

