from pathlib import Path
import numpy as np,json,shutil
from PIL import Image
from scipy.ndimage import zoom,gaussian_filter,distance_transform_edt
from scipy.optimize import differential_evolution
D=Path(__file__).resolve().parent;R=D.parent.parent;B=R/'v10/WorldPainter';V8=R/'v8/WorldPainter'
for n in ['terrain_classes.png','water_levels.png','exterior_mask.png','outside_flat_mask.png','forest_mask.png','route_samples.npz','upper_measurement_mask.png','validate_export.py','verify_paths.py','verify_upper.py']:shutil.copy2(B/n,D/n)
old=np.load(B/'terrain_data.npz')['height'].astype(int);base=np.load(V8/'terrain_data.npz')['height'].astype(int);water=np.array(Image.open(D/'water_levels.png'));upper=np.array(Image.open(D/'upper_measurement_mask.png'))>0;tc=np.array(Image.open(D/'terrain_classes.png'));ext=np.array(Image.open(D/'exterior_mask.png'))>0
H,W=base.shape;indices=np.flatnonzero(upper);M=len(indices);lookup=np.full(H*W,-1,np.int32);lookup[indices]=np.arange(M,dtype=np.int32);grid=lookup.reshape(H,W)
a=np.r_[grid[:-1][upper[:-1]&upper[1:]],grid[:,:-1][upper[:,:-1]&upper[:,1:]]];b=np.r_[grid[1:][upper[:-1]&upper[1:]],grid[:,1:][upper[:,:-1]&upper[:,1:]]]
safe=(distance_transform_edt(upper)>12).ravel()[indices];source=base.ravel()[indices];rng=np.random.default_rng(2797)
def field(scale):
 s=(int(np.ceil(H/scale))+2,int(np.ceil(W/scale))+2);v=zoom(rng.normal(size=s),(H/s[0],W/s[1]),order=3)[:H,:W];v=gaussian_filter(v,1);v=(v-v.mean())/v.std();return v.ravel()[indices]
f=[field(24) for _ in range(2)];phase=np.rint(field(64)*.6).astype(int);q=[phase+k*np.rint((source-phase)/k).astype(int) for k in [2,3]]
def model(p):
 v=source.copy()
 for i in range(2):v=np.where(safe&(f[i]<p[i]),q[i],v)
 # Limit the measured upper ground to 1, 2 and 3 block risers.
 for _ in range(24):
  diff=v[a]-v[b];bad=abs(diff)>3
  if not bad.any():break
  aa=a[bad];bb=b[bad];high=np.where(diff[bad]>0,aa,bb);low=np.where(diff[bad]>0,bb,aa);np.minimum.at(v,high,v[low]+3)
 return v

def stats(v):
 diff=abs(v[a]-v[b]);c=np.bincount(diff,minlength=4);nz=int(np.count_nonzero(diff));p=c[1:4]/nz*100;return c,nz,p
T=np.array([97.,2.,1.]);calls=0;best=(1e9,None,None)
def loss(p):
 global calls,best
 v=model(p);c,n,s=stats(v);value=float(np.sum((s-T)**2));calls+=1
 if value<best[0]:best=(value,p.copy(),s.copy())
 return value
res=differential_evolution(loss,[(-3.5,-.3)]*2,popsize=8,maxiter=36,tol=.0001,seed=11,polish=False,atol=.00001)
# Finite coordinates are discrete. Refine each cutoff around the best joint result.
p=best[1].copy()
for width in [.12,.035,.01]:
 for i in range(2):
  for cut in np.linspace(p[i]-width,p[i]+width,17):
   trial=p.copy();trial[i]=cut;loss(trial)
  p=best[1].copy()
v=model(best[1]);c,n,ratio=stats(v);new=old.copy();new.ravel()[indices]=v
assert max(abs(ratio-T))<.15,(ratio,T)
assert len(c)==4,c
for name,arr in [('terrain_data',new),('old_data',old)]:
 tmp=D/(name+'_atomic.npz');np.savez_compressed(tmp,height=arr,water=water);tmp.replace(D/(name+'.npz'))
shutil.copy2(B/'terrain_classes.png',D/'old_terrain_classes.png');Image.fromarray((new*257).astype('uint16')).save(D/'heightmap_16bit.png')
for n in ['update_game_chunks.py','create_world.js']:
 s=(B/n).read_text().replace('BearTycoon_A_v10','BearTycoon_A_v11').replace('v10 terrain','v11 terrain')
 if n=='create_world.js':s=s.split('Java.type("org.pepsoft.worldpainter.Configuration")')[0]
 (D/n).write_text(s)
report={'target_percent':[97,2,1],'actual_percent':ratio.tolist(),'counts':c.tolist(),'nonflat_pairs':int(sum(c[1:])),'flat_percent_all':float(c[0]/sum(c)*100),'all_pairs':int(sum(c)),'upper_columns':M,'changed_columns':int(np.sum(old!=new)),'max_height_displacement':int(np.max(abs(old-new))),'road_height_changes':int(np.sum(old[tc==3]!=new[tc==3])),'pond_height_changes':int(np.sum(old[water>0]!=new[water>0])),'exterior_height_changes':int(np.sum(old[ext]!=new[ext])),'optimization_calls':calls,'parameters':best[1].tolist(),'target_game':'26.2','source_format':'org.pepsoft.anvil.26.1','client_test':False}
(D/'terrain_qa.json').write_text(json.dumps(report,indent=2));print(report)
shutil.copytree(R/'v10/Minecraft/BearTycoon_A_v10',D.parent/'Minecraft/BearTycoon_A_v11',dirs_exist_ok=True)
