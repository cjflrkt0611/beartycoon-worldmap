import struct,zlib,gzip,zipfile,json,collections,hashlib
from pathlib import Path
import numpy as np
OUT=Path(__file__).parent/'tree_analysis'; OUT.mkdir(exist_ok=True)
class NBT:
 def __init__(self,b): self.b=b; self.p=0
 def take(self,n): r=self.b[self.p:self.p+n]; self.p+=n; return r
 def num(self,f): return struct.unpack('>'+f,self.take(struct.calcsize('>'+f)))[0]
 def string(self): return self.take(self.num('H')).decode('utf8')
 def tag(self,t):
  if t in range(1,7): return self.num({1:'b',2:'h',3:'i',4:'q',5:'f',6:'d'}[t])
  if t==7:return self.take(self.num('i'))
  if t==8:return self.string()
  if t==9:
   sub=self.num('B'); return [self.tag(sub) for _ in range(self.num('i'))]
  if t==10:
   r={}
   while True:
    sub=self.num('B')
    if sub==0:return r
    name=self.string();r[name]=self.tag(sub)
  if t in (11,12):return np.frombuffer(self.take(self.num('i')*(4 if t==11 else 8)),dtype='>i4' if t==11 else '>u8').copy()
  raise ValueError(t)
 def root(self): t=self.num('B'); self.string(); return self.tag(t)
def run(path):
 label='winter' if 'winter' in path.name else 'summer'; counts=collections.Counter(); heights=collections.Counter(); blocks={}; versions=collections.Counter(); chunks=0; entities=[]
 with zipfile.ZipFile(path) as z:
  level=NBT(gzip.decompress(z.read(next(n for n in z.namelist() if n.endswith('/level.dat'))))).root()
  print(label,'version',level['Data'].get('Version'))
  for name in z.namelist():
   if '/region/' not in name or not name.endswith('.mca'):continue
   region=z.read(name)
   for ci in range(1024):
    off=int.from_bytes(region[ci*4:ci*4+3],'big')*4096
    if not off:continue
    length=int.from_bytes(region[off:off+4],'big'); codec=region[off+4]; payload=region[off+5:off+4+length]
    root=NBT(zlib.decompress(payload) if codec==2 else gzip.decompress(payload) if codec==1 else payload).root(); version=root.get('DataVersion',0); versions[version]+=1
    c=root.get('Level',root);cx=c['xPos'];cz=c['zPos'];chunks+=1; entities.extend(c.get('TileEntities',c.get('block_entities',[])))
    for sec in c.get('Sections',c.get('sections',[])):
     bs=sec.get('block_states',{}); palette=sec.get('Palette',bs.get('palette',[])); data=sec.get('BlockStates',bs.get('data'))
     if not palette:continue
     names=[p['Name'] for p in palette]; bits=max(4,(len(names)-1).bit_length())
     if data is None:idx=np.zeros(4096,dtype=np.uint16)
     else:
      data=data.astype(np.uint64); k=np.arange(4096,dtype=np.uint64)
      if version>=2529:
       per=64//bits;idx=((data[k//per]>>((k%per)*bits))&((1<<bits)-1)).astype(np.uint16)
      else:
       pos=k*bits; padded=np.append(data,np.uint64(0)); idx=((padded[pos//64]>>(pos%64))|np.where(pos%64+bits>64,padded[pos//64+1]<<((64-pos%64)%64),np.uint64(0)))&((1<<bits)-1);idx=idx.astype(np.uint16)
     unique,ct=np.unique(idx,return_counts=True)
     for pi,n in zip(unique,ct): counts[names[pi]]+=int(n)
     for pi in unique:
      material=names[pi]
      if material in ('minecraft:air','minecraft:cave_air','minecraft:bedrock','minecraft:dirt','minecraft:grass_block','minecraft:stone','minecraft:water'):continue
      locs=np.flatnonzero(idx==pi)
      for loc in locs:
       y=int(sec['Y'])*16+int(loc)//256;heights[y]+=1
       blocks[(cx*16+int(loc)%16,y,cz*16+(int(loc)//16)%16)]=palette[int(pi)]
  print(label,'chunks',chunks,'counts',counts.most_common(35),'heights',heights.most_common(15))
  result={'source':path.name,'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'version':level['Data'].get('Version'),'data_versions':dict(versions),'chunks':chunks,'counts':dict(counts),'heights':dict(heights),'block_entities':entities,'blocks':[[*p,state] for p,state in blocks.items()]}
  (OUT/(label+'_raw.json')).write_text(json.dumps(result,ensure_ascii=False),encoding='utf8')
for p in Path.home().joinpath('Downloads').glob('vegetation-pack*free-sample.zip'):run(p)
