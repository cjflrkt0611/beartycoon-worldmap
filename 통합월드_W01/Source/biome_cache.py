from common import *
from concurrent.futures import ProcessPoolExecutor
def one(code):
 rel,w,h=SOURCES[code];out=D/'Editing/Sources'/code
 v=np.lib.format.open_memmap(out/'biome_volume.npy',mode='w+',dtype=np.uint16,shape=(h//4,w//4,96));pal=json.loads((out/'biomes.json').read_text());look={p:i for i,p in enumerate(pal)}
 for rn,i,r in chunks(ROOT/rel):
  ox,oz=SOURCE_OFFSETS.get(code,(0,0));x,z=r['xPos'][1]*4-ox//4,r['zPos'][1]*4-oz//4
  if x>=w//4 or z>=h//4 or x<0 or z<0:continue
  for s in r['sections'][1][1]:
   sy=s['Y'][1]
   if not -4<=sy<20 or 'biomes' not in s:continue
   bs=s['biomes'][1];idx=[]
   for p in bs['palette'][1][1]:
    if p not in look:look[p]=len(pal);pal.append(p)
    idx.append(look[p])
   v[z:z+4,x:x+4,(sy+4)*4:(sy+5)*4]=np.asarray(idx,np.uint16)[decode(bs,64,1)].reshape(4,4,4).transpose(1,2,0)
 v.flush();savejson(out/'biomes.json',pal);print('BIOME',code,flush=True)
if __name__=='__main__':
 with ProcessPoolExecutor(max_workers=3) as p:list(p.map(one,SOURCES))
