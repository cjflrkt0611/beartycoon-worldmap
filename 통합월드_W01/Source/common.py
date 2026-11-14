from pathlib import Path
import sys,json,gzip,zlib,struct,hashlib
D=Path(__file__).resolve().parents[1]; PROJECT_ROOT=D.parent
ROOT=D/'Inputs' if (D/'Inputs/.complete').exists() else PROJECT_ROOT
sys.path.insert(0,str(D/'Source/.deps'))
import numpy as np
from nbt_codec import parse,serialize
SOURCES={
 'A':('로비마을/v11/Minecraft/BearTycoon_A_v11',2048,1792),
 'B':('바람마을/BearTycoon_B3_Wind/Minecraft/BearTycoon_B3_Wind',1792,1792),
 'C':('엘프마을/BearTycoon_C17_Elf',1440,1536),
 'D':('화산마을/BearTycoon_Volcano_D9_20261103/BearTycoon_D9_Volcano',2000,2000),
 'E':('사막마을/BearTycoon_E5_Desert/Minecraft/BearTycoon_E5_Desert',2304,2304),
 'F':('바다마을/BearTycoon_F7_Sunflowers/Minecraft/BearTycoon_F7_Sunflowers',1536,1536),
 'T':('황혼의 숲/BearTycoon_T08_Twilight',1536,1152),
 'TN':('툰드라지역/TN01/Minecraft/BearTycoon_TN01_Tundra',1280,1024),
 'TM':('늪지대/BearTycoon_TwinMarsh_03/exports/BearTycoon_TwinMarsh_04',1024,1536),
}
SOURCE_OFFSETS={'TM':(0,-256)} # cache (0,0) corresponds to true local (0,-256)
def plain(v):
 if isinstance(v,dict):return {k:plain(a[1]) for k,a in v.items()}
 if isinstance(v,tuple):return [plain(x) for x in v[1]]
 if isinstance(v,bytes):return list(v)
 return v
def key(p):return json.dumps(plain(p),sort_keys=True,separators=(',',':'))
def state(name,**props):
 p={'Name':(8,name if ':' in name else 'minecraft:'+name)}
 if props:p['Properties']=(10,{k:(8,str(v)) for k,v in props.items()})
 return p
def unplain(p):return state(p['Name'],**p.get('Properties',{}))
def decode(bs,n=4096,minimum=4):
 pal=bs['palette'][1][1]
 if len(pal)==1:return np.zeros(n,dtype=np.uint16)
 bits=max(minimum,(len(pal)-1).bit_length());per=64//bits
 w=np.asarray(bs['data'][1],dtype=np.int64).view(np.uint64)
 return ((w[:,None]>>(np.arange(per,dtype=np.uint64)*np.uint64(bits)))&np.uint64((1<<bits)-1)).ravel()[:n].astype(np.uint16)
def packed(v,bits):
 a=np.asarray(v,dtype=np.uint64).ravel();p=64//bits
 a=np.pad(a,(0,-len(a)%p)).reshape(-1,p)
 return np.bitwise_or.reduce(a<<(np.arange(p,dtype=np.uint64)*np.uint64(bits)),axis=1).view(np.int64).tolist()
def chunks(path):
 for rp in sorted((path/'dimensions/minecraft/overworld/region').glob('*.mca')):
  raw=rp.read_bytes()
  for i in range(1024):
   loc=int.from_bytes(raw[i*4:i*4+4],'big');off=loc>>8
   if not off:continue
   pos=off*4096;n=int.from_bytes(raw[pos:pos+4],'big');assert pos+4+n<=len(raw)
   assert raw[pos+4]==2
   yield rp.name,i,parse(zlib.decompress(raw[pos+5:pos+4+n]))
def savejson(path,data):Path(path).write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf8')
