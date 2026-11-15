import os, sys, numpy as np
from multiprocessing import Pool
D=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,D)
import v22b as V
io=V.io
def work(a):
    f,src=a
    raw=open(os.path.join(V.O if src=='o' else V.SNAP, f),'rb').read()
    T=np.zeros((512,512),np.int32)
    for i in range(1024):
        cx,cz=i%32,i//32
        try: _,c=io.parse(io.payload(raw,i))
        except Exception: continue
        v=io.chunk_volume(c); idx,top,k=V.ground(v)
        T[cz*16:cz*16+16,cx*16:cx*16+16]=top
    return f,src,T,list(io.REG.names)
if __name__=='__main__':
    jobs=[(f'r.{x}.{z}.mca',s) for x in range(4) for z in range(4) for s in 'ow']
    with Pool(8) as p: res=p.map(work,jobs)
    out={}
    for s in 'ow':
        A=np.empty((2048,2048),dtype=object)
        for f,src,T,names in res:
            if src!=s: continue
            x,z=map(int,f.split('.')[1:3]); nm=np.array(names,dtype=object)
            A[z*512:z*512+512,x*512:x*512+512]=nm[T]
        out[s]=A.astype(str)
    np.savez_compressed(os.path.join(D,'b9','top.npz'),o=out['o'],w=out['w'])
    print('ok')
