from pathlib import Path
import numpy as np,json
from collections import deque
D=Path(__file__).resolve().parent;a=np.load(D/'terrain_data.npz');h=a['height'];N=len(h);settings=json.loads((D/'settings.json').read_text());blocks=np.load(D/'structure_blocks.npy')
objects={tuple(map(int,b[:3])):int(b[3])for b in blocks}
deck={(int(x),int(z)):float(y)for x,z,y in np.load(D/'deck_surfaces.npy')};gal={(int(x),int(z)):float(y)for x,z,y in np.load(D/'gallery_surfaces.npy')}
def state(x,y,z):
 if not(0<=x<N and 0<=z<N):return 1
 key=(x,y,z)
 if key in objects:return objects[key]
 return 1 if y<=h[z,x]else 0
def clear(x,z,y):
 # Surface candidates at the lower road may contain a climbing stair above it.
 for by in range(int(np.floor(y)),int(np.ceil(y+1.8))):
  k=state(x,by,z)
  if k not in [0,16]and not(k>=25 and by==int(y))and not(k==21 and abs(by+.5-y)<.01):return False
 return True
basewalk=(a['topid']>0)|a['road'];seen=np.zeros_like(basewalk);extra={};extraseen=set()
for table in [deck,gal]:
 for(x,z),y in table.items():
  if state(x,int(np.ceil(y)),z)==22:continue
  if clear(x,z,y):extra.setdefault((x,z),set()).add(y)
sx,sy,sz=settings['spawn'];q=deque([(sx,sz,float(sy))]);seen[sz,sx]=1;count=0
while q:
 x,z,y=q.popleft();count+=1
 for dx,dz in [(1,0),(-1,0),(0,1),(0,-1)]:
  nx,nz=x+dx,z+dz
  if not(0<=nx<N and 0<=nz<N):continue
  by=float(h[nz,nx]+1)
  if basewalk[nz,nx]and not seen[nz,nx]and abs(by-y)<=1.001 and clear(nx,nz,by):seen[nz,nx]=1;q.append((nx,nz,by))
  for ey in extra.get((nx,nz),[]):
   key=(nx,nz,ey)
   if key not in extraseen and abs(ey-y)<=1.001:extraseen.add(key);q.append((nx,nz,ey))
results=[]
for r in settings['plateaus']:
 x,z=r['center_xz'];ok=bool(seen[z,x]);results.append({'name':r['name'],'reachable':ok});assert ok,(r['name'],'unreachable')
bad=[]
for x,z,y in np.load(D/'gallery_route.npy')[::12]:
 x,z=int(round(x)),int(round(z));near=[(gx,gz,gy)for gx,gz,gy in [(x,z,gal.get((x,z),-999))]if gy>0]
 if not near:continue
 if not any((gx,gz,gy)in extraseen or(seen[gz,gx]and h[gz,gx]+1==gy)for gx,gz,gy in near):bad.append((x,z,y))
assert not bad,('gallery route disconnected',bad[:5])
metrics={'all_plateaus_reachable':results,'visited_ground_columns':int(seen.sum()),'visited_extra_deck_gallery_nodes':len(extraseen),'gallery_route_samples_disconnected':len(bad)}
(D/'route_validation.json').write_text(json.dumps(metrics,indent=2));print(json.dumps(metrics,indent=2))
# Collision-test inputs for the actual Minecraft 26.2 block shapes.
points=[]
for name,fn in [('approach','approach_route.npy'),('gallery','gallery_route.npy')]:
 for x,z,y in np.load(D/fn)[::4]:
  ix,iz=int(round(x)),int(round(z));estimate=gal.get((ix,iz),float(h[iz,ix]+1))if name=='gallery'else float(h[iz,ix]+1)
  points.append((ix+.5,iz+.5,estimate,name))
for bi,b in enumerate(settings['bridges']):
 p=np.array(b['start_xz']);q=np.array(b['end_xz']);L=np.linalg.norm(q-p)
 for t in np.linspace(.01,.99,max(5,int(L))):
  x,z=p+(q-p)*t;ix,iz=int(round(x)),int(round(z));y=deck.get((ix,iz))
  if y is not None:points.append((ix+.5,iz+.5,y,'bridge'+str(bi+1)))
(D/'collision_samples.csv').write_text(''.join(f'{x},{z},{y},{name}\n'for x,z,y,name in points));print('collision samples',len(points))
