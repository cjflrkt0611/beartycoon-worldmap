from pathlib import Path
import numpy as np,json,copy,zlib,struct,time,gzip,shutil
from nbt_codec import parse,serialize
from scene import volume,STATES,N
P=Path(__file__).resolve().parent.parent;S=P/'Source';W=P/'Minecraft/BearTycoon_E5_Desert';REG=W/'dimensions/minecraft/overworld/region';REG.mkdir(parents=True,exist_ok=True);template=parse((S/'chunk_template.nbt').read_bytes());pal=[]
for state in STATES:
 item={'Name':(8,state.split('[')[0])}
 if '['in state:item['Properties']=(10,{k:(8,v)for k,v in[p.split('=')for p in state.split('[',1)[1][:-1].split(',')]})
 pal.append(item)
def packed(v,bits):
 per=64//bits;v=np.asarray(v).ravel();a=np.pad(v,(0,(-len(v))%per)).reshape(-1,per).astype(np.uint64);return np.bitwise_or.reduce(a<<(np.arange(per,dtype=np.uint64)[None,:]*np.uint64(bits)),axis=1).view(np.int64).tolist()
def chunk(cx,cz):
 v=volume((cx*16,cx*16+16,cz*16,cz*16+16,-64,320));sections=[]
 for sec in range(24):
  ids,inv=np.unique(v[sec*16:sec*16+16].ravel(),return_inverse=True);st={'palette':(9,(10,[pal[int(k)]for k in ids]))}
  if len(ids)>1:st['data']=(12,packed(inv,max(4,(len(ids)-1).bit_length())))
  sections.append({'Y':(1,sec-4),'block_states':(10,st),'biomes':(10,{'palette':(9,(8,['minecraft:desert']))})})
 root=copy.deepcopy(template);root.update({'xPos':(3,cx),'zPos':(3,cz),'yPos':(3,-4),'sections':(9,(10,sections)),'Status':(8,'full'),'isLightOn':(1,0),'Heightmaps':(10,{}),'block_entities':(9,(10,[])),'block_ticks':(9,(10,[])),'fluid_ticks':(9,(10,[])),'structures':(10,{'References':(10,{}),'starts':(10,{})}),'PostProcessing':(9,(9,[(2,[])for _ in range(24)]))})
 for k in ['blending_data','below_zero_retrogen','UpgradeData']:root.pop(k,None)
 return zlib.compress(serialize(root),5)
def write_region(pair):
 rx,rz=pair;out=bytearray(8192);count=0
 for lz in range(32):
  for lx in range(32):
   cx,cz=rx*32+lx,rz*32+lz
   if cx>=N//16 or cz>=N//16:continue
   data=chunk(cx,cz);rec=struct.pack('>I',len(data)+1)+b'\x02'+data;rec+=bytes((-len(rec))%4096);off=len(out)//4096;i=lx+lz*32;out[i*4:i*4+4]=((off<<8)|(len(rec)//4096)).to_bytes(4,'big');out[4096+i*4:4100+i*4]=int(time.time()).to_bytes(4,'big');out.extend(rec);count+=1
 (REG/f'r.{rx}.{rz}.mca').write_bytes(out);return rx,rz,count

def write_all():
 from multiprocessing import get_context
 count=0
 pairs=[(rx,rz)for rz in range((N+511)//512)for rx in range((N+511)//512)]
 with get_context('fork').Pool(4)as pool:
  for rx,rz,n in pool.imap_unordered(write_region,pairs):count+=n;print('REGION',rx,rz,count,flush=True)
 level=parse(gzip.decompress((S/'level_template.dat').read_bytes()));ld=level['Data'][1];spawn=json.loads((P/'settings.json').read_text())['spawn'];ld['LevelName']=(8,W.name);ld['GameType']=(3,1);ld['allowCommands']=(1,1);ld['DayTime']=(4,6000);ld.pop('Player',None);ld['BonusChest']=(1,0);ld['spawn']=(10,{'pos':(11,spawn),'dimension':(8,'minecraft:overworld'),'yaw':(5,-45.),'pitch':(5,0.)});ld['difficulty_settings']=(10,{'difficulty':(8,'normal'),'locked':(1,0)})
 for k in ['SpawnX','SpawnY','SpawnZ','SpawnAngle','Difficulty','DifficultyLocked']:ld.pop(k,None)
 (W/'level.dat').write_bytes(gzip.compress(serialize(level)));dest=W/'data/minecraft/world_gen_settings.dat';dest.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(S/'world_gen_settings_template.dat',dest);print('DONE',count,flush=True)

if __name__=='__main__':write_all()
