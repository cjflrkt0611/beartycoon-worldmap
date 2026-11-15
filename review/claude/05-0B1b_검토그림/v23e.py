import os,sys,numpy as np
D=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,D)
import v23b as V; io=V.io
def col(f,x,z,src):
    raw=open(os.path.join(src,f),'rb').read()
    _,c=io.parse(io.payload(raw,((z%512)//16)*32+(x%512)//16)); b=io.chunk_biomes(c); v=io.chunk_volume(c)
    idx,top,k=V.ground(v); g=int(idx[z%16,x%16])-64
    kk=((z%16)//4)*4+(x%16)//4
    return g,[(s*16-64+q*4, io.BIO.names[b[s,q*16+kk]].replace('minecraft:','')) for s in range(24) for q in range(4)]
for nm,src in (('전',V.O),('후',V.SNAP)):
    g,l=col('r.4.7.mca',2221,3767,src)
    runs=[];
    for y,n in l:
        if runs and runs[-1][2]==n: runs[-1][1]=y+3
        else: runs.append([y,y+3,n])
    print(nm,'지면',g,runs)
# 두 리전 전체: 지면 위 windswept 칸 수
for f in ['r.3.7.mca','r.4.7.mca']:
    raw=open(os.path.join(V.SNAP,f),'rb').read(); above=below=0
    for i in range(1024):
        try: _,c=io.parse(io.payload(raw,i))
        except Exception: continue
        b=io.chunk_biomes(c); v=io.chunk_volume(c); idx,top,k=V.ground(v)
        g=idx.reshape(4,4,4,4).max((1,3))  # z4,x4 max ground (index)
        for s in range(24):
            for q in range(4):
                y=s*16+q*4  # index space
                cell=b[s,q*16:(q+1)*16].reshape(4,4)
                w=np.vectorize(lambda a:'windswept' in io.BIO.names[a])(cell)
                above+=int((w&(y+3>=g)).sum()); below+=int((w&(y+3<g)).sum())
    print(f,'windswept 칸 지면 위(포함)',above,'땅속',below)
