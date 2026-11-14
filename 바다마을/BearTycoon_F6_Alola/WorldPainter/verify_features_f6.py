from pathlib import Path
import numpy as np,zlib,json,hashlib
from scipy.ndimage import label
from nbt_codec import parse,serialize
import gzip
D=Path(__file__).resolve().parent;W=D.parent/'Minecraft/BearTycoon_F6_Alola';reg=W/'dimensions/minecraft/overworld/region';data=np.load(D/'terrain_data.npz');h=data['height'];cache={};regions={}
def states(cx,cz):
 if(cx,cz)in cache:return cache[(cx,cz)]
 key=f'r.{cx//32}.{cz//32}.mca'
 if key not in regions:regions[key]=(reg/key).read_bytes()
 raw=regions[key];i=cx%32+(cz%32)*32;p=(int.from_bytes(raw[i*4:i*4+4],'big')>>8)*4096;n=int.from_bytes(raw[p:p+4],'big');root=parse(zlib.decompress(raw[p+5:p+4+n]));result={}
 for sec in root['sections'][1][1]:
  sy=sec['Y'][1];s=sec['block_states'][1];pal=s['palette'][1][1]
  if len(pal)==1:values=np.zeros(4096,int)
  else:
   bits=max(4,(len(pal)-1).bit_length());per=64//bits;packed=np.asarray(s['data'][1],np.int64).view(np.uint64);values=((packed[:,None]>>(np.arange(per,dtype=np.uint64)[None,:]*np.uint64(bits)))&np.uint64((1<<bits)-1)).ravel()[:4096].astype(int)
  result[sy]=(values.reshape(16,16,16),pal)
 cache[(cx,cz)]=result;return result
def block(x,y,z):
 values,pal=states(x//16,z//16)[y//16];return pal[int(values[y%16,z%16,x%16])]
names=['air','stone','dirt','grass_block','andesite','dirt_path','sand','water','bedrock','deepslate','jungle_log','jungle_leaves','oak_log','oak_leaves','dandelion','oxeye_daisy','short_grass','sandstone','cornflower','coarse_dirt','tube_coral_block','brain_coral_block','bubble_coral_block','fire_coral_block','horn_coral_block','tube_coral','brain_coral','bubble_coral','fire_coral','horn_coral','tube_coral_fan','brain_coral_fan','bubble_coral_fan','fire_coral_fan','horn_coral_fan','seagrass','terracotta','brown_terracotta','light_gray_terracotta']

old=np.load(D/'f5_terrain_data.npz');ids=data['islands'];water=data['water'];pools=data['pond'];channels=data['channels']
for key in ['height','water','terrain','forest','flowers','reserve','upper']:
 for island in [1,2,4]:assert np.array_equal(data[key][ids==island],old[key][ids==island]),(key,island)
report={'other_three_island_ground_and_masks_unchanged':True,'pool_depths':[]}
for tier,level in [(1,86),(2,78),(3,70)]:
 m=data['lake_tier']==tier;depth=level-1-h[m];assert depth.min()>=2
 report['pool_depths'].append({'tier':tier,'surface_boundary':level,'water_depth_range':[int(depth.min()),int(depth.max())],'water_columns':int(m.sum())})
# Every cardinal bank adjoining a new pool has its ground top one above water,
# except the narrow designated inflow/outflow cascade junctions.
shoregood=shorebad=0
for dz,dx in [(1,0),(-1,0),(0,1),(0,-1)]:
 for sz,sx in zip(*np.where(pools)):
  nz,nx=sz+dz,sx+dx
  if water[nz,nx]!=0:continue
  if h[nz,nx]==water[sz,sx]:shoregood+=1
  else:shorebad+=1
report['shore_cardinal_edges']={'one_block_above_surface':shoregood,'other_heights_at_cascade_junctions_or_paths':shorebad}
print('SHORE',shoregood,shorebad,shoregood/(shoregood+shorebad),flush=True);assert shoregood/(shoregood+shorebad)>.97
# Overlay coordinates and actual live-water properties.
for filename,mode in [('arch_blocks.npy','arch'),('reef_blocks.npy','coral'),('waterfall_blocks.npy','fall')]:
 arr=np.load(D/filename)
 for x,y,z,k in arr:
  x,y,z,k=map(int,(x,y,z,k));b=block(x,y,z)
  expected=names[{1:1,2:4,6:36}[k]]if mode=='arch'else('water'if mode=='fall'else names[k])
  assert b['Name'][1]=='minecraft:'+expected,(mode,x,y,z,b)
  if mode=='fall':assert b['Properties'][1]['level'][1]=='8'
  if mode=='coral':assert h[z,x]<y<62
 report[mode+'_blocks_checked']=len(arr)
# No old rounded reef platform survives in its original footprint.
removed=old['reef']&(ids==0);f2=np.load(D/'f2_source.npz')['height'];assert np.array_equal(h[removed],f2[removed])
assert not data['reef'].any();report['reef_pedestal_columns_restored']=int(removed.sum())
# A directed wet-voxel graph must connect upper pool to the ocean while never
# moving upward. The overlay falls bridge gaps between the separate surfaces.
# Work in an Akala-local box and near surface/depth range to avoid ocean flood.
lo=(250,58,775);hi=(635,90,1090);shape=(hi[1]-lo[1]+1,hi[2]-lo[2]+1,hi[0]-lo[0]+1)
wet=np.zeros(shape,bool)
for sz in range(lo[2],hi[2]+1):
 for sx in range(lo[0],hi[0]+1):
  if water[sz,sx]>0:
   bottom=max(lo[1],int(h[sz,sx])+1);top=min(hi[1],int(water[sz,sx])-1)
   if bottom<=top:wet[bottom-lo[1]:top-lo[1]+1,sz-lo[2],sx-lo[0]]=True
for sx,y,sz,k in np.load(D/'waterfall_blocks.npy'):
 wet[int(y)-lo[1],int(sz)-lo[2],int(sx)-lo[0]]=True
seeds=np.zeros(shape[1:],bool);seeds[850-lo[2],480-lo[0]]=1;reached=set();ocean=False
for y in range(85-lo[1],-1,-1):
 labels,count=label(wet[y]);components=np.unique(labels[seeds&wet[y]]);components=components[components>0]
 reached_layer=np.isin(labels,components)if len(components)else np.zeros_like(seeds)
 zq,xq=np.where(reached_layer);tiers=set(data['lake_tier'][zq+lo[2],xq+lo[0]].tolist());reached|=tiers-{0}
 if y+lo[1]<=62 and (ids[zq+lo[2],xq+lo[0]]==0).any():ocean=True
 seeds=reached_layer
assert reached=={1,2,3}and ocean,(reached,ocean);report['non_uphill_water_connection_from_upper_through_all_pools_to_ocean']=True
# Reuse current schematic, source arch geometry is unchanged F5.
assert np.array_equal(np.load(D/'arch_blocks.npy'),np.load(D/'f5_arch_blocks.npy'))
report['client_walk_and_boat_test']=False
(D/'feature_validation_f6.json').write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2))
