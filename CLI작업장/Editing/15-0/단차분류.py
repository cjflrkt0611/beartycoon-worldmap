import sys, numpy as np, collections, runpy
sys.argv=['x','plan']; g=runpy.run_path('CLI작업장/Source/15-0_늪테두리.py')
sys.path.insert(0,'CLI작업장/Source'); import b31_io as io, b94_lib as L
from pathlib import Path
BK=Path('CLI작업장/백업/15-0/늪_전/region'); ACT=np.pad(g['ACT'],64); x0,z0=g['x0']-64,g['z0']-64
c=collections.Counter()
for tz in range(3900,5300,256):
  for tx in range(1100,2400,256):
    V,(X0,Z0)=L.read_box(tx,tz,min(tx+255,2399),min(tz+255,5299));B,_=L.read_box(tx,tz,min(tx+255,2399),min(tz+255,5299),base=BK);N=io.REG.names
    col=(V!=B).any(0)
    if not col.any(): continue
    s=np.array([not(n in('air','cave_air') or n in('short_grass','tall_grass','fern','large_fern','bush','lily_pad','leaf_litter','wildflowers','sugar_cane') or n.endswith(('_leaves','_log','tulip'))) for n in N])
    for nm,A in (('후',V),('전',B)):
      t=(A.shape[0]-1-np.argmax(s[A][::-1],0)).astype(int)
      a=ACT[Z0-z0:Z0-z0+t.shape[0], X0-x0:X0-x0+t.shape[1]]
      for ax in (0,1):
        dd=np.abs(np.diff(t,axis=ax))
        if ax==0: k=np.maximum(a[1:,:],a[:-1,:]); cc=col[1:,:]|col[:-1,:]
        else: k=np.maximum(a[:,1:],a[:,:-1]); cc=col[:,1:]|col[:,:-1]
        for v in range(6): c[f'{nm}_act{v}_3이상']+=int(((dd>=3)&cc&(k==v)).sum())
print(sorted(c.items()))
