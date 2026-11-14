from world_edit import *
import pickle,copy,shutil,zipfile
OUT=ROOT/'exports'/'BearTycoon_TwinMarsh_04';OUT.mkdir(parents=True,exist_ok=True)
names=json.loads((ROOT/'block_names_04.json').read_text());ids={n:i for i,n in enumerate(names)}
A=np.load(ROOT/'blocks_04.npy',mmap_mode='r');O=np.load(ROOT/'blocks.npy',mmap_mode='r')
with open(ROOT/'chunks.pkl','rb') as f:chunks=pickle.load(f)
def state(n):
 d={'Name':(8,n)};prop={}
 if n.endswith(('_log','_wood','hay_block')):prop={'axis':'y'}
 if n.endswith('grass_block'):prop={'snowy':'false'}
 if n.endswith('_leaves'):prop={'distance':'1','persistent':'true','waterlogged':'false'}
 if n.endswith('water'):prop={'level':'0'}
 if prop:d['Properties']=(10,{k:(8,v) for k,v in prop.items()})
 return d
def longs(a,bits=9):
 per=64//bits;out=[]
 for i in range(0,len(a),per):
  x=sum(int(v)<<(j*bits) for j,v in enumerate(a[i:i+per]));out.append(x if x<2**63 else x-2**64)
 return out
def hm(d,arr):
 # Full array is y=-64..255; heightmap stores the first free block above.
 passable=[ids[n] for n in names if n.endswith(('air','short_grass','fern','pink_petals','lily_pad'))]
 solid=~np.isin(arr,passable+[ids['minecraft:water']])
 nonair=arr!=0;blocking=~np.isin(arr,passable)
 heights={}
 for key,mask in [('WORLD_SURFACE',nonair),('OCEAN_FLOOR',solid),('MOTION_BLOCKING',blocking),('MOTION_BLOCKING_NO_LEAVES',blocking&~np.isin(arr,[i for i,n in enumerate(names) if n.endswith('_leaves')]))]:
  heights[key]=(12,longs((320-np.argmax(mask[::-1],axis=0)).flatten()))
 d['Heightmaps']=(10,heights)
 d['isLightOn']=(1,0)
 for s in val(d,'sections')[1]:s.pop('SkyLight',None);s.pop('BlockLight',None)
def replace(d,arr,old=None,swamp=False):
 sections=val(d,'sections')[1]
 for s in sections:
  sy=val(s,'Y');y=sy*16+64
  if 0<=y<320:
   new=arr[y:y+16].flatten()
   changed=np.ones(4096,bool) if old is None else (new!=old[y:y+16].flatten())
   if changed.any():
    pal,indices=unpack(val(s,'block_states'),4096,4);pal=copy.deepcopy(pal)
    for i in np.unique(new[changed]):
     p=state(names[int(i)])
     try:idx=pal.index(p)
     except ValueError:idx=len(pal);pal.append(p)
     indices[changed&(new==i)]=idx
    s['block_states']=(10,pack(pal,indices,4))
  if swamp:s['biomes']=(10,{'palette':(9,(8,['minecraft:swamp']))})
 hm(d,arr)
changed_count=0
for (cx,cz),d in chunks.items():
 a=A[:,cz*16:cz*16+16,cx*16:cx*16+16];o=O[:,cz*16:cz*16+16,cx*16:cx*16+16]
 # Swamp biome transition follows the foot of the mountains at z=352.
 if not np.array_equal(a,o) or cz>=22:
  replace(d,a,o,cz>=22);changed_count+=1
