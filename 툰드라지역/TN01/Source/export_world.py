"""Produce full 26.2 Anvil chunks from the editable ground fields and 3-D object overlay."""
from pathlib import Path
import gzip,struct,zlib,time,shutil
import numpy as np
from nbt_codec import parse,serialize
from terrain import D,WP,W,H,SEA
from landmarks import NAMES
WORLD=D/'Minecraft'/'BearTycoon_TN01_Tundra';REG=WORLD/'dimensions/minecraft/overworld/region';SRC=Path(__file__).resolve().parent
BIOMES=['snowy_plains','snowy_taiga','windswept_hills','frozen_peaks','frozen_river']
MATERIAL=np.array([7,1,2,3,4,5,6,6,8,13],np.uint8)
def palette(k):
 name=NAMES[k];props={}
 if name.endswith(('_x','_z')):name,axis=name.rsplit('_',1);props['axis']=axis
 elif name.endswith(('_e','_w','_n','_s')):name,facing=name.rsplit('_',1);props.update(facing={'e':'east','w':'west','n':'north','s':'south'}[facing],half='bottom',shape='straight',waterlogged='false')
 elif name.endswith('_log'):props['axis']='y'
 if name.endswith('_leaves'):props.update(distance='1',persistent='true',waterlogged='false')
 if name in ('grass_block','podzol'):props['snowy']='false'
 if name=='water':props['level']='0'
 if name=='snow':props['layers']='1'
 if name.endswith('_slab'):props.update(type='bottom',waterlogged='false')
 p={'Name':(8,'minecraft:'+name)}
 if props:p['Properties']=(10,{key:(8,val) for key,val in props.items()})
 return p
PAL=[palette(k) for k in range(len(NAMES))]
def packed(v,bits):
 a=np.asarray(v,dtype='uint64').ravel();per=64//bits;v=np.pad(a,(0,-len(a)%per)).reshape(-1,per);return np.bitwise_or.reduce(v<<(np.arange(per,dtype='uint64')*np.uint64(bits)),axis=1).view('int64').tolist()
def local(v,names,blocks):
 a=v.ravel()
 if a.min()==a.max():return {'palette':(9,(10 if blocks else 8,[names[int(a[0])]]))}
 idx=np.flatnonzero(np.bincount(a));look=np.zeros(int(idx[-1])+1,np.uint8);look[idx]=np.arange(len(idx))
 return {'palette':(9,(10 if blocks else 8,[names[int(i)] for i in idx])),'data':(12,packed(look[a],max(4 if blocks else 1,(len(idx)-1).bit_length())))}
def group_objects(arr):
 k=(arr[:,2].astype('int32')//16)*(W//16)+arr[:,0]//16;idx=np.argsort(k,kind='stable');grp={}
 for ix in np.split(idx,np.flatnonzero(np.diff(k[idx]))+1):grp[int(k[ix[0]])]=arr[ix]
 return grp
def make(cx,cz,a,objects):
 x0,z0=cx*16,cz*16;s=np.s_[z0:z0+16,x0:x0+16];h=a['height'][s];t=a['terrain'][s];ice=a['ice'][s]
 zz,xx=np.mgrid[:16,:16];y=np.arange(-64,320,dtype=np.int16)[:,None,None]
 v=np.where(y<=h,1,0).astype('uint8');v[:64]=10;v[0]=9
 # Rock outcrops stay in coherent geological bodies several blocks under the face.
 skin=MATERIAL[t];rock=np.isin(t,[1,2,8]);depth=h-y
 np.copyto(v,skin[None],where=rock[None]&(depth>=0)&(depth<14))
 np.copyto(v,13,where=(t==9)[None]&(depth>=0)&(depth<4))
 np.copyto(v,15,where=np.isin(t,[3,4,5])[None]&(depth>=1)&(depth<=3))
 v[h+64,zz,xx]=skin
 np.copyto(v,11,where=(y>h)&(y<SEA)&ice[None]);iceid=np.where(np.sin((xx+x0)/14+(zz+z0)/56)+np.sin((zz+z0)/24)>.9,13,12)
 v[SEA+64][ice]=iceid[ice]
 arr=objects.get(cz*(W//16)+cx)
 if arr is not None:v[arr[:,1]+64,arr[:,2]%16,arr[:,0]%16]=arr[:,3]
 col=a['biome'][z0+2:z0+16:4,x0+2:x0+16:4];bi=local(np.broadcast_to(col,(4,4,4)),['minecraft:'+b for b in BIOMES],False)
 sections=[]
 for n in range(24):sections.append({'Y':(1,n-4),'block_states':(10,local(v[16*n:16*n+16],PAL,True)),'biomes':(10,bi)})
 def hmap(mask):return (12,packed(384-np.argmax(mask[::-1],axis=0),9))
 ws=hmap(v!=0); motion=hmap((v!=0)&(v!=21));ocean=hmap((v!=0)&(v!=11)&(v!=21)); nl=hmap((v!=0)&(v!=21)&~np.isin(v,[23,31,51,52,55]))
 root={'DataVersion':(3,4903),'xPos':(3,cx),'zPos':(3,cz),'yPos':(3,-4),'Status':(8,'minecraft:full'),'sections':(9,(10,sections)),'isLightOn':(1,0),'Heightmaps':(10,{'WORLD_SURFACE':ws,'OCEAN_FLOOR':ocean,'MOTION_BLOCKING':motion,'MOTION_BLOCKING_NO_LEAVES':nl}),'block_entities':(9,(10,[])),'block_ticks':(9,(10,[])),'fluid_ticks':(9,(10,[])),'PostProcessing':(9,(9,[(2,[]) for _ in range(24)])),'structures':(10,{'References':(10,{}),'starts':(10,{})}),'LastUpdate':(4,0),'InhabitedTime':(4,0)}
 return zlib.compress(serialize(root),5)
def main():
 REG.mkdir(exist_ok=True,parents=True)
 a=dict(np.load(WP/'terrain.npz'));objects=group_objects(np.load(WP/'objects.npz')['blocks'])
 for rz in range((H+511)//512):
  for rx in range((W+511)//512):
   out=bytearray(8192)
   for cz in range(rz*32,min(rz*32+32,H//16)):
    for cx in range(rx*32,min(rx*32+32,W//16)):
     data=make(cx,cz,a,objects);record=struct.pack('>IB',len(data)+1,2)+data;record+=bytes((-len(record))%4096);i=4*((cz%32)*32+cx%32)
     out[i:i+4]=struct.pack('>I',((len(out)//4096)<<8)|len(record)//4096);out[4096+i:4100+i]=struct.pack('>I',int(time.time()));out.extend(record)
   target=REG/f'r.{rx}.{rz}.mca';temp=target.with_suffix('.partial');temp.write_bytes(out);temp.replace(target);print('region',rx,rz,len(out),flush=True)
 src=SRC/'Templates';level=parse(gzip.decompress((src/'level_template.dat').read_bytes()));d=level['Data'][1];d['LevelName']=(8,'BearTycoon_TN01_Tundra');d['LastPlayed']=(4,int(time.time()*1000));d['spawn']=(10,{'pos':(11,[307,int(a['height'][600,307])+1,600]),'dimension':(8,'minecraft:overworld'),'yaw':(5,-86.),'pitch':(5,0.)})
 (WORLD/'level.dat').write_bytes(gzip.compress(serialize(level)));target=WORLD/'data/minecraft/world_gen_settings.dat';target.parent.mkdir(exist_ok=True,parents=True);shutil.copyfile(src/'world_gen_settings.dat',target)
 print('saved',W*H//256,'chunks',flush=True)
if __name__=='__main__':main()

