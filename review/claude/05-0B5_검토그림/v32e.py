import os,sys,collections,numpy as np
from multiprocessing import Pool
B=r"C:\Users\처리\Desktop\베어타이쿤 월드맵"; sys.path.insert(0,B+r"\CLI작업장\Source"); import b31_io as io
D=os.path.dirname(os.path.abspath(__file__)); O=B+r"\CLI작업장\백업\05-0B5"; SN=os.path.join(D,'i30snap'); N=io.REG.names
def work(f):
    ro=open(os.path.join(O,f),'rb').read(); rw=open(os.path.join(SN,f),'rb').read(); rx,rz=map(int,f.split('.')[1:3])
    pair=collections.Counter(); wall=0; hi=[]
    for i in range(1024):
        po,pw=io.payload(ro,i),io.payload(rw,i)
        if po==pw: continue
        _,a=io.parse(po); _,b=io.parse(pw); va=io.chunk_volume(a); vb=io.chunk_volume(b)
        d=va!=vb
        if not d.any(): continue
        ys,zz,xx=np.nonzero(d)
        for y,z,x in zip(ys,zz,xx):
            o,n=N[va[y,z,x]],N[vb[y,z,x]]; pair[(o,n)]+=1
            if o.endswith('_terracotta') and o!='terracotta': wall+=1; hi.append((rx*512+(i%32)*16+int(x),int(y)-64,rz*512+(i//32)*16+int(z)))
    return f,(pair,wall,hi[:5])
if __name__=='__main__':
    fs=sorted(os.listdir(SN))
    with Pool(8) as p: res=p.map(work,fs)
    tot=collections.Counter(); w=0
    for f,(pr,wl,hi) in res:
        tot.update(pr); w+=wl
        if wl: print(f,'색 테라코타 바뀜',wl,hi)
    print('색 테라코타가 바뀐 블록 합',w)
    for (o,n),c in tot.most_common(30): print(f'{o} -> {n}: {c}')
