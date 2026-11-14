"""Update only changed chunks in a complete v5 copy, using v9 terrain source."""
from pathlib import Path
import numpy as np,io,struct,zlib,time,copy,json,sys
D=Path(__file__).resolve().parent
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
 if t in [11,12]:
  n=num('i');return np.frombuffer(f.read(n*(4 if t==11 else 8)),dtype='>i4' if t==11 else '>i8').tolist()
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
  o.write(np.asarray(v,dtype='>i4' if t==11 else '>i8').tobytes())
def serialize(root):
 global o
 o=io.BytesIO();put('B',10);string('');write(10,root);return o.getvalue()
