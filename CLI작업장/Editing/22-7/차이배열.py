"""지금 정본(앞 차수를 쓴 상태) → 새 결과의 차이 목록.  앞 목록과 새 목록 모두 백업 기준이라 칸별로 합쳐 계산.  python 차이배열.py <구간> <앞 폴더> <출력 폴더>"""
import sys, importlib.util; from pathlib import Path; WS=Path(__file__).resolve().parents[2]; sys.path.insert(0,str(WS/'Source'))
import numpy as np, b31_io as io
sp=importlib.util.spec_from_file_location('W',WS/'Source/22-7_배열쓰기.py'); W=importlib.util.module_from_spec(sp); sp.loader.exec_module(W)
n,old,out=sys.argv[1:4]; D=[np.load(WS/f/f'{n}.npz') for f in (old,'QA/22-7')]; R=[]
for d in D: c=d['c'].astype(np.int64); i=W.ids(d['keys']); k=(c[:,0]<<30)|(c[:,2]<<12)|(c[:,1]+64); o=np.argsort(k); R.append((k[o],i[d['b']][o],i[d['a']][o]))
(k0,b0,a0),(k1,b1,a1)=R; u=np.union1d(k0,k1); p0=np.searchsorted(k0,u).clip(0,len(k0)-1); p1=np.searchsorted(k1,u).clip(0,len(k1)-1); h0=k0[p0]==u; h1=k1[p1]==u
both=h0&h1; assert (b0[p0][both]==b1[p1][both]).all(); org=np.where(h0,b0[p0],b1[p1]); now=np.where(h0,a0[p0],org); new=np.where(h1,a1[p1],org); m=now!=new; u,now,new=u[m],now[m],new[m]
ku,inv=np.unique(np.concatenate([now,new]),return_inverse=True); (WS/out).mkdir(parents=True,exist_ok=True)
np.savez_compressed(WS/out/f'{n}.npz',c=np.stack([u>>30,(u&4095)-64,(u>>12)&0x3ffff],1).astype(np.int32),b=inv[:len(u)].astype(np.int16),a=inv[len(u):].astype(np.int16),keys=np.array([io.REG.keys[k] for k in ku])); print(n,'차이',len(u))
