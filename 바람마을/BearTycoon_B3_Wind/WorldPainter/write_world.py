"""Minecraft 26.2 target. Full-height native chunks; schema from WP26+ template."""
from pathlib import Path
import numpy as np,json,copy,zlib,struct,time,gzip,shutil
from nbt_codec import parse,serialize
D=Path(__file__).resolve().parent;W=D.parent/'Minecraft/BearTycoon_B3_Wind';REG=W/'dimensions/minecraft/overworld/region';REG.mkdir(parents=True,exist_ok=True)
a=np.load(D/'terrain_data.npz');h=a['height'];tc=a['terrain'];N=len(h);C=N//16;reserved=a['reserve'];roadmask=a['road'];template=parse((D/'chunk_template.nbt').read_bytes())
names=['air','stone','dirt','grass_block','andesite','dirt_path','stone','water','bedrock','deepslate','oak_log','oak_leaves','spruce_log','spruce_leaves','dandelion','oxeye_daisy','short_grass','stone','gravel','coarse_dirt','spruce_planks','spruce_slab','spruce_fence','spruce_log','stone_bricks','stone_brick_stairs','stone_brick_stairs','stone_brick_stairs','stone_brick_stairs']
pal=[]
for k,name in enumerate(names):
 item={'Name':(8,'minecraft:'+name)};props={}
 if name.endswith('_log'):props={'axis':(8,'x'if k==23 else'y')}
 if name.endswith('_leaves'):props={'distance':(8,'1'),'persistent':(8,'true'),'waterlogged':(8,'false')}
 if name=='grass_block':props={'snowy':(8,'false')}
 if name.endswith('_slab'):props={'type':(8,'bottom'),'waterlogged':(8,'false')}
 if name.endswith('_fence'):props={d:(8,'true')for d in ['east','west','north','south']};props['waterlogged']=(8,'false')
 if name.endswith('_stairs'):props={'facing':(8,['east','west','south','north'][k-25]),'half':(8,'bottom'),'shape':(8,'straight'),'waterlogged':(8,'false')}
 if props:item['Properties']=(10,props)
 pal.append(item)
def packed(values,bits):
 v=np.asarray(values).ravel();per=64//bits;iv=np.pad(v,(0,(-len(v))%per)).reshape(-1,per).astype(np.uint64);p=np.bitwise_or.reduce(iv<<(np.arange(per,dtype=np.uint64)[None,:]*np.uint64(bits)),axis=1);return p.view(np.int64).tolist()
