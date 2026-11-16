import os,sys,numpy as np
from multiprocessing import Pool
B=r"C:\Users\처리\Desktop\베어타이쿤 월드맵"; sys.path.insert(0,B+r"\CLI작업장\Source"); import b31_io as io
O=os.path.join(B,'CLI작업장','백업','06-6'); SN=os.path.join(os.path.dirname(os.path.abspath(__file__)),'m34snap')
def cnt(p):
    raw=open(p,'rb').read(); r=np.zeros(4,np.int64)
    for i in range(1024):
        try: _,c=io.parse(io.payload(raw,i))
        except Exception: continue
        v=io.chunk_volume(c); N=io.REG.names
        lv=np.isin(v,[j for j,n in enumerate(N) if 'leaves' in n]); lg=np.isin(v,[j for j,n in enumerate(N) if n.endswith('_log') or n.endswith('_wood')])
        r+=[lv.sum(),lg.sum(),0,0]
    return r
def work(f): return f,cnt(os.path.join(O,f)),cnt(os.path.join(SN,f))
if __name__=='__main__':
    with Pool(8) as p: res=p.map(work,sorted(os.listdir(SN)))
    a=sum(r[1] for r in res); b=sum(r[2] for r in res); print('잎 전/후',a[0],b[0],'통나무 전/후',a[1],b[1])
    for f,x,y in res:
        if x[0]!=y[0] or x[1]!=y[1]: print(f,'잎',int(y[0]-x[0]),'통나무',int(y[1]-x[1]))
