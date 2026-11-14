"""Update only changed chunks in a complete v5 copy, using v11 terrain source."""
from pathlib import Path
import numpy as np,io,struct,zlib,time,copy,json,sys
D=Path(__file__).resolve().parent;world=Path(sys.argv[1])
def num(c):return struct.unpack('>'+c,f.read(struct.calcsize('>'+c)))[0]
def st():return f.read(num('H')).decode('utf-8')
def read(t):
 if t in range(1,7):return num({1:'b',2:'h',3:'i',4:'q',5:'f',6:'d'}[t])
 if t==7:return f.read(num('i'))
 if t==8:return st()
 if t==9:
  sub=num('B');return (sub,[read(sub) for _ in range(num('i'))])
 if t==10:
  d={}
  while True:
   k=num('B')
   if k==0:return d
   name=st();d[name]=(k,read(k))
 if t in [11,12]:return [num('i' if t==11 else 'q') for _ in range(num('i'))]
 raise ValueError(t)

def parse(data):
 global f
 f=io.BytesIO(data);t=num('B');st();return read(t)
# Same NBT encoding as the source map; signed numeric and padded long arrays.
o=io.BytesIO()
def put(c,v):o.write(struct.pack('>'+c,v))
def string(v):
 b=v.encode();put('H',len(b));o.write(b)
def write(t,v):
 if t in range(1,7):put({1:'b',2:'h',3:'i',4:'q',5:'f',6:'d'}[t],v)
 elif t==7:put('i',len(v));o.write(v)
 elif t==8:string(v)
 elif t==9:
  sub,arr=v;put('B',sub);put('i',len(arr))
  for a in arr:write(sub,a)
 elif t==10:
  for k,(typ,a) in v.items():put('B',typ);string(k);write(typ,a)
  put('B',0)
 elif t in [11,12]:
  put('i',len(v))
  for a in v:put('i' if t==11 else 'q',a)
def serialize(root):
 global o
 o=io.BytesIO();put('B',10);string('');write(10,root);return o.getvalue()
old=np.load(D/'old_data.npz')
oldheight=old['height'];oldwater=old['water']
oldtc=np.array(__import__('PIL.Image',fromlist=['Image']).open(D/'old_terrain_classes.png'))
a=np.load(D/'terrain_data.npz');height=a['height'];water=a['water'];terrain=np.array(__import__('PIL.Image',fromlist=['Image']).open(D/'terrain_classes.png'));forest=np.array(__import__('PIL.Image',fromlist=['Image']).open(D/'forest_mask.png'))
# Obtain required ancillary schema from a real chunk in the same exported world.
template=None
for rp in sorted((world/'dimensions/minecraft/overworld/region').glob('*.mca')):
 raw=rp.read_bytes()
 for i in range(1024):
  loc=int.from_bytes(raw[i*4:i*4+4],'big');off=loc>>8
  if off:
   p=off*4096;n=int.from_bytes(raw[p:p+4],'big');template=parse(zlib.decompress(raw[p+5:p+4+n]));break
 if template is not None:break
names=['air','stone','dirt','grass_block','andesite','dirt_path','gravel','water','bedrock','deepslate','oak_log','oak_leaves']
pal=[]
for name in names:
 item={'Name':(8,'minecraft:'+name)}
 if name=='oak_log':item['Properties']=(10,{'axis':(8,'y')})
 if name=='oak_leaves':item['Properties']=(10,{'distance':(8,'1'),'persistent':(8,'true')})
 if name=='grass_block':item['Properties']=(10,{'snowy':(8,'false')})
 pal.append(item)
