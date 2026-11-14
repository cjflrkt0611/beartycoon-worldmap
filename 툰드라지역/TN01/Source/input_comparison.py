"""Source-side evidence for ground continuity, stored version IDs and editor limitations."""
from pathlib import Path
import gzip
import numpy as np
from PIL import Image
from audit import ROOT,QA,getchunk,decode,column,save
from collections import Counter
def main():
 b=next(ROOT.glob('바람*/**/WorldPainter'));f=next(b.glob('*.world'));result={}
 try:
  with gzip.open(f) as stream:
   while stream.read(1048576):pass
  status='complete'
 except (EOFError,OSError) as e:status=str(e)
 with Image.open(b/'WP_saved_height_readback.png') as img:old=np.asarray(img,dtype=float)/257
 h=np.load(b/'terrain_data.npz')['height']
 result['B3']={'wp_gzip_status':status,'historical_height_readback_vs_array_mismatches':int(np.count_nonzero(old!=h)),'runtime_matches_current_wp':'unknown'}
 for region,label in [('사막','E5'),('바다','F6')]:
  w=next(ROOT.glob(region+'*/**/level.dat')).parent
  result[label]={'runtime_ground_samples':[column(w,x,z) for x,z in [(256,256),(512,512),(900,900)]],'wp_probe_log':'wp_E5.log' if label=='E5' else 'wp_originals.log'}
 save('input_comparison.json',result)
 w=next(ROOT.glob('황혼*/**/level.dat')).parent;counts=Counter();ys=[];paths=[]
 for cx in range(96):
  c=getchunk(w,cx,0);surf=[None]*16
  for s in sorted(c['sections'][1][1],key=lambda v:-v['Y'][1]):
   names,idx=decode(s['block_states'][1],'block_states')
   for lx in range(16):
    if surf[lx] is not None:continue
    for j in range(15,-1,-1):
     name=names[idx[j,0,lx]]
     if name in ('stone','andesite','dirt_path','coarse_dirt','gravel','grass_block','podzol','dirt','snow_block'):
      surf[lx]=(s['Y'][1]*16+j,name);break
  for i,(y,name) in enumerate(surf):
   counts[name]+=1;ys.append(y)
   if name=='dirt_path':paths.append(cx*16+i)
 save('T08_north_edge.json',{'surface_filter_range_y':[min(ys),max(ys)],'material_counts':dict(counts),'dirt_path_at_z0_x':paths})
if __name__=='__main__':main()

