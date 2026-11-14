from pathlib import Path
import numpy as np,json
from scene import P,H,Q,volume
q=Q.copy();report=json.loads((P/'QA/Feature_Validation.json').read_text());bad=set((v[0],v[2])for v in report['invalid_cacti']);changes=[]
for X,Z in sorted(bad):
 rows=np.where((q[:,0]==X)&(q[:,2]==Z)&(q[:,3]==10))[0];found=None
 for rad in range(1,120):
  for dz in range(-rad,rad+1):
   for dx in range(-rad,rad+1):
    if max(abs(dx),abs(dz))!=rad:continue
    xx,zz=X+dx,Z+dz;by=int(H[zz,xx])
    if np.ptp(H[zz-1:zz+2,xx-1:xx+2]):continue
    v=volume((xx-1,xx+2,zz-1,zz+2,by,by+len(rows)+2))
    if v[0,1,1]==2 and not np.any(v[1:]):found=(xx,zz,by);break
   if found:break
  if found:break
 assert found
 xx,zz,by=found
 for i,j in enumerate(rows):q[j,:3]=[xx,by+i+1,zz]
 changes.append({'old_xz':[X,Z],'new_xz':[xx,zz]})
np.save(P/'structure_blocks.npy',q);(P/'QA/Cactus_Clearance_Adjustments.json').write_text(json.dumps(changes,indent=2));print(changes)
