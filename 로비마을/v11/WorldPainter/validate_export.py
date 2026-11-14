from pathlib import Path
import sys,zlib,struct,io,json
import numpy as np
folder=Path(sys.argv[1]);D=Path(__file__).resolve().parent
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

def parse(raw):
 global f
 f=io.BytesIO(raw);typ=num('B');st();return read(typ)
def block(chunk,x,y,z):
 x,y,z=int(x),int(y),int(z)
 for sec in chunk['sections'][1][1]:
  if sec['Y'][1]!=y//16:continue
  states=sec['block_states'][1];palette=states['palette'][1][1]
  if 'data' not in states:return palette[0]['Name'][1]
  bits=max(4,(len(palette)-1).bit_length());per=64//bits;i=(y%16)*256+(z%16)*16+x%16
  vals=states['data'][1];v=((vals[i//per]&((1<<64)-1))>>((i%per)*bits))&((1<<bits)-1)
  return palette[v]['Name'][1]
 return 'minecraft:air'
height=np.load(D/'terrain_data.npz')['height'];coverage=np.zeros((112,128),bool);count=0;badcoords=[];groundbad=[];samples=[]
for region in sorted((folder/'dimensions/minecraft/overworld/region').glob('r.*.*.mca')):
 _,rx,rz,_=region.name.split('.');rx,rz=int(rx),int(rz);raw=region.read_bytes()
 for i in range(1024):
  cx=rx*32+i%32;cz=rz*32+i//32;loc=int.from_bytes(raw[i*4:i*4+4],'big');off=loc>>8;sz=loc&255
  if not off:continue
  assert (off+sz)*4096<=len(raw);pos=off*4096;n=int.from_bytes(raw[pos:pos+4],'big');assert n+4<=sz*4096 and raw[pos+4]==2
  dat=zlib.decompress(raw[pos+5:pos+4+n]);assert dat[0]==10
  actual=[]
  for key in [b'\x03\x00\x04xPos',b'\x03\x00\x04zPos']:
   k=dat.find(key);assert k>=0;actual.append(struct.unpack('>i',dat[k+len(key):k+len(key)+4])[0])
  if actual!=[cx,cz]:badcoords.append([cx,cz,actual])
  if 0<=cx<128 and 0<=cz<112:
   coverage[cz,cx]=True;count+=1
   if (cx%8==0 and cz%8==0) or (cx==92 and cz in range(64,96)):
    chunk=parse(dat);x=cx*16+4;z=cz*16+6;y=int(height[z,x])-2;material=block(chunk,x,y,z)
    samples.append([x,y,z,material])
    if material in ['minecraft:air','minecraft:cave_air','minecraft:water']:groundbad.append(samples[-1])
missing=[[int(cx),int(cz)] for cz,cx in np.argwhere(~coverage)]
report={'expected_chunks':14336,'present_chunks':int(coverage.sum()),'missing_count':len(missing),'missing_chunks':missing,'coordinate_mismatches':badcoords,'ground_checks':len(samples),'ground_mismatches':groundbad,'previous_screenshot_chunk_92_64_present':bool(coverage[64,92]),'all_checks_pass':not(missing or badcoords or groundbad)}
(D/'export_validation_final.json').write_text(json.dumps(report,indent=2));print({k:v for k,v in report.items() if k not in ['missing_chunks','ground_mismatches']});print('ground failures',groundbad[:5]);assert report['all_checks_pass']