print('updated chunks',changed_count,flush=True)
# Complete the northern rear slopes in a 256-block extension.
terrain=np.isin(O[:,:20,:],[ids['minecraft:'+n] for n in ['stone','andesite','grass_block','dirt','mud']])
edgeH=319-np.argmax(terrain[::-1],axis=0)-64
E=np.zeros((320,256,1024),np.uint8);zs,xs=np.indices((256,1024));distance=256-zs
w=np.clip(1-distance/224,0,1);blend=w*w*(3-2*w)
noise=2*np.sin(xs*.025+zs*.018)+1.5*np.cos(xs*.057-zs*.021)
base=72+noise
height=np.rint(base+(edgeH[0][None,:]-base)*blend+noise*np.sin(np.pi*blend)).astype(int)
height[-1]=edgeH[0]
for j in range(320):
 y=j-64;E[j][height>=y]=ids['minecraft:deepslate'] if y<0 else ids['minecraft:stone']
 for delta,n in [(0,'grass_block'),(1,'dirt'),(2,'dirt'),(3,'dirt')]:E[j][height-delta==y]=ids['minecraft:'+n]
E[0:2]=ids['minecraft:bedrock']
rng=np.random.default_rng(4026)
for _ in range(420):
 x=int(rng.integers(7,1017));z=int(rng.integers(7,249));h=int(height[z,x]);trunk=int(rng.integers(6,11));crown=int(rng.integers(3,6))
 for y in range(h+1,h+trunk+1):E[y+64,z,x]=ids['minecraft:oak_log']
 for y in range(h+trunk-3,h+trunk+4):
  radius=max(1,round(crown*math.sqrt(max(.1,1-((y-h-trunk)/4)**2))))
  for oz in range(-radius,radius+1):
   for ox in range(-radius,radius+1):
    if ox*ox+oz*oz<=radius*radius+1 and E[y+64,z+oz,x+ox]==0:E[y+64,z+oz,x+ox]=ids['minecraft:oak_leaves']
template=next(iter(chunks.values()))
for cz in range(-16,0):
 for cx in range(64):
  d=copy.deepcopy(template);d['xPos']=(3,cx);d['zPos']=(3,cz);d['block_entities']=(9,(10,[]));d['block_ticks']=(9,(10,[]));d['fluid_ticks']=(9,(10,[]))
  a=E[:,(cz+16)*16:(cz+17)*16,cx*16:cx*16+16]
  replace(d,a)
  for s in val(d,'sections')[1]:s['biomes']=(10,{'palette':(9,(8,['minecraft:forest']))})
  chunks[(cx,cz)]=d
np.save(ROOT/'north_04.npy',E)
print('north extended',len(chunks),flush=True)
reg=OUT/'dimensions/minecraft/overworld/region';reg.mkdir(parents=True,exist_ok=True)
groups=collections.defaultdict(list)
for (cx,cz),d in chunks.items():groups[(cx//32,cz//32)].append((cx,cz,d))
for (rx,rz),group in groups.items():
 header=bytearray(8192);body=bytearray();sector=2
 for cx,cz,d in sorted(group,key=lambda c:(c[1]%32)*32+c[0]%32):
  b=zlib.compress(b'\x0a\0\0'+enc(10,d));record=struct.pack('>I',len(b)+1)+b'\x02'+b;size=(len(record)+4095)//4096
  idx=(cz%32)*32+cx%32;header[idx*4:idx*4+4]=sector.to_bytes(3,'big')+bytes([size]);body+=record+b'\0'*(size*4096-len(record));sector+=size
 (reg/f'r.{rx}.{rz}.mca').write_bytes(header+body)
 print('saved region',rx,rz,len(group),flush=True)
shutil.copytree(ROOT/'data',OUT/'data',dirs_exist_ok=True)
level=parse(gzip.decompress((ROOT/'level.dat').read_bytes()));val(level,'Data')['LevelName']=(8,'BearTycoon - Twin Peaks & Marsh 04')
(OUT/'level.dat').write_bytes(gzip.compress(b'\x0a\0\0'+enc(10,level)))
shutil.copy(ROOT/'changes_04.json',OUT.parent/'changes_04.json')
print('export complete',str(OUT),flush=True)