def make(cx,cz):
 x0,z0=cx*16,cz*16;top=np.floor(height[z0:z0+16,x0:x0+16]).astype(int);tc=terrain[z0:z0+16,x0:x0+16];wl=water[z0:z0+16,x0:x0+16];yy=np.arange(-64,320)[:,None,None]
 v=np.where(yy<=top[None],1,0).astype(np.uint8);v[(yy<0)&(v>0)]=9
 grass=(tc==0)|(tc==3)
 v[(yy<=top[None])&(yy>=(top-2)[None])&grass[None]]=2
 for kind,state in [(0,3),(1,1),(2,4),(3,5),(4,6)]:
  zz,xx=np.where(tc==kind);v[top[zz,xx]+64,zz,xx]=state
 v[(yy>top[None])&(yy<wl[None])&(wl[None]>0)]=7
 v[0,:,:]=8
 rng=np.random.default_rng(cx*9719+cz*1709+6157)
 for _ in range(3):
  lx,lz=map(int,rng.integers(3,13,2))
  if forest[z0+lz,x0+lx]==0 or tc[lz,lx]!=0:continue
  base=int(top[lz,lx])+65;th=int(rng.integers(4,7))
  if base+th+2>=384:continue
  for dy in range(th-2,th+2):
   r=2 if dy<th else 1
   for dz in range(-r,r+1):
    for dx in range(-r,r+1):
     if abs(dx)+abs(dz)<=r+1 and v[base+dy,lz+dz,lx+dx]==0:v[base+dy,lz+dz,lx+dx]=11
  v[base:base+th,lz,lx]=10
 sections=[]
 for sec in range(24):
  values=v[sec*16:(sec+1)*16].ravel();unique,inv=np.unique(values,return_inverse=True)
  state={'palette':(9,(10,[pal[int(k)] for k in unique]))}
  if len(unique)>1:
   bits=max(4,(len(unique)-1).bit_length());per=64//bits;pad=(-4096)%per
   iv=np.pad(inv,(0,pad)).reshape(-1,per).astype(np.uint64)
   packed=np.bitwise_or.reduce(iv<<np.arange(per,dtype=np.uint64)[None,:]*np.uint64(bits),axis=1)
   state['data']=(12,packed.view(np.int64).tolist())
  sections.append({'Y':(1,sec-4),'block_states':(10,state),'biomes':(10,{'palette':(9,(8,['minecraft:plains']))})})
 root=copy.deepcopy(template);root.update({'xPos':(3,cx),'zPos':(3,cz),'yPos':(3,-4),'sections':(9,(10,sections)),'Status':(8,'full'),'isLightOn':(1,0),'Heightmaps':(10,{}),'block_entities':(9,(10,[])),'block_ticks':(9,(10,[])),'fluid_ticks':(9,(10,[])),'structures':(10,{'References':(10,{}),'starts':(10,{})}),'PostProcessing':(9,(9,[(2,[]) for _ in range(24)]))})
 return zlib.compress(serialize(root))
repairs=[]
for rz in range(4):
 for rx in range(4):
  rp=world/'dimensions/minecraft/overworld/region'/f'r.{rx}.{rz}.mca';raw=bytearray(rp.read_bytes() if rp.exists() else bytes(8192));changed=False
  for lz in range(32):
   for lx in range(32):
    cx,cz=rx*32+lx,rz*32+lz
    if cx>=128 or cz>=112:continue
    i=lx+lz*32
    sl=np.s_[cz*16:cz*16+16,cx*16:cx*16+16]
    different=(np.max(abs(height[sl]-oldheight[sl]))>.01 or np.any(terrain[sl]!=oldtc[sl]) or np.any(water[sl]!=oldwater[sl]))
    present=int.from_bytes(raw[i*4:i*4+4],'big')>>8
    if present and not different:continue
    data=make(cx,cz);record=struct.pack('>I',len(data)+1)+b'\x02'+data;record+=bytes((-len(record))%4096)
    off=len(raw)//4096;sz=len(record)//4096;assert sz<256
    raw[i*4:i*4+4]=((off<<8)|sz).to_bytes(4,'big');raw[4096+i*4:4100+i*4]=int(time.time()).to_bytes(4,'big');raw.extend(record);changed=True;repairs.append([cx,cz])
  if changed:rp.write_bytes(raw)
(D/'chunk_updates_final.json').write_text(json.dumps({'updated_count':len(repairs),'updated_chunks':repairs,'method':'changed chunks rebuilt from v11 terrain; unchanged chunks preserved; simple oaks within painted woodland'},indent=2))
print('Updated changed chunks',len(repairs))

# Compact region files: remove obsolete records, preserve all live chunk payloads.
for rp in sorted((world/'dimensions/minecraft/overworld/region').glob('*.mca')):
 raw=rp.read_bytes();out=bytearray(8192);out[4096:8192]=raw[4096:8192]
 for i in range(1024):
  loc=int.from_bytes(raw[i*4:i*4+4],'big');off=loc>>8
  if not off:continue
  pos=off*4096;n=int.from_bytes(raw[pos:pos+4],'big');record=raw[pos:pos+4+n];record+=bytes((-len(record))%4096)
  newoff=len(out)//4096;out[i*4:i*4+4]=((newoff<<8)|(len(record)//4096)).to_bytes(4,'big');out.extend(record)
 rp.write_bytes(out)
import gzip
level=world/'level.dat';root=parse(gzip.decompress(level.read_bytes()));root['Data'][1]['LevelName']=(8,'BearTycoon_A_v11');root['Data'][1]['GameType']=(3,1);root['Data'][1]['allowCommands']=(1,1);level.write_bytes(gzip.compress(serialize(root)))
