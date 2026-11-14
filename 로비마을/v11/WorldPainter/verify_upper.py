from pathlib import Path
import numpy as np,sys,zlib,json
from PIL import Image
D=Path(__file__).resolve().parent
exec((D/'validate_export.py').read_text().split('height=np.load')[0])
h=np.load(D/'terrain_data.npz')['height'].astype(int);upper=np.array(Image.open(D/'upper_measurement_mask.png'))>0;regions={};bad=[];checked=0
# Every upper ground column: verify the source ground block and absence of a solid roof.
allowed_ground={'minecraft:grass_block','minecraft:dirt','minecraft:stone','minecraft:andesite','minecraft:gravel','minecraft:dirt_path','minecraft:coarse_dirt','minecraft:podzol','minecraft:rooted_dirt'}
allowed_above={'minecraft:air','minecraft:cave_air','minecraft:short_grass','minecraft:tall_grass','minecraft:fern','minecraft:large_fern','minecraft:dandelion','minecraft:poppy','minecraft:oak_log','minecraft:birch_log','minecraft:oak_leaves','minecraft:birch_leaves','minecraft:azalea_leaves','minecraft:flowering_azalea_leaves','minecraft:grass'}
allowed_above.update('minecraft:'+n for n in ['peony','lilac','rose_bush','sunflower','blue_orchid','allium','azure_bluet','oxeye_daisy','cornflower','lily_of_the_valley','red_tulip','orange_tulip','white_tulip','pink_tulip','dead_bush','moss_carpet'])
for cz in range(112):
 for cx in range(128):
  z0,x0=cz*16,cx*16;mask=upper[z0:z0+16,x0:x0+16]
  if not mask.any():continue
  rx,rz=cx//32,cz//32
  if (rx,rz) not in regions:regions[rx,rz]=(folder/'dimensions/minecraft/overworld/region'/f'r.{rx}.{rz}.mca').read_bytes()
  raw=regions[rx,rz];i=cx%32+(cz%32)*32;off=int.from_bytes(raw[i*4:i*4+4],'big')>>8;p=off*4096;n=int.from_bytes(raw[p:p+4],'big');chunk=parse(zlib.decompress(raw[p+5:p+4+n]));zz,xx=np.where(mask)
  for lz,lx in zip(zz.tolist(),xx.tolist()):
   x,z=x0+lx,z0+lz;y=int(h[z,x]);ground=block(chunk,x,y,z);above=block(chunk,x,y+1,z);checked+=1
   if ground not in allowed_ground or (above not in allowed_above and not any(k in above for k in ['flower','sapling','mushroom'])):
    if len(bad)<50:bad.append([x,y,z,ground,above])
report={'upper_columns_checked':checked,'issues_first_50':bad,'all_checks_pass':not bad,'interpretation':'Every upper source ground column verified in stored game blocks; plants and tree trunks above allowed; no client playtest'}
(D/'upper_block_validation.json').write_text(json.dumps(report,indent=2));print(report);assert not bad
