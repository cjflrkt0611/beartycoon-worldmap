import struct,zlib,gzip,io,json,math,collections
from pathlib import Path
import numpy as np
from PIL import Image
ROOT=Path(__file__).parent
def read_tag(f,t):
 def u(fmt): return struct.unpack('>'+fmt,f.read(struct.calcsize('>'+fmt)))[0]
 def s(): return f.read(u('H')).decode('utf8')
 if t in (1,2,3,4,5,6): return u({1:'b',2:'h',3:'i',4:'q',5:'f',6:'d'}[t])
 if t==7:return f.read(u('i'))
 if t==8:return s()
 if t==9:
  k=u('B'); return (k,[read_tag(f,k) for _ in range(u('i'))])
 if t==10:
  d={}
  while True:
   k=u('B')
   if not k:return d
   n=s();d[n]=(k,read_tag(f,k))
 if t in (11,12):return [u('i' if t==11 else 'q') for _ in range(u('i'))]
def parse(b):
 f=io.BytesIO(b);t=f.read(1)[0];n=f.read(struct.unpack('>H',f.read(2))[0]);return read_tag(f,t)
def enc(t,v):
 p=lambda fmt,x:struct.pack('>'+fmt,x)
 s=lambda x:p('H',len(x.encode()))+x.encode()
 if t in (1,2,3,4,5,6):return p({1:'b',2:'h',3:'i',4:'q',5:'f',6:'d'}[t],v)
 if t==7:return p('i',len(v))+v
 if t==8:return s(v)
 if t==9:return bytes([v[0]])+p('i',len(v[1]))+b''.join(enc(v[0],x) for x in v[1])
 if t==10:return b''.join(bytes([k])+s(n)+enc(k,x) for n,(k,x) in v.items())+b'\0'
 if t in (11,12):return p('i',len(v))+b''.join(p('i' if t==11 else 'q',x) for x in v)
def val(d,k,default=None):return d[k][1] if k in d else default
def unpack(d,n,minbits):
 pal=val(d,'palette')[1];bits=max(minbits,(len(pal)-1).bit_length());out=np.zeros(n,dtype=np.uint16)
 if len(pal)>1:
  longs=val(d,'data');per=64//bits;mask=(1<<bits)-1
  for i in range(n):out[i]=(longs[i//per]>>(i%per*bits))&mask
 return pal,out
def pack(pal,a,minbits):
 d={'palette':(9,(10 if isinstance(pal[0],dict) else 8,pal))}
 if len(pal)>1:
  bits=max(minbits,(len(pal)-1).bit_length());per=64//bits;ls=[]
  for i in range(0,len(a),per):
   x=sum(int(v)<<(j*bits) for j,v in enumerate(a[i:i+per]));ls.append(x if x<2**63 else x-2**64)
  d['data']=(12,ls)
 return d
def load():
 chunks={}
 for path in (ROOT/'dimensions/minecraft/overworld/region').glob('*.mca'):
  b=path.read_bytes()
  for i in range(1024):
   off=int.from_bytes(b[i*4:i*4+3],'big')*4096
   if not off:continue
   size=int.from_bytes(b[off:off+4],'big');raw=zlib.decompress(b[off+5:off+4+size]);d=parse(raw)
   chunks[(val(d,'xPos'),val(d,'zPos'))]=d
 return chunks
if __name__=='__main__':
 chunks=load();print('chunks',len(chunks),'bounds',min(x for x,z in chunks),max(x for x,z in chunks),min(z for x,z in chunks),max(z for x,z in chunks))
 print('level',parse(gzip.decompress((ROOT/'level.dat').read_bytes())))
 c=chunks[(32,51)];print('chunk keys',c.keys());print('section',val(c,'sections')[1][5])
 counts=collections.Counter()
 for d in chunks.values():
  for s in val(d,'sections')[1]:
   if 'block_states' in s:
    pal,a=unpack(val(s,'block_states'),4096,4)
    for i,n in zip(*np.unique(a,return_counts=True)):counts[val(pal[i],'Name')]+=int(n)
 print(counts)
