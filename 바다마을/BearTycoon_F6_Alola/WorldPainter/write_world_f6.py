"""Native 26+ folder layout; fresh chunks from F2 arrays, schema from WP export."""
from pathlib import Path
import numpy as np,json,copy,zlib,struct,time,gzip,shutil
from nbt_codec import parse,serialize
D=Path(__file__).resolve().parent;R=D.parents[1];W=D.parent/'Minecraft/BearTycoon_F6_Alola';REG=W/'dimensions/minecraft/overworld/region';REG.mkdir(parents=True,exist_ok=True)
a=np.load(D/'terrain_data.npz');h=a['height'];wl=a['water'];tc=a['terrain'];ids=a['islands'];forest=a['forest'];flower=a['flowers'];reserve=a['reserve'];N=h.shape[0]
src=R/'v9/native_export/BearTycoon_A_v9';template=None
for rp in sorted((src/'dimensions/minecraft/overworld/region').glob('*.mca')):
 raw=rp.read_bytes()
 for i in range(1024):
  loc=int.from_bytes(raw[i*4:i*4+4],'big');off=loc>>8
  if off:
   p=off*4096;n=int.from_bytes(raw[p:p+4],'big');template=parse(zlib.decompress(raw[p+5:p+4+n]));break
 if template is not None:break
if template is None and(D/'chunk_template.nbt').exists():template=parse((D/'chunk_template.nbt').read_bytes())
assert template
(D/'chunk_template.nbt').write_bytes(serialize(template))
names=['air','stone','dirt','grass_block','andesite','dirt_path','sand','water','bedrock','deepslate','jungle_log','jungle_leaves','oak_log','oak_leaves','dandelion','oxeye_daisy','short_grass','sandstone','cornflower','coarse_dirt','tube_coral_block','brain_coral_block','bubble_coral_block','fire_coral_block','horn_coral_block','tube_coral','brain_coral','bubble_coral','fire_coral','horn_coral','tube_coral_fan','brain_coral_fan','bubble_coral_fan','fire_coral_fan','horn_coral_fan','seagrass','terracotta','brown_terracotta','light_gray_terracotta','water']
pal=[]
for name in names:
 item={'Name':(8,'minecraft:'+name)}
 if name.endswith('_log'):item['Properties']=(10,{'axis':(8,'y')})
 if name.endswith('_leaves'):item['Properties']=(10,{'distance':(8,'1'),'persistent':(8,'true')})
 if name.endswith('_coral')or name.endswith('_coral_fan'):item['Properties']=(10,{'waterlogged':(8,'true')})
 if name=='grass_block':item['Properties']=(10,{'snowy':(8,'false')})
 if len(pal)==39:item['Properties']=(10,{'level':(8,'8')})
 pal.append(item)
biomenames=['minecraft:warm_ocean','minecraft:beach','minecraft:plains','minecraft:sparse_jungle']
def packed(values,bits):
 values=np.asarray(values).ravel();per=64//bits;iv=np.pad(values,(0,(-len(values))%per)).reshape(-1,per).astype(np.uint64);p=np.bitwise_or.reduce(iv<<(np.arange(per,dtype=np.uint64)[None,:]*np.uint64(bits)),axis=1);return p.view(np.int64).tolist()
# Deterministic global tree placement; trunks and crowns cross chunk borders coherently.
rng=np.random.default_rng(281026);trees=[]
for z in range(12,N-12,12):
 for x in range(12,N-12,12):
  xx=x+int(rng.integers(-4,5));zz=z+int(rng.integers(-4,5))
  if not forest[zz,xx] or rng.random()>.62:continue
  if np.ptp(h[zz-3:zz+4,xx-3:xx+4])>4:continue
  island=int(ids[zz,xx]);th=int(rng.integers(5,9))if island in(1,3)else int(rng.integers(4,7));trees.append((xx,zz,int(h[zz,xx])+1,th,10 if island in(1,3)else 12))
# Preserve original tree positions on Melemele; its chunks remain byte-identical.
oldtrees=np.load(D/'f5_tree_positions.npy')
trees=[]
for tx,tz,by,th,kind in oldtrees:
 tx,tz,th,kind=map(int,(tx,tz,th,kind))
 if wl[tz,tx]==0 and not a['lake_ledges'][tz,tx] and ((ids[tz,tx]!=3)or forest[tz,tx]):trees.append((tx,tz,int(h[tz,tx])+1,th,kind))
