from pathlib import Path
import numpy as np,json
from scipy.ndimage import label,binary_dilation
from scene import P,H,volume
removed=np.load(P/'arch_erosion_cleanup.npy').tolist()if(P/'arch_erosion_cleanup.npy').exists()else []
for box in [(1720,2120,920,1340,60,210),(1020,1440,1660,2070,60,190)]:
 x0,x1,z0,z1,y0,y1=box;v=volume(box,objects=False);hh=H[z0:z1,x0:x1];Y=np.arange(y0,y1)[:,None,None];added=(v>0)&(Y>hh[None]);L,n=label(added);touch=added&binary_dilation(Y<=hh[None]);supported=set(np.unique(L[touch]));bad=[i for i in range(1,n+1)if i not in supported]
 for i in bad:
  yy,zz,xx=np.where(L==i);removed.extend(np.c_[xx+x0,yy+y0,zz+z0].tolist())
cut=np.array(removed,np.int16).reshape(-1,3);np.save(P/'arch_erosion_cleanup.npy',cut);(P/'QA/Arch_Erosion_Cleanup.json').write_text(json.dumps({'detached_tip_voxels_removed':len(cut)},indent=2));print('tips removed',len(cut))
