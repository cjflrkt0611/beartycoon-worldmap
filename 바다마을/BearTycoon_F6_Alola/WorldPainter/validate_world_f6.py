from pathlib import Path
import numpy as np,json,zlib,gzip
from PIL import Image
from scipy.ndimage import label
from nbt_codec import parse
D=Path(__file__).resolve().parent;W=D.parent/'Minecraft/BearTycoon_F6_Alola';a=np.load(D/'terrain_data.npz');h=a['height'];water=a['water'];tc=a['terrain'];ids=a['islands'];N=len(h)
def decode(state,amount,minbits):
 pal=state['palette'][1][1]
 if len(pal)==1:return np.zeros(amount,np.int16),pal
 bits=max(minbits,(len(pal)-1).bit_length());per=64//bits;packed=np.asarray(state['data'][1],dtype=np.int64).view(np.uint64);sh=np.arange(per,dtype=np.uint64)*np.uint64(bits);out=((packed[:,None]>>sh)&np.uint64((1<<bits)-1)).ravel()[:amount];return out.astype(np.int16),pal
count=0;grounderr=0;waterr=0;patherr=0;flowers={};trees={};present=np.zeros((96,96),bool);coral_total=0;poni_dirt=0
for rp in sorted((W/'dimensions/minecraft/overworld/region').glob('*.mca')):
 raw=rp.read_bytes()
 for i in range(1024):
  loc=int.from_bytes(raw[i*4:i*4+4],'big');off=loc>>8
  if not off:continue
  p=off*4096;n=int.from_bytes(raw[p:p+4],'big');assert raw[p+4]==2;root=parse(zlib.decompress(raw[p+5:p+4+n]));cx=root['xPos'][1];cz=root['zPos'][1];present[cz,cx]=True;count+=1
  cube=np.zeros((224,16,16),np.uint8);names=['air'];nameid={'minecraft:air':0}
  for section in root['sections'][1][1]:
   sy=section['Y'][1]
   if sy>9:continue
   values,pal=decode(section['block_states'][1],4096,4);mapping=[]
   for entry in pal:
    name=entry['Name'][1]
    if name not in nameid:nameid[name]=len(names);names.append(name)
    mapping.append(nameid[name])
   cube[(sy+4)*16:(sy+5)*16]=np.asarray(mapping,np.uint8)[values].reshape(16,16,16)
  sl=np.s_[cz*16:cz*16+16,cx*16:cx*16+16];top=h[sl];zz,xx=np.mgrid[:16,:16];actual=cube[top+64,zz,xx];expected=np.array(['grass_block','stone','andesite','dirt_path','sand','sandstone','dirt','coarse_dirt','terracotta','brown_terracotta','light_gray_terracotta'],object)[tc[sl]];lookup=np.array(names,object);grounderr+=int((lookup[actual]!=('minecraft:'+expected.astype(str))).sum())
  wm=water[sl]>0
  if wm.any():
   vals=lookup[cube[water[sl][wm].astype(int)+63,zz[wm],xx[wm]]];bad=vals!='minecraft:water'
   if bad.any()and waterr==0:print('FIRST_WATER_ERRORS',cx,cz,[(int(zz[wm][j]),int(xx[wm][j]),int(water[sl][wm][j]),str(vals[j]))for j in np.where(bad)[0][:6]],flush=True)
   waterr+=int(bad.sum())
  patherr+=int(((tc[sl]==3)&(lookup[actual]!='minecraft:dirt_path')).sum())
  for k,name in enumerate(names):
   if 'coral'in name or name=='minecraft:seagrass':coral_total+=int((cube==k).sum())
   if name in ['minecraft:dirt','minecraft:coarse_dirt']and(island:=ids[sl]==1).any():poni_dirt+=int((cube[:,island]==k).sum())
   if name in ['minecraft:dandelion','minecraft:oxeye_daisy','minecraft:cornflower']:flowers[name]=flowers.get(name,0)+int((cube==k).sum())
 print('validated',rp.name,count,flush=True)
readback=np.array(Image.open(D/'WP_saved_height_readback.png'))/257
paths=[]
for i in range(1,4):
 m=(ids==i)&(tc==3);_,nc=label(m);ds=np.r_[abs(np.diff(h,axis=0))[m[1:]&m[:-1]],abs(np.diff(h,axis=1))[m[:,1:]&m[:,:-1]]];paths.append({'island':i,'components':nc,'ground_columns':int(m.sum()),'max_adjacent_height_delta':int(ds.max())})
level=parse(gzip.decompress((W/'level.dat').read_bytes()))['Data'][1];spawn=level['spawn'][1]['pos'][1]
assert (W/'data/minecraft/world_gen_settings.dat').is_file(), 'Missing required 26+ world generation settings'
gen=parse(gzip.decompress((W/'data/minecraft/world_gen_settings.dat').read_bytes()));assert 'minecraft:overworld' in gen['data'][1]['dimensions'][1]
r={'chunks_checked':count,'missing_chunks':int((~present).sum()),'ground_columns_checked':int(h.size),'ground_material_errors':grounderr,'water_surface_columns_checked':int((water>0).sum()),'water_surface_errors':waterr,'dirt_path_errors':patherr,'worldpainter_saved_height_max_error':float(abs(readback-h).max()),'island_components':label(ids>0)[1],'path_checks':paths,'actual_flower_blocks':flowers,'spawn':spawn,'coral_and_seagrass_blocks':coral_total,'poni_plain_dirt_and_coarse_dirt_blocks':poni_dirt,'client26_2_load_and_walk_test':False,'note':'Data/structure tests do not replace an in-game visual and movement check; WP platform26.1 writes schema accepted for game upgrade, no fake version-ID bump.'}
assert coral_total==len(np.load(D/'reef_blocks.npy')),(coral_total,'unexpected coral blocks or old reef remnants')
assert poni_dirt==0,(poni_dirt,'unconverted Poni dirt')
(D/'validation.json').write_text(json.dumps(r,indent=2));print(json.dumps(r,indent=2));assert count==9216 and grounderr==0 and waterr==0 and patherr==0 and r['worldpainter_saved_height_max_error']==0 and all(x['components']==1 and x['max_adjacent_height_delta']<=1 for x in paths)
