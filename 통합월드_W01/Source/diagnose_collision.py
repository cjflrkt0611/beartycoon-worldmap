from common import *
from collections import Counter
from functools import lru_cache
import re
E=D/'Editing';Q=D/'QA';REG=D/'Minecraft/BearTycoon_W01_6000/dimensions/minecraft/overworld/region'
pal=json.loads((E/'palette.json').read_text());look={json.dumps(p,sort_keys=True,separators=(',',':')):i for i,p in enumerate(pal)}
@lru_cache(16)
def reg(rx,rz):return (REG/f'r.{rx}.{rz}.mca').read_bytes()
@lru_cache(64)
def volume(cx,cz):
 raw=reg(cx//32,cz//32);i=cx%32+32*(cz%32);off=int.from_bytes(raw[i*4:i*4+4],'big')>>8;pos=off*4096;n=int.from_bytes(raw[pos:pos+4],'big');r=parse(zlib.decompress(raw[pos+5:pos+4+n]));v=np.zeros((384,16,16),np.uint16)
 for s in r['sections'][1][1]:
  bs=s['block_states'][1];sy=s['Y'][1]+4;lut=np.asarray([look[key(p)] for p in bs['palette'][1][1]],np.uint16);v[sy*16:(sy+1)*16]=lut[decode(bs)].reshape(16,16,16)
 return v
if __name__=='__main__':
 rows=(Q/'collision_samples.csv').read_text().splitlines();labels=json.loads((Q/'collision_sample_labels.json').read_text(encoding='utf8'));lookup=dict(zip(rows,labels));errs=re.findall(r'COLLISION_ERROR (.*?) feet=(.*)',(Q/'engine_26_2.log').read_text());c=Counter();shown=Counter()
 for row,feet in errs:
  name=lookup[row];c[name]+=1
  if shown[name]>=2:continue
  shown[name]+=1;x,z,y=map(float,row.split(','));x,z,y=int(x),int(z),int(y);v=volume(x//16,z//16)[:,z%16,x%16]
  print(name,row,feet,[(yy,pal[v[yy+64]]) for yy in range(y-3,y+5)])
 print(c)
