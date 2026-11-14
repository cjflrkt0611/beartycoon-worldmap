from common import *
from concurrent.futures import ProcessPoolExecutor
import time,collections
NATURAL={'stone','dirt','grass_block','coarse_dirt','rooted_dirt','podzol','sand','sandstone','red_sand','red_sandstone','gravel','mud','clay','snow_block','packed_ice','blue_ice','ice','tuff','andesite','diorite','granite','basalt','smooth_basalt','blackstone','deepslate','moss_block','dirt_path','terracotta','obsidian','magma_block'}
def audit(code):
 rel,w,h=SOURCES[code];path=ROOT/rel;out=D/'Editing/Sources'/code;out.mkdir(parents=True,exist_ok=True)
 if (out/'audit.json').exists():return json.loads((out/'audit.json').read_text(encoding='utf8'))
 v=np.lib.format.open_memmap(out/'voxels.npy',mode='w+',dtype=np.uint16,shape=(h,w,384))
 surf=np.full((h,w),-64,np.int16);ground=surf.copy();fluid=surf.copy();topid=np.zeros((h,w),np.uint16);biomes=np.zeros((h//4,w//4),np.uint16)
 pal=[state('air')];lookup={key(pal[0]):0};bpal=[];bl={};dv=collections.Counter();counts=collections.Counter();entities=[];ticks=[];nc=0
 for rn,i,r in chunks(path):
  cx,cz=r['xPos'][1],r['zPos'][1];ox,oz=SOURCE_OFFSETS.get(code,(0,0));x,z=cx*16-ox,cz*16-oz
  if x>=w or z>=h or x<0 or z<0:continue
  block=np.zeros((384,16,16),np.uint16)
  for s in r['sections'][1][1]:
   sy=s['Y'][1]
   if not -4<=sy<20:continue
   bs=s.get('block_states')
   if bs:
    idx=[]
    for p in bs[1]['palette'][1][1]:
     k=key(p)
     if k not in lookup:lookup[k]=len(pal);pal.append(p)
     idx.append(lookup[k])
    arr=np.asarray(idx,np.uint16)[decode(bs[1])].reshape(16,16,16);block[(sy+4)*16:(sy+5)*16]=arr
   if sy==4 and 'biomes' in s:
    b=s['biomes'][1];idx=[]
    for bname in b['palette'][1][1]:
     if bname not in bl:bl[bname]=len(bpal);bpal.append(bname)
     idx.append(bl[bname])
    biomes[z//4:z//4+4,x//4:x//4+4]=np.asarray(idx,np.uint16)[decode(b,64,1)].reshape(4,4,4)[0]
  v[z:z+16,x:x+16]=block.transpose(1,2,0)
  names=[p['Name'][1].split(':')[-1] for p in pal]
  natural=np.array([n in NATURAL or n.endswith('_terracotta') for n in names]);wet=np.array([n in ['water','lava'] for n in names]);nonair=np.array([n not in ['air','cave_air','void_air'] for n in names])
  for target,mask in [(surf,nonair[block]),(ground,natural[block]),(fluid,wet[block])]:target[z:z+16,x:x+16]=319-np.argmax(mask[::-1],axis=0);target[z:z+16,x:x+16][~mask.any(axis=0)]=-64
  yy=surf[z:z+16,x:x+16]+64;zz,xx=np.mgrid[:16,:16];topid[z:z+16,x:x+16]=block[yy,zz,xx]
  unique,cnt=np.unique(block,return_counts=True)
  for k,n in zip(unique,cnt):counts[names[k]]+=int(n)
  entities.extend(r.get('block_entities',(9,(10,[])))[1][1]);ticks.extend(r.get('fluid_ticks',(9,(10,[])))[1][1]);dv[r['DataVersion'][1]]+=1;nc+=1
  if nc%2048==0:print(code,nc,flush=True)
 v.flush();np.savez_compressed(out/'surface.npz',height=surf,ground=ground,fluid=fluid,topid=topid,biome=biomes)
 savejson(out/'palette.json',[plain(p) for p in pal]);savejson(out/'biomes.json',bpal)
 (out/'entities.nbt').write_bytes(serialize({'block_entities':(9,(10,entities)),'fluid_ticks':(9,(10,ticks))}))
 level=plain(parse(gzip.decompress((path/'level.dat').read_bytes())))
 summary={'code':code,'source':rel,'canvas_xz':[w,h],'chunks':nc,'chunk_versions':dict(dv),'level':level,'ground_y':[int(ground.min()),int(ground.max())],'top_y':[int(surf.min()),int(surf.max())],'fluid_y':[int(fluid[fluid>-64].min()),int(fluid.max())] if (fluid>-64).any() else None,'block_counts':dict(counts),'block_entities':len(entities),'fluid_ticks':len(ticks),'palette_states':len(pal),'source_region_sha256':{p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (path/'dimensions/minecraft/overworld/region').glob('*.mca')}}
 savejson(out/'audit.json',summary);print('DONE',code,nc,flush=True);return summary
def main():
 with ProcessPoolExecutor(max_workers=3) as pool:results=list(pool.map(audit,SOURCES))
 wp=[]
 for p in ROOT.rglob('*.world'):
  if D in p.parents:continue
  try:b=gzip.decompress(p.read_bytes());status='gzip complete; Java serialization '+b[:4].hex()
  except Exception as ex:status='DAMAGED: '+str(ex)
  wp.append({'path':str(p.relative_to(ROOT)),'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'status':status})
 savejson(D/'QA/input_editors.json',wp)
 savejson(D/'QA/input_audit.json',results)
 print('ALL SOURCES READ',flush=True)
if __name__=='__main__':main()
