"""Small one-block summit adjustments to retain the97/2/1target after mask changes."""
from pathlib import Path
import numpy as np,io,json,zipfile
from scipy.ndimage import distance_transform_edt
from PIL import Image
D=Path(__file__).resolve().parent;a=dict(np.load(D/'terrain_data.npz'));h=a['height'];u=a['upper'];N=len(h);tree=np.zeros_like(u)
for x,z,by,th,r in np.load(D/'tree_positions.npy'):tree[z,x]=1
safe=u&~a['reserve']&~a['road']&(distance_transform_edt(~tree)>7)
inside=safe.copy();inside[1:]&=u[:-1];inside[:-1]&=u[1:];inside[:,1:]&=u[:,:-1];inside[:,:-1]&=u[:,1:];inside[[0,-1]]=False;inside[:,[0,-1]]=False
v=np.r_[abs(np.diff(h,axis=0))[u[1:]&u[:-1]],abs(np.diff(h,axis=1))[u[:,1:]&u[:,:-1]]];counts=np.array([(v==k).sum()for k in[1,2,3]],float)
target=np.array([.97,.02,.01]);rng=np.random.default_rng(291029);coords=np.argwhere(inside);rng.shuffle(coords);edits=[]
def error(c):return float(np.abs(c/c.sum()-target).sum())
for z,x in coords:
 if error(counts)<.00035:break
 old=int(h[z,x]);near=np.array([h[z-1,x],h[z+1,x],h[z,x-1],h[z,x+1]],int);od=abs(near-old);oc=np.array([(od==k).sum()for k in[1,2,3]],float);best=None
 for shift in[-1,1]:
  nd=abs(near-(old+shift))
  if nd.max()>3:continue
  nc=np.array([(nd==k).sum()for k in[1,2,3]],float);new=counts-oc+nc;score=error(new)
  if score<error(counts)-1e-9 and (best is None or score<best[0]):best=(score,shift,new)
 if best is not None:
  h[z,x]=old+best[1];counts=best[2];edits.append([int(x),int(z),old,int(h[z,x])])
assert error(counts)<.0005,counts/counts.sum();a['height']=h
b=io.BytesIO();np.savez_compressed(b,**a);data=b.getvalue();assert zipfile.ZipFile(io.BytesIO(data)).testzip()is None;temp=D/'terrain_data.tmp.npz';temp.write_bytes(data);assert temp.read_bytes()==data;temp.replace(D/'terrain_data.npz');p=D/'heightmap_16bit.tmp.png';Image.fromarray((h*257).astype('uint16')).save(p);Image.open(p).load();p.replace(D/'heightmap_16bit.png')
report={'purpose':'Retain97/2/1summit-step ratio after excluding newly cut entrances','changed_columns':len(edits),'maximum_height_adjustment':1 if edits else 0,'step_percent':(counts/counts.sum()*100).tolist(),'edits':edits};(D/'summit_step_adjustment.json').write_text(json.dumps(report,indent=2));print('Summit one-block adjustments',len(edits),'ratio',report['step_percent'])
