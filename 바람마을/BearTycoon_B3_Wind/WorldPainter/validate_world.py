from pathlib import Path
import numpy as np,json,zlib,gzip
from scipy.ndimage import label,distance_transform_edt
from PIL import Image
from nbt_codec import parse
D=Path(__file__).resolve().parent;W=D.parent/'Minecraft/BearTycoon_B3_Wind';a=np.load(D/'terrain_data.npz');h=a['height'];tc=a['terrain'];N=len(h);C=N//16
settings=json.loads((D/'settings.json').read_text());objects=np.load(D/'structure_blocks.npy');expectedobjects={tuple(map(int,b[:3])):int(b[3])for b in objects}
names=['air','stone','dirt','grass_block','andesite','dirt_path','stone','water','bedrock','deepslate','oak_log','oak_leaves','spruce_log','spruce_leaves','dandelion','oxeye_daisy','short_grass','stone','gravel','coarse_dirt','spruce_planks','spruce_slab','spruce_fence','spruce_log','stone_bricks','stone_brick_stairs','stone_brick_stairs','stone_brick_stairs','stone_brick_stairs']
bychunk={}
for x,y,z,k in objects:bychunk.setdefault((int(x)//16,int(z)//16),[]).append(tuple(map(int,(x,y,z,k))))
def decode(state):
 pal=state['palette'][1][1]
 if len(pal)==1:return np.zeros(4096,int),pal
 bits=max(4,(len(pal)-1).bit_length());per=64//bits;p=np.asarray(state['data'][1],np.int64).view(np.uint64);v=((p[:,None]>>(np.arange(per,dtype=np.uint64)[None,:]*np.uint64(bits)))&np.uint64((1<<bits)-1)).ravel()[:4096].astype(int);return v,pal
count=grounderr=objecterr=0;present=np.zeros((C,C),bool)
for rp in sorted((W/'dimensions/minecraft/overworld/region').glob('*.mca')):
 raw=rp.read_bytes()
 for i in range(1024):
  loc=int.from_bytes(raw[i*4:i*4+4],'big');off=loc>>8
  if not off:continue
  p=off*4096;n=int.from_bytes(raw[p:p+4],'big');assert raw[p+4]==2;root=parse(zlib.decompress(raw[p+5:p+4+n]));cx=root['xPos'][1];cz=root['zPos'][1];assert 0<=cx<C and 0<=cz<C;present[cz,cx]=1;count+=1
  cube=np.zeros((384,16,16),np.uint8);lookup=['minecraft:air'];ids={'minecraft:air':0};props={}
  for sec in root['sections'][1][1]:
   sy=sec['Y'][1];values,pal=decode(sec['block_states'][1]);mp=[]
   for v in pal:
    name=v['Name'][1]
    assert name not in ['minecraft:sand','minecraft:sandstone','minecraft:red_sand','minecraft:red_sandstone'],name
    if name not in ids:ids[name]=len(lookup);lookup.append(name)
    mp.append(ids[name])
   cube[(sy+4)*16:(sy+5)*16]=np.array(mp,np.uint8)[values].reshape(16,16,16);props[sy]=(values.reshape(16,16,16),pal)
  sl=np.s_[cz*16:cz*16+16,cx*16:cx*16+16];top=h[sl];zz,xx=np.mgrid[:16,:16];actual=np.array(lookup,object)[cube[top+64,zz,xx]]
  exp=np.array(['grass_block','stone','andesite','dirt_path','stone','stone','dirt','coarse_dirt'],object)[tc[sl]];exp=np.char.add('minecraft:',exp.astype(str)).astype(object)
  for x,y,z,k in bychunk.get((cx,cz),[]):
   lz,lx=z%16,x%16
   if y==h[z,x]:exp[lz,lx]='minecraft:'+names[k]
   got=lookup[int(cube[y+64,lz,lx])];objecterr+=int(got!='minecraft:'+names[k])
   v,pal=props[y//16];state=pal[int(v[y%16,lz,lx])]
   if k==21:assert state['Properties'][1]['type'][1]=='bottom'
   if k>=25:assert state['Properties'][1]['facing'][1]==['east','west','south','north'][k-25]
  mismatch=actual!=exp
  if mismatch.any() and grounderr<30:
   for lz,lx in np.argwhere(mismatch)[:5]:print('GROUND_DIFF',cx*16+lx,cz*16+lz,int(top[lz,lx]),actual[lz,lx],exp[lz,lx],flush=True)
  grounderr+=int(mismatch.sum())
 print('checked',rp.name,count,flush=True)
assert count==C*C and not(~present).any()and grounderr==objecterr==0,(count,grounderr,objecterr)
readback=np.asarray(Image.open(D/'WP_saved_height_readback.png'))/257;assert np.max(abs(readback-h))==0

# Route QA uses independent vertical layers for the undercut gallery.
routes=json.loads((D/'route_validation.json').read_text())
for i in range(1,7):assert label(a['topid']==i)[1]==1
upper=a['upper'];ds=np.r_[abs(np.diff(h,axis=0))[upper[1:]&upper[:-1]],abs(np.diff(h,axis=1))[upper[:,1:]&upper[:,:-1]]];non=ds[ds>0];percent=[float((non==k).mean()*100)for k in [1,2,3]]
assert non.max()<=3 and max(abs(np.array(percent)-[97,2,1]))<.25,percent
level=parse(gzip.decompress((W/'level.dat').read_bytes()))['Data'][1];assert level['spawn'][1]['pos'][1]==settings['spawn']
gen=parse(gzip.decompress((W/'data/minecraft/world_gen_settings.dat').read_bytes()));assert 'minecraft:overworld'in gen['data'][1]['dimensions'][1]
r={'chunks':count,'missing_chunks':int((~present).sum()),'ground_columns_checked':int(h.size),'ground_material_errors':grounderr,'structure_blocks_checked':len(objects),'structure_errors':objecterr,'saved_wp_height_max_error':0,'summit_connected_components':6,'summit_step_percent':percent,'summit_nonflat_pairs':len(non),'routes':routes,'spawn':settings['spawn'],'client_walk_test':False}
(D/'validation.json').write_text(json.dumps(r,indent=2));print(json.dumps(r,indent=2))
