"""Import the supported TN01 WP fields. Default is read-only diff. Use --apply only on a working copy."""
import tempfile,sys,shutil
from pathlib import Path
import numpy as np
from PIL import Image
from wp_tool import run,W
with tempfile.TemporaryDirectory(prefix='TN01_readback_') as td:
 p=Path(td);run('read_editor.js',[W,p],p/'wp_read.log')
 arr=lambda k:np.array(Image.open(p/(k+'.png')))
 h=(arr('heightmap_16bit')//257).astype('int16');t=arr('terrain_classes');b=arr('biome_classes');ice=arr('frozen_reservoir')>0
 a=dict(np.load(W/'terrain.npz'));delta=[int(np.count_nonzero(n!=a[k])) for k,n in [('height',h),('terrain',t),('biome',b),('ice',ice)]]
 print('WP vs native terrain / material class / biome / ice differences:',delta)
 if not np.array_equal(b,np.repeat(np.repeat(b[2::4,2::4],4,0),4,1)):raise ValueError('Paint biomes on matching 4x4 cells before syncing')
 if '--apply' in sys.argv and any(delta):
  a.update(height=h,terrain=t,biome=b,ice=ice,road=t==5,slope=np.hypot(*np.gradient(h.astype(float))).astype('float16'))
  target=W/'terrain.npz';tmp=W/'ground_update.npz';np.savez_compressed(tmp,**a);tmp.replace(target)
  for png in p.glob('*.png'):shutil.copyfile(png,W/png.name)

