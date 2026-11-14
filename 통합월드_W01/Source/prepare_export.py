from common import *
from design import forward
from scipy.ndimage import distance_transform_edt
import copy
def main():
 e=D/'Editing';trs=json.loads((e/'transforms.json').read_text(encoding='utf8'));pal=[state('air')];look={key(pal[0]):0};maps={};bpal=json.loads((e/'biomes.json').read_text());bl={p:i for i,p in enumerate(bpal)};biomaps={}
 def add(p):
  k=key(p)
  if k not in look:look[k]=len(pal);pal.append(p)
  return look[k]
 dirs=['north','east','south','west']
 for t in trs:
  sp=[unplain(p) for p in json.loads((e/f'Sources/{t["code"]}/palette.json').read_text(encoding='utf8'))];mp=[]
  for p in sp:
   p=copy.deepcopy(p)
   # Vanilla 1.20.3 renamed the old grass state. Preserve its meaning in native 26.2 chunks.
   if p['Name'][1]=='minecraft:grass':p['Name']=(8,'minecraft:short_grass')
   props=p.get('Properties',(10,{}))[1]
   if 'facing' in props and props['facing'][1] in dirs:props['facing']=(8,dirs[(dirs.index(props['facing'][1])+t['rot'])%4])
   if 'axis' in props and t['rot']%2 and props['axis'][1] in ['x','z']:props['axis']=(8,'z' if props['axis'][1]=='x' else 'x')
   if 'rotation' in props:props['rotation']=(8,str((int(props['rotation'][1])+4*t['rot'])%16))
   old={d:props[d] for d in dirs if d in props}
   for d,v in old.items():props[dirs[(dirs.index(d)+t['rot'])%4]]=v
   mp.append(add(p))
  maps[str(t['id'])]=mp;bm=[]
  for b in json.loads((e/f'Sources/{t["code"]}/biomes.json').read_text()):
   if b not in bl:bl[b]=len(bpal);bpal.append(b)
   bm.append(bl[b])
  biomaps[str(t['id'])]=bm
 objmap=[add(unplain(p)) for p in json.loads((e/'object_palette.json').read_text())]
 names={}
 for n in ['stone','deepslate','bedrock','dirt','grass_block','sand','sandstone','gravel','podzol','mud','snow_block','basalt','terracotta','dirt_path','water','oak_log','oak_leaves','spruce_log','spruce_leaves','birch_log','birch_leaves','short_grass','fern','sugar_cane','dead_bush','dark_oak_planks','dark_oak_log','cobblestone','stone_bricks']:
  props={}
  if n.endswith('_log'):props['axis']='y'
  if n.endswith('_leaves'):props.update(distance='1',persistent='true',waterlogged='false')
  if n in ['grass_block','podzol']:props['snowy']='false'
  if n=='water':props['level']='0'
  if n=='sugar_cane':props['age']='0'
  names[n]=add(state(n,**props))
 owner=np.load(e/'owner.npy',mmap_mode='r');h=np.load(e/'height.npy',mmap_mode='r');forest=np.load(e/'forest.npy');bi=np.load(e/'biome.npy');mat=np.load(e/'material.npy');water=np.load(e/'water.npy',mmap_mode='r');road=np.load(e/'road.npy',mmap_mode='r')
 dist,ix=distance_transform_edt(owner==0,return_indices=True);nearest=owner[ix[0],ix[1]];nearbi=bi[ix[0],ix[1]];z,x=np.ogrid[:6000,:6000];var=50*np.sin(x/143+z/211)+35*np.sin(x/87-z/151)
 transition=(owner==0)&(dist<280+var)&np.isin(nearest,[2,3,4]);bi[transition]=nearbi[transition]
 snow=np.array(['snow' in b or 'frozen' in b for b in bpal])[nearbi]
 mat[(owner==0)&snow&(nearest==4)&(dist<135+var)&(h>90+12*np.sin(x/193+z/173))]=6
 # Connected young forest and deadwood recovery outside ash; denser woodland near C/T.
 forest[transition&(road<-32000)&(water<h)&(mat!=6)]=True
 np.save(e/'biome.npy',bi);np.save(e/'material.npy',mat);np.save(e/'forest.npy',forest)
 del dist,ix,nearest,nearbi,snow,transition,var
 rng=np.random.default_rng(20261104);trees=[]
 for z in range(14,5990,13):
  for x in range(14,5990,13):
   xx=x+int(rng.integers(-5,6));zz=z+int(rng.integers(-5,6))
   if owner[zz,xx] or not forest[zz,xx] or rng.random()>.60 or road[zz,xx]>-32000 or water[zz,xx]>=h[zz,xx]:continue
   if np.ptp(h[zz-3:zz+4,xx-3:xx+4])>5:continue
   bn=bpal[bi[zz,xx]];kind=1 if ('taiga' in bn or 'snow' in bn) else (2 if rng.random()<.17 else 0)
   if mat[zz,xx]==7:kind=3
   trees.append((xx,int(h[zz,xx])+1,zz,int(rng.integers(5,10))+(3 if kind==1 else 0),kind))
 np.save(e/'trees.npy',np.asarray(trees,np.int16))
 entities=[];ticks=[]
 for t in trs:
  r=parse((e/f'Sources/{t["code"]}/entities.nbt').read_bytes())
  for field,target in [('block_entities',entities),('fluid_ticks',ticks)]:
   for item in r[field][1][1]:
    if not all(n in item for n in ['x','y','z']):continue
    ox,oz=SOURCE_OFFSETS.get(t['code'],(0,0));xx,zz=map(int,forward(t,item['x'][1]-ox,item['z'][1]-oz));yy=round(62+(item['y'][1]-62)*t['sy'])
    if 0<=xx<6000 and 0<=zz<6000 and owner[zz,xx]==t['id']:
     it=copy.deepcopy(item);it.update(x=(3,xx),y=(3,yy),z=(3,zz));target.append(it)
 (e/'native_entities.nbt').write_bytes(serialize({'block_entities':(9,(10,entities)),'fluid_ticks':(9,(10,ticks))}))
 savejson(e/'palette.json',[plain(p) for p in pal]);savejson(e/'biomes.json',bpal);savejson(e/'palette_maps.json',maps);savejson(e/'biome_maps.json',biomaps);savejson(e/'native_names.json',names);savejson(e/'object_map.json',objmap)
 print('PALETTE',len(pal),'TREES',len(trees),'ENTITIES',len(entities),'TICKS',len(ticks),flush=True)
if __name__=='__main__':main()
