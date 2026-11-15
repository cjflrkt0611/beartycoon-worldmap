import os,sys,numpy as np
D=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,D)
import v23b as V; io=V.io
# 표면 바이옴 4칸 지도 X1536-2559, Z3584-4095
G=np.empty((128,256),dtype=object)
for rx,f in ((0,'r.3.7.mca'),(1,'r.4.7.mca')):
    raw=open(os.path.join(V.SNAP,f),'rb').read()
    for i in range(1024):
        cx,cz=i%32,i//32
        _,c=io.parse(io.payload(raw,i)); b=io.chunk_biomes(c); v=io.chunk_volume(c); idx,top,k=V.ground(v)
        for qz in range(4):
            for qx in range(4):
                g=int(idx[qz*4:qz*4+4,qx*4:qx*4+4].max())+1; s=min(g//16,23); q=(g%16)//4
                G[cz*4+qz, rx*128+cx*4+qx]=io.BIO.names[b[s,q*16+qz*4+qx]].replace('minecraft:','')
def edge(a,b,xlo,xhi):
    out=[]
    for r in range(128):
        z=3584+r*4; row=G[r]; pos=[1536+c*4 for c in range((xlo-1536)//4,(xhi-1536)//4) if row[c]==a and row[c+1]==b]
        out.append((z,pos))
    return out
for a,b,lo,hi in (('meadow','forest',1960,2140),('forest','plains',2150,2320),('forest','swamp',1960,2320)):
    print(a,'|',b)
    for z,p in edge(a,b,lo,hi):
        if p and 3640<=z<=4000: print(' ',z,p)
np.save(os.path.join(D,'b10','G.npy'),G)
