"""걷기 연결: 목록을 얹기 전·후 한 칸 턱으로 이어진 덩어리 비교. 전에는 한 덩어리였다가 갈라진 곳을 적음.  python 걷기.py x0 x1 z0 z1 <목록 이름>..."""
import sys, importlib.util; from pathlib import Path; WS=Path(__file__).resolve().parents[2]; sys.path.insert(0,str(WS/'Source'))
import numpy as np, b31_io as io; from scipy import sparse; from scipy.sparse.csgraph import connected_components as cc
sp=importlib.util.spec_from_file_location('C',WS/'Source/12-13_공통.py'); C=importlib.util.module_from_spec(sp); sp.loader.exec_module(C)
sp=importlib.util.spec_from_file_location('W',WS/'Source/22-7_배열쓰기.py'); W=importlib.util.module_from_spec(sp); sp.loader.exec_module(W)
x0,x1,z0,z1=map(int,sys.argv[1:5]); Y0=60 if x0>4000 else 40
V=C.load_box(WS/'Editing/22-7/시작리전',x0,x1,z0,z1,Y0,175)
def H(): T=C.tables(); S=~(T['air'][V]|T['plant'][V]|T['fluid'][V]|T['tree'][V]); return np.where(S.any(0),V.shape[0]-1-np.argmax(S[::-1],0),0).astype(int)
def comp(h):
    n=h.size; I=np.arange(n).reshape(h.shape); e=[]
    for a,b,p,q in ((I[1:],I[:-1],h[1:],h[:-1]),(I[:,1:],I[:,:-1],h[:,1:],h[:,:-1])): m=(abs(p-q)<=1)&(p>0)&(q>0); e.append((a[m],b[m]))
    a=np.concatenate([k[0] for k in e]); b=np.concatenate([k[1] for k in e]); return cc(sparse.coo_matrix((np.ones(len(a),bool),(a,b)),(n,n)),directed=False)[1].reshape(h.shape)
h0=H(); c0=comp(h0)
for n in sys.argv[5:]:
    d=np.load(WS/f'QA/22-7/{n}.npz'); c=d['c']; i=W.ids(d['keys']); m=(c[:,1]>=Y0)&(c[:,1]<175)&(c[:,0]>=x0)&(c[:,0]<x1)&(c[:,2]>=z0)&(c[:,2]<z1); q=c[m]; V[q[:,1]-Y0,q[:,2]-z0,q[:,0]-x0]=i[d['a'][m]]
h1=H(); c1=comp(h1); same=(h0==h1)&(h0>0); bad=0
for k in np.argsort(np.bincount(c0[h0>0]))[::-1][:12]:
    m=(c0==k)&same; u,s=np.unique(c1[m],return_counts=True); o=np.argsort(s)[::-1]
    if s.sum()<2000: continue
    print('덩어리',s.sum(),'열 → 뒤에',[int(v) for v in s[o][:5] if v>=60])
    for v in u[o][1:]:
        r=np.argwhere(m&(c1==v))
        if len(r)<60: continue
        bad+=1; print('   갈라짐',len(r),'열 가운데',int(np.median(r[:,1]))+x0,int(np.median(r[:,0]))+z0)
print('갈라진 곳',bad)
