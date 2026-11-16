import os,sys,numpy as np,collections
from multiprocessing import Pool
B=r"C:\Users\처리\Desktop\베어타이쿤 월드맵"; sys.path.insert(0,B+r"\CLI작업장\Source"); import b31_io as io
W=B+r"\CLI작업장\월드\BearTycoon_W07_6000\dimensions\minecraft\overworld\region"
def work(f):
    raw=open(os.path.join(W,f),'rb').read(); c=collections.Counter()
    for i in range(1024):
        try: _,ch=io.parse(io.payload(raw,i))
        except Exception: continue
        b=io.chunk_biomes(ch)
        for u,n in zip(*np.unique(b,return_counts=True)):
            nm=io.BIO.names[u]
            if any(k in nm for k in ('badlands','desert','savanna')): c[nm]+=int(n)
    return f,dict(c)
if __name__=='__main__':
    fs=['r.%d.%d.mca'%(x,z) for x in range(4) for z in range(4)]
    with Pool(8) as p:
        for f,c in p.map(work,fs):
            if c: print(f,c)
    print('끝')
