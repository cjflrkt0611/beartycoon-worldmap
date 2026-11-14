from pathlib import Path
import sys,zlib,json,numpy as np
from PIL import Image
D=Path(__file__).resolve().parent
exec((D/'validate_export.py').read_text().split('height=np.load')[0])
world=folder;h=np.load(D/'terrain_data.npz')['height'];t=np.asarray(Image.open(D/'terrain_classes.png'));samples=np.load(D/'route_samples.npz');cache={};regions={};bad=[];checked=0;counts={}
def get(cx,cz):
 key=(cx,cz)
 if key not in cache:
  rx,rz=cx//32,cz//32
  if (rx,rz) not in regions:regions[rx,rz]=(world/'dimensions/minecraft/overworld/region'/f'r.{rx}.{rz}.mca').read_bytes()
  raw=regions[rx,rz];i=(cx%32)+(cz%32)*32;off=int.from_bytes(raw[i*4:i*4+4],'big')>>8;assert off;pos=off*4096;n=int.from_bytes(raw[pos:pos+4],'big');cache[key]=parse(zlib.decompress(raw[pos+5:pos+4+n]))
 return cache[key]
for name in ['west_foothill','northeast_foothill']:
 path=samples[name+'_path'];tan=samples[name+'_tangent'];sectioncounts=[]
 for j in range(10,len(path)-10,16):
  px,pz=np.rint(path[j]).astype(int);axis=(0,1) if abs(tan[j,0])>=abs(tan[j,1]) else (1,0);n=0
  for k in range(-7,8):
   xx,zz=px+k*axis[0],pz+k*axis[1];c=get(xx//16,zz//16);yy=int(h[zz,xx]);b=block(c,xx,yy,zz)
   if b=='minecraft:dirt_path':n+=1
   if t[zz,xx]==3:
    checked+=1
    if b!='minecraft:dirt_path' or block(c,xx,yy+1,zz)!='minecraft:air':bad.append([int(xx),int(yy),int(zz),b])
  sectioncounts.append(n)
 counts[name]={'saved_cross_sections':len(sectioncounts),'min':min(sectioncounts),'max':max(sectioncounts),'outside_6_9':sum(not 6<=n<=9 for n in sectioncounts)}
result={'dirt_path_blocks_checked':checked,'mismatches':bad,'width_checks_from_game_blocks':counts,'all_checks_pass':not bad and all(v['outside_6_9']==0 for v in counts.values())}
(D/'path_block_validation.json').write_text(json.dumps(result,indent=2));print(result);assert result['all_checks_pass']
