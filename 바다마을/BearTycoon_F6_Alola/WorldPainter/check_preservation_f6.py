from pathlib import Path
import numpy as np,zlib,json
from nbt_codec import parse
D=Path(__file__).resolve().parent
old=D.parents[2]/'work_f5/BearTycoon_F5_Alola/Minecraft/BearTycoon_F5_Alola/dimensions/minecraft/overworld/region'
new=D.parent/'Minecraft/BearTycoon_F6_Alola/dimensions/minecraft/overworld/region'
if not old.exists():
 import zipfile
 with zipfile.ZipFile(D.parent/'Baseline/F5_Source.zip')as z:z.extractall(D.parent/'Baseline/unpacked_f5')
 old=D.parent/'Baseline/unpacked_f5/BearTycoon_F5_Alola/Minecraft/BearTycoon_F5_Alola/dimensions/minecraft/overworld/region'
regions={};stateid={}
def decode(base,cx,cz):
 key=(str(base),cx//32,cz//32)
 if key not in regions:regions[key]=(base/f'r.{cx//32}.{cz//32}.mca').read_bytes()
 r=regions[key];i=cx%32+cz%32*32;p=(int.from_bytes(r[i*4:i*4+4],'big')>>8)*4096;n=int.from_bytes(r[p:p+4],'big');root=parse(zlib.decompress(r[p+5:p+4+n]));out=np.zeros((384,16,16),np.uint16)
 for s in root['sections'][1][1]:
  sy=s['Y'][1]+4;b=s['block_states'][1];pal=b['palette'][1][1];mp=[]
  for v in pal:
   sig=json.dumps(v,sort_keys=True)
   if sig not in stateid:stateid[sig]=len(stateid)
   mp.append(stateid[sig])
  if len(pal)==1:arr=np.zeros(4096,int)
  else:
   bits=max(4,(len(pal)-1).bit_length());per=64//bits;packed=np.asarray(b['data'][1],np.int64).view(np.uint64)
   arr=((packed[:,None]>>(np.arange(per,dtype=np.uint64)[None,:]*np.uint64(bits)))&np.uint64((1<<bits)-1)).ravel()[:4096].astype(int)
  out[sy*16:(sy+1)*16]=np.asarray(mp,np.uint16)[arr].reshape(16,16,16)
 return out

ids=np.load(D/'terrain_data.npz')['islands'];identical=rebuilt=protected_columns=0
for rz in range(3):
 for rx in range(3):
  before=(old/f'r.{rx}.{rz}.mca').read_bytes();after=(new/f'r.{rx}.{rz}.mca').read_bytes()
  def payload(raw,i):
   p=(int.from_bytes(raw[i*4:i*4+4],'big')>>8)*4096;n=int.from_bytes(raw[p:p+4],'big');return raw[p+4:p+4+n]
  for i in range(1024):
   if payload(before,i)==payload(after,i):identical+=1;continue
   cx=rx*32+i%32;cz=rz*32+i//32;rebuilt+=1
   mask=np.isin(ids[cz*16:cz*16+16,cx*16:cx*16+16],[1,2,4])
   if mask.any():
    a=decode(old,cx,cz);b=decode(new,cx,cz);assert np.array_equal(a[:,mask],b[:,mask]),(cx,cz,'approved island block changed');protected_columns+=int(mask.sum())
r={'identical_chunk_payloads':identical,'changed_chunk_payloads':rebuilt,'three_approved_islands_all_native_block_states_preserved':True,'protected_columns_in_rebuilt_chunks_compared':protected_columns}
(D/'preservation_f6.json').write_text(json.dumps(r,indent=2));print(r)
