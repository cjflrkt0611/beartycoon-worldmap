import os,sys
D=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,D)
import v22b as V; io=V.io
pts=[(1600,1550),(546,1444),(1250,980),(1075,1300),(1000,471),(892,236),(272,631),(170,1789),(1820,1905),(1900,1350),(760,2090)]
for x,z in pts:
    f=f'r.{x//512}.{z//512}.mca'; raw=open(os.path.join(V.SNAP,f),'rb').read()
    cx,cz=(x%512)//16,(z%512)//16; _,c=io.parse(io.payload(raw,cz*32+cx)); v=io.chunk_volume(c)
    idx,top,k=V.ground(v); lx,lz=x%16,z%16
    print(x,z,'지면Y',int(idx[lz,lx])-64,io.REG.names[top[lz,lx]])
