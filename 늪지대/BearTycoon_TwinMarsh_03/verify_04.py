from world_edit import *
import hashlib,zipfile
OUT=ROOT/'exports'/'BearTycoon_TwinMarsh_04'
N=json.loads((ROOT/'block_names_04.json').read_text());ids={n:i for i,n in enumerate(N)}
A=np.load(ROOT/'blocks_04.npy',mmap_mode='r');E=np.load(ROOT/'north_04.npy',mmap_mode='r')
count=0;biomes=0;states=0
for path in (OUT/'dimensions/minecraft/overworld/region').glob('*.mca'):
 b=path.read_bytes();occupied=set()
 for i in range(1024):
  off=int.from_bytes(b[4*i:4*i+3],'big');sectors=b[4*i+3]
  if not off:continue
  assert not any(j in occupied for j in range(off,off+sectors));occupied.update(range(off,off+sectors))
  start=off*4096;size=int.from_bytes(b[start:start+4],'big');assert size+4<=sectors*4096;assert b[start+4]==2
  raw=zlib.decompress(b[start+5:start+size+4]);d=parse(raw);cx=val(d,'xPos');cz=val(d,'zPos')
  target=A[:,cz*16:cz*16+16,cx*16:cx*16+16] if cz>=0 else E[:,(cz+16)*16:(cz+17)*16,cx*16:cx*16+16]
  for s in val(d,'sections')[1]:
   sy=val(s,'Y');y=sy*16+64
   if 0<=y<320:
    pal,a=unpack(val(s,'block_states'),4096,4)
    assert int(a.max())<len(pal)
    mapped=np.array([ids[val(p,'Name')] for p in pal],np.uint8)[a].reshape(16,16,16)
    assert np.array_equal(mapped,target[y:y+16]),(cx,cz,sy)
    states+=4096
   if cz>=22:
    pal,idx=unpack(val(s,'biomes'),64,1);assert all(pal[int(j)]=='minecraft:swamp' for j in idx);biomes+=64
  assert val(d,'DataVersion')==4903
  for hm in val(d,'Heightmaps').values():assert len(hm[1])==37
  count+=1
 print('verified',path.name,flush=True)
water=A==ids['minecraft:water'];wet=water.any(axis=0);checks=0
for z,x in zip(*np.where(wet&(np.indices(wet.shape)[0]>=350))):
 bottom=int(np.flatnonzero(water[:,z,x])[0])-1
 assert A[bottom,z,x]==ids['minecraft:mud'],(x,z)
 checks+=1
assert not np.isin(A,[ids['minecraft:green_terracotta'],ids['minecraft:lime_terracotta']]).any()
report=json.loads((ROOT/'changes_04.json').read_text());clear=[]
for ob in report['objects']:
 x,y,z=ob['pos']
 if ob['type']=='hut':
  assert np.all(A[y+65:y+68,z-6,x]==0)
  assert A[y+64,z,x]==ids['minecraft:spruce_planks']
  clear.append({'hut':ob['pos'],'door_clear':True})
 if ob['type']=='hollow_log':
  assert A[y+66,z,x]==0
  clear.append({'hollow_log':ob['pos'],'center_clear':True})
validation={'chunks':count,'compared_blocks':states,'checked_swamp_biome_cells':biomes,'mud_beds_checked':checks,'artificial_lily_blocks':0,'structures':clear,'game_client_tested':False}
(ROOT/'exports'/'validation_04.json').write_text(json.dumps(validation,indent=2))
print(json.dumps(validation),flush=True)
