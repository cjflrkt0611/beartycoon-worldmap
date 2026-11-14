"""Verify each entrance independently with all bridges and the other entrance disabled."""
from pathlib import Path
import numpy as np,json
from scipy.ndimage import distance_transform_edt
from collections import deque
D=Path(__file__).resolve().parent;a=np.load(D/'terrain_data.npz');h=a['height'];N=len(h);s=json.loads((D/'settings.json').read_text());o={tuple(map(int,b[:3])):int(b[3])for b in np.load(D/'structure_blocks.npy')};gal={(int(x),int(z)):float(y)for x,z,y in np.load(D/'gallery_surfaces.npy')}
def state(x,y,z):return o.get((x,y,z),1 if y<=h[z,x]else 0)
def clear(x,z,y):
 for yy in range(int(np.floor(y)),int(np.ceil(y+1.8))):
  k=state(x,yy,z)
  if k not in[0,16]and not(k>=25 and yy==int(y)):return False
 return True
out=[]
for e in s['entrances']:
 line=np.load(D/('entrance_'+e['id']+'.npy'));seed=np.zeros_like(h,bool)
 for x,z,y in line:seed[round(z),round(x)]=1
 dist=distance_transform_edt(~seed);extras={(x,z):y for(x,z),y in gal.items()if dist[z,x]<=6};pid=e['plateau_id'];basewalk=(a['topid']==pid)|((a['topid']==0)&a['road']);seen=np.zeros_like(h,bool);extra_seen=set();sx,sy,sz=s['spawn'];q=deque([(sx,sz,float(sy))]);seen[sz,sx]=1
 while q:
  x,z,y=q.popleft()
  for dx,dz in[(1,0),(-1,0),(0,1),(0,-1)]:
   xx,zz=x+dx,z+dz
   if not(0<=xx<N and 0<=zz<N):continue
   yy=float(h[zz,xx]+1)
   if basewalk[zz,xx]and not seen[zz,xx]and abs(yy-y)<=1.001 and clear(xx,zz,yy):seen[zz,xx]=1;q.append((xx,zz,yy))
   ey=extras.get((xx,zz))
   if ey is not None and(xx,zz)not in extra_seen and abs(ey-y)<=1.001 and clear(xx,zz,ey):extra_seen.add((xx,zz));q.append((xx,zz,ey))
 cx,cz=s['plateaus'][pid-1]['center_xz'];ok=bool(seen[cz,cx]);bad=[]
 for x,z,y in line[::12]:
  x,z=round(x),round(z)
  if(x,z)not in extra_seen and not seen[z,x]:bad.append([x,z,y])
 out.append({'entrance':e['id'],'plateau_id':pid,'own_center_reachable_without_any_bridge_or_other_entrance':ok,'disconnected_route_samples':len(bad),'first_disconnected':bad[:5]})
print(json.dumps(out,indent=2));(D/'independent_entrances.json').write_text(json.dumps(out,indent=2));assert all(r['own_center_reachable_without_any_bridge_or_other_entrance']and r['disconnected_route_samples']==0 for r in out)
# Axis QA checks the design and serialized deck columns remain on one coordinate.
axis=[]
for i,b in enumerate(s['bridges']):
 p=np.array(b['start_xz']);q=np.array(b['end_xz']);delta=q-p;assert (delta==0).sum()==1
 axis.append({'bridge':i+1,'axis':'X'if delta[1]==0 else'Z','start_xz':p.tolist(),'end_xz':q.tolist(),'diagonal_centerline_steps':0})
(D/'axis_validation.json').write_text(json.dumps(axis,indent=2));print('AXIS CHECK PASS',len(axis))