treechunks={}
for tree in trees:
 x,z,y,th,kind=tree
 for cz in range((z-4)//16,(z+4)//16+1):
  for cx in range((x-4)//16,(x+4)//16+1):treechunks.setdefault((cx,cz),[]).append(tree)
np.save(D/'tree_positions.npy',np.array(trees,dtype=np.int16))
# Voxel overlays for natural arch and living underwater reef.
overlays={}
for filename,isarch in [('arch_blocks.npy',True),('reef_blocks.npy',False)]:
 for x,y,z,kind in np.load(D/filename):
  state=({1:1,2:4,6:36}[int(kind)])if isarch else int(kind)
  overlays.setdefault((int(x)//16,int(z)//16),[]).append((int(x)%16,int(y),int(z)%16,state))
baseworld=D.parents[2]/'work_f5/BearTycoon_F5_Alola/Minecraft/BearTycoon_F5_Alola'
if not baseworld.exists():
 import zipfile
 with zipfile.ZipFile(D.parent/'Baseline/F5_Source.zip')as z:z.extractall(D.parent/'Baseline/unpacked_f5')
 baseworld=D.parent/'Baseline/unpacked_f5/BearTycoon_F5_Alola/Minecraft/BearTycoon_F5_Alola'
oldregions={}
for p in(baseworld/'dimensions/minecraft/overworld/region').glob('*.mca'):oldregions[p.name]=p.read_bytes()
olddata=np.load(D/'f5_terrain_data.npz')
from scipy.ndimage import maximum_filter
changed=(h!=olddata['height'])|(wl!=olddata['water'])|(tc!=olddata['terrain'])|(forest!=olddata['forest'])
changed=maximum_filter(changed,size=17)>0
# Both old/new coral chunks must be rebuilt after seabed lowering.
for fn in ['f5_reef_blocks.npy','reef_blocks.npy','waterfall_blocks.npy']:
 for ox,oy,oz,kind in np.load(D/fn):
  changed[(int(oz)//16)*16:(int(oz)//16+1)*16,(int(ox)//16)*16:(int(ox)//16+1)*16]=True
preserved=0
fallchunks={}
for fx,fy,fz,k in np.load(D/'waterfall_blocks.npy'):
 fallchunks.setdefault((int(fx)//16,int(fz)//16),[]).append((int(fx),int(fy),int(fz)))
plantcounts={};chunkcount=0
def make(cx,cz):
 x0,z0=cx*16,cz*16;s=np.s_[z0:z0+16,x0:x0+16];top=h[s];t=tc[s];water=wl[s];island=ids[s];yy=np.arange(-64,160)[:,None,None]
 v=np.where(yy<=top[None],1,0).astype(np.uint8);v[(yy<0)&(v>0)]=9
 grass=(t==0)|(t==3)|(t==6)|(t==7)
 v[(yy<=top[None])&(yy>=(top-3)[None])&grass[None]]=2
 v[(yy<=top[None])&(yy>=(top-3)[None])&((t==4)|(t==5))[None]]=17
 for kind,state in [(0,3),(1,1),(2,4),(3,5),(4,6),(5,17),(6,2),(7,19),(8,36),(9,37),(10,38)]:
  zz,xx=np.where(t==kind);v[top[zz,xx]+64,zz,xx]=state
 # Poni's exposed soil and subsoil use terracotta; paths and grass blocks keep their function.
 pm=a['p_soil_material'][s]
 for klass,state in[(8,36),(9,37),(10,38)]:
  mk=(island==1)&(pm==klass);v[(v==2)&mk[None]]=state
  v[(yy<=top[None])&(yy>=(top-3)[None])&(t==klass)[None]]=state
 v[(yy>top[None])&(yy<water[None])&(water[None]>0)]=7;v[0,:,:]=8
 rr=np.random.default_rng(cx*9719+cz*1709+281026)
 for zz in range(16):
  for xx in range(16):
   if t[zz,xx]!=0 or reserve[z0+zz,x0+xx] or water[zz,xx]>0:continue
   if flower[z0+zz,x0+xx] and rr.random()<.18:state=int(rr.choice([14,15,18],p=[.85,.12,.03]))
   elif rr.random()<.045:state=16
   else:continue
   v[int(top[zz,xx])+65,zz,xx]=state;plantcounts[names[state]]=plantcounts.get(names[state],0)+1
 for tx,tz,by,th,kind in treechunks.get((cx,cz),[]):
  # Broad vanilla block crowns with uneven corners, no spherical smooth meshes.
  for dy,rad in [(th-3,3),(th-2,3),(th-1,3),(th,2),(th+1,1)]:
   y=by+dy
   for z in range(max(z0,tz-rad),min(z0+16,tz+rad+1)):
    for x in range(max(x0,tx-rad),min(x0+16,tx+rad+1)):
     if abs(x-tx)+abs(z-tz)>rad+2:continue
     if v[y+64,z-z0,x-x0] in(0,16,14,15,18):v[y+64,z-z0,x-x0]=kind+1
  if x0<=tx<x0+16 and z0<=tz<z0+16:v[by+64:by+th+64,tz-z0,tx-x0]=kind
 for ox,oy,oz,state in overlays.get((cx,cz),[]):v[oy+64,oz,ox]=state
 for fx,fy,fz in fallchunks.get((cx,cz),[]):v[fy+64,fz-z0,fx-x0]=39
 biome=np.where(island==0,0,np.where(t==4,1,np.where(island==2,2,3))).astype(np.uint8)
 # Ocean at depths, island biome above surface. Repeated quart grid vertical sections.
 bq=biome[2::4,2::4];sections=[]
 for sec in range(24):
  if sec<14:values=v[sec*16:(sec+1)*16].ravel()
  else:values=np.zeros(4096,np.uint8)
  unique,inv=np.unique(values,return_inverse=True);state={'palette':(9,(10,[pal[int(k)]for k in unique]))}
  if len(unique)>1:state['data']=(12,packed(inv,max(4,(len(unique)-1).bit_length())))
  bv=np.tile(bq,(4,1,1)).ravel();bu,bi=np.unique(bv,return_inverse=True);bst={'palette':(9,(8,[biomenames[int(k)]for k in bu]))}
  if len(bu)>1:bst['data']=(12,packed(bi,max(1,(len(bu)-1).bit_length())))
  sections.append({'Y':(1,sec-4),'block_states':(10,state),'biomes':(10,bst)})
 root=copy.deepcopy(template);root.update({'xPos':(3,cx),'zPos':(3,cz),'yPos':(3,-4),'sections':(9,(10,sections)),'Status':(8,'full'),'isLightOn':(1,0),'Heightmaps':(10,{}),'block_entities':(9,(10,[])),'block_ticks':(9,(10,[])),'fluid_ticks':(9,(10,[{'i':(8,'minecraft:water'),'x':(3,fx),'y':(3,fy),'z':(3,fz),'t':(3,0),'p':(3,0)}for fx,fy,fz in fallchunks.get((cx,cz),[])])),'structures':(10,{'References':(10,{}),'starts':(10,{})}),'PostProcessing':(9,(9,[(2,[])for _ in range(24)]))})
 for k in ['blending_data','below_zero_retrogen','UpgradeData']:root.pop(k,None)
 return zlib.compress(serialize(root),5)
for rz in range(3):
 for rx in range(3):
  out=bytearray(8192)
  for lz in range(32):
   for lx in range(32):
    cx,cz=rx*32+lx,rz*32+lz;i=lx+lz*32
    if not changed[cz*16:cz*16+16,cx*16:cx*16+16].any()and(cx,cz)not in overlays:
     raw=oldregions[f'r.{rx}.{rz}.mca'];pos=(int.from_bytes(raw[i*4:i*4+4],'big')>>8)*4096;length=int.from_bytes(raw[pos:pos+4],'big');data=raw[pos+5:pos+4+length];preserved+=1
    else:data=make(cx,cz)
    record=struct.pack('>I',len(data)+1)+b'\x02'+data;record+=bytes((-len(record))%4096);off=len(out)//4096;assert len(record)//4096<256
    out[i*4:i*4+4]=((off<<8)|(len(record)//4096)).to_bytes(4,'big');out[4096+i*4:4100+i*4]=int(time.time()).to_bytes(4,'big');out.extend(record);chunkcount+=1
  tmp=REG/f'r.{rx}.{rz}.tmp';tmp.write_bytes(out);tmp.replace(REG/f'r.{rx}.{rz}.mca');print('region',rx,rz,chunkcount,flush=True)
levelbytes=(baseworld/'level.dat').read_bytes()
(D/'level_template.dat').write_bytes(levelbytes)
level=parse(gzip.decompress(levelbytes));d=level['Data'][1]
d['LevelName']=(8,'BearTycoon_F6_Alola');d['GameType']=(3,1);d['allowCommands']=(1,1);d['SpawnX']=(3,895);d['SpawnZ']=(3,410);d['SpawnY']=(3,int(h[410,895])+1);d['SpawnAngle']=(5,0.);d.pop('Player',None);d['BonusChest']=(1,0)
if 'GameRules'in d:d['GameRules'][1]['spawnRadius']=(8,'0')
(W/'level.dat').write_bytes(gzip.compress(serialize(level)))
(D/'native_export_metrics.json').write_text(json.dumps({'chunks':chunkcount,'preserved_chunks':preserved,'regions':9,'trees':len(trees),'planted_blocks':plantcounts,'spawn':[895,int(h[410,895])+1,410],'level_data_version':d.get('DataVersion'),'chunk_data_version':template.get('DataVersion'),'layout':'dimensions/minecraft/overworld/region','client26_2_loaded':False},indent=2));print('DONE',chunkcount,'trees',len(trees),plantcounts,flush=True)

# 26.1+ requires the separate generation settings file; level.dat alone is insufficient.
settings_target=W/'data/minecraft/world_gen_settings.dat'
settings_target.parent.mkdir(parents=True,exist_ok=True)
settings_source=D/'world_gen_settings_template.dat'
assert settings_source.is_file(),'Missing required 26+ generation settings template'
shutil.copy2(settings_source,settings_target)
root=parse(gzip.decompress((W/'level.dat').read_bytes()));ld=root['Data'][1]
ld['spawn']=(10,{'pos':(11,[895,int(h[410,895])+1,410]),'dimension':(8,'minecraft:overworld'),'yaw':(5,0.),'pitch':(5,0.)})
ld['difficulty_settings']=(10,{'difficulty':(8,'normal'),'locked':(1,0)})
for k in ['SpawnX','SpawnY','SpawnZ','SpawnAngle','Difficulty','DifficultyLocked']:ld.pop(k,None)
(W/'level.dat').write_bytes(gzip.compress(serialize(root)))
