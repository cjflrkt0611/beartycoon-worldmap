from common import *
from functools import lru_cache
W=D/'Minecraft/BearTycoon_W01_6000';E=D/'Editing'
@lru_cache(maxsize=6)
def rawregion(rx,rz):return (W/f'dimensions/minecraft/overworld/region/r.{rx}.{rz}.mca').read_bytes()
@lru_cache(maxsize=128)
def fluids(cx,cz):
 raw=rawregion(cx//32,cz//32);i=(cz%32)*32+cx%32;off=int.from_bytes(raw[4*i:4*i+4],'big')>>8;p=off*4096;n=int.from_bytes(raw[p:p+4],'big');r=parse(zlib.decompress(raw[p+5:p+4+n]));v=np.zeros((384,16,16),np.uint8)
 for s in r['sections'][1][1]:
  bs=s['block_states'][1];pal=bs['palette'][1][1];lut=np.array([1 if q['Name'][1]=='minecraft:water' else 2 if q['Name'][1]=='minecraft:lava' else 0 for q in pal],np.uint8)
  if lut.any():v[(s['Y'][1]+4)*16:(s['Y'][1]+5)*16]=lut[decode(bs)].reshape(16,16,16)
 return v
def main():
 # Parse every chunk's palette, decode only lava chunks and their neighboring faces.
 contacts=[];lava_chunks=0
 for _,_,r in chunks(W):
  if not any(p['Name'][1]=='minecraft:lava' for s in r['sections'][1][1] for p in s['block_states'][1]['palette'][1][1]):continue
  cx,cz=r['xPos'][1],r['zPos'][1];v=fluids(cx,cz);lava_chunks+=1
  for dx,dz in [(-1,0),(1,0),(0,-1),(0,1)]:
   nx,nz=cx+dx,cz+dz
   if not(0<=nx<375 and 0<=nz<375):continue
   face=v[:,:,0 if dx<0 else -1] if dx else v[:,0 if dz<0 else -1,:]
   if not (face==2).any():continue
   q=fluids(nx,nz);other=q[:,:,-1 if dx<0 else 0] if dx else q[:,-1 if dz<0 else 0,:]
   for y,c in np.argwhere((face==2)&(other==1)):contacts.append([cx*16+(0 if dx<0 else 15) if dx else cx*16+int(c),int(y)-64,cz*16+int(c) if dx else cz*16+(0 if dz<0 else 15),dx,dz])
 report={'lava_chunks_examined':lava_chunks,'cross_chunk_water_lava_contacts':len(contacts),'examples':contacts[:30]};savejson(D/'QA/chunk_face_fluid_checks.json',report);print(report,flush=True);assert not contacts
if __name__=='__main__':main()
