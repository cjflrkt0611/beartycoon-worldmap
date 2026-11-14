from pathlib import Path
import numpy as np,zlib,json
from nbt_codec import parse
from scene import volume,STATES,N
P=Path(__file__).resolve().parent.parent;W=P/'Minecraft/BearTycoon_E5_Desert';count=errors=biomeerr=sanderr=0;objects=0
for rp in sorted((W/'dimensions/minecraft/overworld/region').glob('*.mca')):
 raw=rp.read_bytes()
 for i in range(1024):
  loc=int.from_bytes(raw[i*4:i*4+4],'big');off=loc>>8;
  if not off:continue
  start=off*4096;n=int.from_bytes(raw[start:start+4],'big');assert raw[start+4]==2;root=parse(zlib.decompress(raw[start+5:start+4+n]));cx=root['xPos'][1];cz=root['zPos'][1];v=np.zeros((384,16,16),np.uint8)
  for sec in root['sections'][1][1]:
   sy=sec['Y'][1]+4;st=sec['block_states'][1];pal=st['palette'][1][1];keys=[]
   for p in pal:
    name=p['Name'][1];props=p.get('Properties',(10,{}))[1];key=name+('['+','.join(k+'='+s[1]for k,s in sorted(props.items()))+']'if props else'');keys.append(STATES.index(key))
   if len(keys)==1:vals=np.full(4096,keys[0],np.uint8)
   else:
    bits=max(4,(len(keys)-1).bit_length());per=64//bits;data=np.array(st['data'][1],np.int64).view(np.uint64);idx=((data[:,None]>>(np.arange(per,dtype=np.uint64)[None,:]*np.uint64(bits)))&np.uint64((1<<bits)-1)).ravel()[:4096];vals=np.array(keys,np.uint8)[idx.astype(int)]
   v[sy*16:sy*16+16]=vals.reshape(16,16,16)
   biomeerr+=sec['biomes'][1]['palette'][1][1]!=['minecraft:desert']
  expect=volume((cx*16,cx*16+16,cz*16,cz*16+16,-64,320));errors+=int((v!=expect).sum());sanderr+=int(((v[1:]==2)&(v[:-1]==0)).sum());count+=1
 print(rp.name,count,flush=True)
from PIL import Image
h=np.load(P/'terrain_data.npz')['height'];wp=np.array(Image.open(P/'WorldPainter/WP_saved_height_readback.png'));he=int((h!=wp).sum());report={'native_chunks_checked':count,'voxel_blocks_compared':count*384*256,'block_errors':errors,'biome_section_errors':int(biomeerr),'unsupported_sand_blocks':sanderr,'worldpainter_height_errors':he,'manual_client_test':False};(P/'QA/Native_Validation.json').write_text(json.dumps(report,indent=2));print(report);assert count==(N//16)**2 and errors==biomeerr==sanderr==he==0