trees=np.load(D/'tree_positions.npy');treechunks={}
for tx,tz,by,th,radius in trees:
 for cz in range((tz-radius)//16,(tz+radius)//16+1):
  for cx in range((tx-radius)//16,(tx+radius)//16+1):treechunks.setdefault((int(cx),int(cz)),[]).append(tuple(map(int,(tx,tz,by,th,radius))))
overlays={}
for x,y,z,k in np.load(D/'structure_blocks.npy'):overlays.setdefault((int(x)//16,int(z)//16),[]).append(tuple(map(int,(x,y,z,k))))
def make(cx,cz):
 x0,z0=cx*16,cz*16;sl=np.s_[z0:z0+16,x0:x0+16];top=h[sl];t=tc[sl];yy=np.arange(-64,320)[:,None,None];zz,xx=np.mgrid[z0:z0+16,x0:x0+16]
 v=np.where(yy<=top[None],1,0).astype(np.uint8)
 patch=np.sin(xx/37)+np.cos(zz/43)*.7+np.sin((xx+zz)/71)*.4
 band=np.sin(yy/13+xx[None]/61+zz[None]/79)
 rock=v>0;v[rock&((patch[None]+band*.35)>.65)]=1;v[rock&((patch[None]+band*.3)<-.9)]=4
 v[(yy<0)&rock]=9;grass=(t==0)|(t==3)|(t==7)
 v[(yy<=top[None])&(yy>=(top-3)[None])&grass[None]]=2
 localz,localx=np.mgrid[:16,:16]
 for kind,state in [(0,3),(1,1),(2,4),(3,5),(4,6),(5,17),(6,2),(7,19)]:
  zz0,xx0=np.where(t==kind);v[top[zz0,xx0]+64,zz0,xx0]=state
 v[0]=8
 rr=np.random.default_rng(291003+cx*913+cz*713)
 for lz,lx in zip(*np.where((t==0)&~reserved[sl]&~roadmask[sl])):
  if rr.random()<.05:v[int(top[lz,lx])+65,lz,lx]=16
 for tx,tz,by,th,rad in treechunks.get((cx,cz),[]):
  for dy,r in [(th-3,rad),(th-2,rad),(th-1,rad-1),(th,rad-1),(th+1,1)]:
   y=by+dy
   for z in range(max(z0,tz-r),min(z0+16,tz+r+1)):
    for x in range(max(x0,tx-r),min(x0+16,tx+r+1)):
     if abs(x-tx)+abs(z-tz)>r+2:continue
     if v[y+64,z-z0,x-x0]in(0,16):v[y+64,z-z0,x-x0]=11
  if x0<=tx<x0+16 and z0<=tz<z0+16:v[by+64:by+th+64,tz-z0,tx-x0]=10
 for x,y,z,k in overlays.get((cx,cz),[]):v[y+64,z-z0,x-x0]=k
 sections=[]
 for sec in range(24):
  values=v[sec*16:(sec+1)*16].ravel();unique,inv=np.unique(values,return_inverse=True);state={'palette':(9,(10,[pal[int(k)]for k in unique]))}
  if len(unique)>1:state['data']=(12,packed(inv,max(4,(len(unique)-1).bit_length())))
  sections.append({'Y':(1,sec-4),'block_states':(10,state),'biomes':(10,{'palette':(9,(8,['minecraft:forest']))})})
 root=copy.deepcopy(template);root.update({'xPos':(3,cx),'zPos':(3,cz),'yPos':(3,-4),'sections':(9,(10,sections)),'Status':(8,'full'),'isLightOn':(1,0),'Heightmaps':(10,{}),'block_entities':(9,(10,[])),'block_ticks':(9,(10,[])),'fluid_ticks':(9,(10,[])),'structures':(10,{'References':(10,{}),'starts':(10,{})}),'PostProcessing':(9,(9,[(2,[])for _ in range(24)]))})
 for key in ['blending_data','below_zero_retrogen','UpgradeData']:root.pop(key,None)
 return zlib.compress(serialize(root),5)
count=0
for rz in range((C+31)//32):
 for rx in range((C+31)//32):
  out=bytearray(8192)
  for lz in range(32):
   for lx in range(32):
    cx,cz=rx*32+lx,rz*32+lz
    if cx>=C or cz>=C:continue
    data=make(cx,cz);record=struct.pack('>I',len(data)+1)+b'\x02'+data;record+=bytes((-len(record))%4096);off=len(out)//4096;i=lx+lz*32;assert len(record)//4096<256
    out[i*4:i*4+4]=((off<<8)|(len(record)//4096)).to_bytes(4,'big');out[4096+i*4:4100+i*4]=int(time.time()).to_bytes(4,'big');out.extend(record);count+=1
  tmp=REG/f'r.{rx}.{rz}.tmp';tmp.write_bytes(out);tmp.replace(REG/f'r.{rx}.{rz}.mca');print('region',rx,rz,count,flush=True)
level=parse(gzip.decompress((D/'level_template.dat').read_bytes()));ld=level['Data'][1];spawn=json.loads((D/'settings.json').read_text())['spawn']
ld['LevelName']=(8,'BearTycoon_B3_Wind');ld['GameType']=(3,1);ld['allowCommands']=(1,1);ld['DayTime']=(4,6000);ld.pop('Player',None);ld['BonusChest']=(1,0)
ld['spawn']=(10,{'pos':(11,spawn),'dimension':(8,'minecraft:overworld'),'yaw':(5,-35.),'pitch':(5,-10.)});ld['difficulty_settings']=(10,{'difficulty':(8,'normal'),'locked':(1,0)})
for k in ['SpawnX','SpawnY','SpawnZ','SpawnAngle','Difficulty','DifficultyLocked']:ld.pop(k,None)
(W/'level.dat').write_bytes(gzip.compress(serialize(level)));target=W/'data/minecraft/world_gen_settings.dat';target.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(D/'world_gen_settings_template.dat',target)
(D/'native_metrics.json').write_text(json.dumps({'chunks':count,'regions':16,'trees':len(trees),'spawn':spawn,'chunk_data_version':template.get('DataVersion'),'level_data_version':ld.get('DataVersion'),'game_client_test':False},indent=2));print('DONE',count,flush=True)
