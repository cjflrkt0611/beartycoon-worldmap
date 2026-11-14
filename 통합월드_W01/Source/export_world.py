"""Native 26.2 full-volume export. No existing source world is modified."""
from common import *
from concurrent.futures import ProcessPoolExecutor,as_completed
import time,copy,shutil,os
E=D/'Editing';WORLD=D/'Minecraft/BearTycoon_W01_6000';REG=WORLD/'dimensions/minecraft/overworld/region'
def group(a):
 k=(a[:,2].astype(np.int32)//16)*375+a[:,0]//16;idx=np.argsort(k,kind='stable');return {int(k[q[0]]):a[q] for q in np.split(idx,np.flatnonzero(np.diff(k[idx]))+1)} if len(a) else {}
def init():
 global F,PAL,BPAL,MP,BMP,SRC,TR,NAMES,OBJS,TREES,ENT,TICKS,SKIN,NONAIR
 F={n:np.load(E/(n+'.npy'),mmap_mode='r') for n in ['owner','source_x','source_z','height','water','material','biome','road','bridge','forest']}
 PAL=[unplain(p) for p in json.loads((E/'palette.json').read_text(encoding='utf8'))];BPAL=json.loads((E/'biomes.json').read_text());MP={int(k):np.asarray(v,np.uint16) for k,v in json.loads((E/'palette_maps.json').read_text()).items()};BMP={int(k):np.asarray(v,np.uint16) for k,v in json.loads((E/'biome_maps.json').read_text()).items()}
 TR={t['id']:t for t in json.loads((E/'transforms.json').read_text(encoding='utf8'))};SRC={c:(np.load(E/f'Sources/{c}/voxels.npy',mmap_mode='r'),np.load(E/f'Sources/{c}/biome_volume.npy',mmap_mode='r')) for c in SOURCES};NAMES=json.loads((E/'native_names.json').read_text())
 a=np.load(E/'objects.npy');a=a.astype(np.int32);a[:,3]=np.asarray(json.loads((E/'object_map.json').read_text()))[a[:,3]];OBJS=group(a)
 TREES={}
 for x,y,z,ht,kind in np.load(E/'trees.npy'):
  for cz in range((int(z)-5)//16,(int(z)+5)//16+1):
   for cx in range((int(x)-5)//16,(int(x)+5)//16+1):TREES.setdefault(cz*375+cx,[]).append(tuple(map(int,(x,y,z,ht,kind))))
 r=parse((E/'native_entities.nbt').read_bytes());ENT={};TICKS={}
 for key,g in [('block_entities',ENT),('fluid_ticks',TICKS)]:
  for q in r[key][1][1]:g.setdefault((q['z'][1]//16)*375+q['x'][1]//16,[]).append(q)
 SKIN=np.asarray([NAMES[n] for n in ['grass_block','stone','sand','gravel','podzol','mud','snow_block','basalt','terracotta','dirt_path']],np.uint16)
 NONAIR=np.array([p['Name'][1] not in ['minecraft:air','minecraft:cave_air','minecraft:void_air'] for p in PAL])
def local(v,names,blocks=True):
 a=v.ravel();lo=int(a.min());hi=int(a.max())
 if lo==hi:return {'palette':(9,(10 if blocks else 8,[names[lo]]))}
 idx=np.flatnonzero(np.bincount(a));look=np.zeros(int(idx[-1])+1,np.uint16);look[idx]=np.arange(len(idx),dtype=np.uint16)
 return {'palette':(9,(10 if blocks else 8,[names[int(i)] for i in idx])),'data':(12,packed(look[a],max(4 if blocks else 1,(len(idx)-1).bit_length())))}
def scene(cx,cz):
 x0,z0=cx*16,cz*16;s=np.s_[z0:z0+16,x0:x0+16];h=F['height'][s];mat=F['material'][s];water=F['water'][s];owner=F['owner'][s];sy=F['source_z'][s];sx=F['source_x'][s]
 y=np.arange(-64,320,dtype=np.int16)[:,None,None];zz,xx=np.mgrid[:16,:16]
 v=np.where(y<=h,NAMES['stone'],0).astype(np.uint16);v[(y<0)&(v>0)]=NAMES['deepslate'];v[0]=NAMES['bedrock'];skin=SKIN[mat]
 dep=h-y;np.copyto(v,NAMES['dirt'],where=(dep>=1)&(dep<=3)&np.isin(mat,[0,4,9])[None]);np.copyto(v,NAMES['sandstone'],where=(dep>=1)&(dep<5)&(mat==2)[None]);np.copyto(v,skin[None],where=(dep>=0)&(dep<8)&np.isin(mat,[1,7,8])[None]);v[h+64,zz,xx]=skin
 np.copyto(v,NAMES['water'],where=(y>h)&(y<=water))
 # Preserve complete columns, including interiors, fluids, leaves and underground structures.
 for tid in np.unique(owner):
  if tid==0:continue
  t=TR[int(tid)];m=owner==tid;raw=SRC[t['code']][0][sy[m],sx[m]]
  if t['sy']!=1:
   iy=np.rint(62+(np.arange(-64,320)-62)/t['sy']).astype(int)+64;raw=raw[:,iy.clip(0,383)];raw[:,iy>383]=0
  v[:,m]=MP[int(tid)][raw].T
  if t['sy']!=1:
   below=np.where(iy<0)[0]
   for j in below:v[j,m]=NAMES['deepslate']
   v[0,m]=NAMES['bedrock']
 # Narrow postprocessing exceptions: new approach roads, with 3-block head clearance.
 rd=F['road'][s];br=F['bridge'][s]
 for lz,lx in zip(*np.where(rd>-32000)):
  ry=int(rd[lz,lx]);oldh=int(h[lz,lx]);iswater=int(water[lz,lx])>=oldh
  if not br[lz,lx]:
   if not iswater and ry>oldh:v[oldh+64:ry+64,lz,lx]=NAMES['dirt']
   v[ry+64,lz,lx]=NAMES['dark_oak_planks'] if iswater else NAMES['dirt_path']
  v[ry+65:min(384,max(ry+69,oldh+70)),lz,lx]=0
 # Deterministic coherent tree objects span chunk boundaries, never a per-chunk seed pattern.
 for tx,ty,tz,ht,kind in TREES.get(cz*375+cx,[]):
  stem=['oak_log','spruce_log','birch_log','oak_log'][kind];leaf=['oak_leaves','spruce_leaves','birch_leaves','oak_leaves'][kind]
  if kind!=3:
   levels=[(ht-d, max(1,4-d//2)) for d in range(0,7)] if kind==1 else [(ht-3,3),(ht-2,4),(ht-1,4),(ht,3),(ht+1,2)]
   for dy,rad in levels:
    yy=ty+dy
    if yy>=319:continue
    for z in range(max(z0,tz-rad),min(z0+16,tz+rad+1)):
     for x in range(max(x0,tx-rad),min(x0+16,tx+rad+1)):
      if abs(x-tx)+abs(z-tz)>rad+2 or F['owner'][z,x] or F['road'][z,x]>-32000:continue
      if v[yy+64,z-z0,x-x0]==0:v[yy+64,z-z0,x-x0]=NAMES[leaf]
  if x0<=tx<x0+16 and z0<=tz<z0+16:v[ty+64:ty+ht+64,tz-z0,tx-x0]=NAMES[stem]
 # Sparse understory and reeds only where support and headroom are present.
 seed=((xx+x0)*73856093)^((zz+z0)*19349663);new=(owner==0)&(rd<-32000);grass=new&(water<h)&np.isin(mat,[0,4])&(seed%31==0)
 for lz,lx in zip(*np.where(grass)):
  yy=int(h[lz,lx])+65
  if v[yy,lz,lx]==0:v[yy,lz,lx]=NAMES['fern'] if F['forest'][z0+lz,x0+lx] else NAMES['short_grass']
 arr=OBJS.get(cz*375+cx)
 if arr is not None:
  # Stable last-write-wins ordering matters for interiors, windows and road joins.
  for ax,ay,az,k in arr:v[ay+64,az%16,ax%16]=k
 # Remove orphaned two-block plants caused by intentional approach-road clearing.
 names=[p['Name'][1] for p in PAL]
 lower=[i for i,p in enumerate(PAL) if names[i]=='minecraft:sunflower' and p.get('Properties',(10,{}))[1].get('half',(8,''))[1]=='lower'];upper=[i for i,p in enumerate(PAL) if names[i]=='minecraft:sunflower' and p.get('Properties',(10,{}))[1].get('half',(8,''))[1]=='upper']
 for yi,lz,lx in zip(*np.where(np.isin(v,lower+upper))):
  if v[yi,lz,lx] in lower:
   if yi>=383 or v[yi+1,lz,lx] not in upper:v[yi,lz,lx]=0
  elif yi==0 or v[yi-1,lz,lx] not in lower:v[yi,lz,lx]=0
 # Full vertical biome transform, including native custom autumn cells.
 bc=F['biome'][z0+2:z0+16:4,x0+2:x0+16:4];b=np.broadcast_to(bc,(96,4,4)).copy();bo=owner[2::4,2::4];bx=sx[2::4,2::4];bz=sy[2::4,2::4]
 for tid in np.unique(bo):
  if tid==0:continue
  t=TR[int(tid)];m=bo==tid;raw=SRC[t['code']][1][bz[m]//4,bx[m]//4]
  if t['sy']!=1:
   iy=np.rint((62+(np.arange(96)*4-62-62)/t['sy'])+64).astype(int)//4;raw=raw[:,iy.clip(0,95)]
  b[:,m]=BMP[int(tid)][raw].T
 return v,b
def make(cx,cz):
 v,b=scene(cx,cz);sections=[{'Y':(1,n-4),'block_states':(10,local(v[n*16:(n+1)*16],PAL)),'biomes':(10,local(b[n*4:(n+1)*4],BPAL,False))} for n in range(24)]
 top=384-np.argmax(NONAIR[v][::-1],axis=0)
 root={'DataVersion':(3,4903),'xPos':(3,cx),'zPos':(3,cz),'yPos':(3,-4),'Status':(8,'minecraft:full'),'sections':(9,(10,sections)),'isLightOn':(1,0),'Heightmaps':(10,{'WORLD_SURFACE':(12,packed(top,9))}),'block_entities':(9,(10,ENT.get(cz*375+cx,[]))),'block_ticks':(9,(10,[])),'fluid_ticks':(9,(10,TICKS.get(cz*375+cx,[]))),'PostProcessing':(9,(9,[(2,[]) for _ in range(24)])),'structures':(10,{'References':(10,{}),'starts':(10,{})}),'LastUpdate':(4,0),'InhabitedTime':(4,0)}
 return zlib.compress(serialize(root),5),hashlib.sha256(v.astype('<u2').tobytes()+b.astype('<u2').tobytes()).hexdigest()
def region(pair):
 rx,rz=pair;p=REG/f'r.{rx}.{rz}.mca'
 if '--resume' in sys.argv and p.exists() and (D/f'QA/region_done/{rx}_{rz}.json').exists():return [rx,rz,'cached']
 out=bytearray(8192);n=0;checks={}
 for cz in range(rz*32,min(375,rz*32+32)):
  for cx in range(rx*32,min(375,rx*32+32)):
   payload,chash=make(cx,cz);checks[f'{cx},{cz}']=chash;record=struct.pack('>IB',len(payload)+1,2)+payload;record+=bytes(-len(record)%4096);idx=4*((cz%32)*32+cx%32);out[idx:idx+4]=struct.pack('>I',((len(out)//4096)<<8)|len(record)//4096);out[4096+idx:4100+idx]=struct.pack('>I',1793779200);out.extend(record);n+=1
 tmp=p.with_suffix('.partial');tmp.write_bytes(out);tmp.replace(p);meta={'region':[rx,rz],'chunks':n,'bytes':len(out),'sha256':hashlib.sha256(out).hexdigest(),'expected_scene_sha256':checks};savejson(D/f'QA/region_done/{rx}_{rz}.json',meta);return [rx,rz,n]
def metadata():
 WORLD.mkdir(exist_ok=True,parents=True);base=ROOT/SOURCES['TN'][0];r=parse(gzip.decompress((base/'level.dat').read_bytes()));d=r['Data'][1];d.update(LevelName=(8,'BearTycoon W01 | 6000x6000'),BorderCenterX=(6,3000.),BorderCenterZ=(6,3000.),BorderSize=(6,6000.),BorderSizeLerpTarget=(6,6000.),BorderSizeLerpTime=(4,0),BorderSafeZone=(6,0.),BorderWarningBlocks=(6,5.),LastPlayed=(4,int(time.time()*1000)),DayTime=(4,6000),spawn=(10,{'pos':(11,[3130,178,3220]),'dimension':(8,'minecraft:overworld'),'yaw':(5,0.),'pitch':(5,0.)}),DataPacks=(10,{'Enabled':(9,(8,['vanilla','file/twilight_autumn','file/beartycoon_boundary'])),'Disabled':(9,(8,[]))}))
 d['spawn']=(10,{'pos':(11,[3076,170,3214]),'dimension':(8,'minecraft:overworld'),'yaw':(5,-90.),'pitch':(5,0.)})
 d.pop('Player',None);(WORLD/'level.dat').write_bytes(gzip.compress(serialize(r)));target=WORLD/'data/minecraft/world_gen_settings.dat';target.parent.mkdir(exist_ok=True,parents=True);shutil.copy2(base/'data/minecraft/world_gen_settings.dat',target)
 shutil.copytree(ROOT/SOURCES['T'][0]/'datapacks/twilight_autumn',WORLD/'datapacks/twilight_autumn',dirs_exist_ok=True)
 dp=WORLD/'datapacks/beartycoon_boundary';(dp/'data/minecraft/tags/function').mkdir(exist_ok=True,parents=True);(dp/'data/beartycoon/function').mkdir(exist_ok=True,parents=True)
 savejson(dp/'pack.mcmeta',{'pack':{'description':'BearTycoon exact 6000 square play boundary','min_format':[107,1],'max_format':[107,1]}});savejson(dp/'data/minecraft/tags/function/load.json',{'values':['beartycoon:load']});(dp/'data/beartycoon/function/load.mcfunction').write_text('worldborder center 3000 3000\nworldborder set 6000\nworldborder damage buffer 0\n',encoding='utf8')
 # 26.2 reads the border from dimension SavedData, not the legacy level.dat tags.
 border={'center_x':(6,3000.),'center_z':(6,3000.),'damage_per_block':(6,.2),'safe_zone':(6,0.),'warning_blocks':(3,5),'warning_time':(3,15),'size':(6,6000.),'lerp_time':(4,0),'lerp_target':(6,6000.)}
 bp=WORLD/'dimensions/minecraft/overworld/data/minecraft/world_border.dat';bp.parent.mkdir(exist_ok=True,parents=True);bp.write_bytes(gzip.compress(serialize({'DataVersion':(3,4903),'data':(10,border)})))
def main():
 REG.mkdir(exist_ok=True,parents=True);(D/'QA/region_done').mkdir(exist_ok=True,parents=True);metadata()
 jobs=[(x,z) for z in range(12) for x in range(12)]
 if '--region' in sys.argv:jobs=[tuple(map(int,sys.argv[sys.argv.index('--region')+1].split(',')))]
 with ProcessPoolExecutor(max_workers=4,initializer=init) as pool:
  for f in as_completed([pool.submit(region,p) for p in jobs]):print('REGION',*f.result(),flush=True)
 print('EXPORTED regions',len(jobs),'within 6000 x 6000 exactly',flush=True)
if __name__=='__main__':main()
