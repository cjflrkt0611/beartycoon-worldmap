"""지금 정본에 든 목록(1차합) → 새 목록(합_)의 차이만. 차이.py <이름>... → 합_차_<이름>.npz (전 = 지금 정본, 후 = 새 판)"""
import sys; sys.path.insert(0,'../26-0'); from 공통 import *
for nm in sys.argv[1:]:
    K={}; k=lambda q:K.setdefault(str(q),len(K)); R=[]
    for f in(f'1차합/합_{nm}.npz',f'합_{nm}.npz'):
        d=np.load(f); m=np.array([k(q) for q in d['keys']],np.int32); c=d['c'].astype(np.int64); key=(c[:,0]<<40)+(c[:,2]<<16)+c[:,1]+64; o=np.argsort(key); R.append((key[o],m[d['b']][o],m[d['a']][o]))
    (k0,b0,a0),(k1,b1,a1)=R; al=np.union1d(k0,k1)
    def at(ks,v): i=np.minimum(np.searchsorted(ks,al),len(ks)-1); h=ks[i]==al; return h,v[i]
    h0,A0=at(k0,a0); _,B0=at(k0,b0); h1,A1=at(k1,a1); _,B1=at(k1,b1); both=h0&h1; assert (B0[both]==B1[both]).all(),('원래 다름',int((B0[both]!=B1[both]).sum()))
    b=np.where(h0,A0,B1); a=np.where(h1,A1,B0); m=a!=b; q=al[m]; c=np.stack([q>>40,(q&0xffff)-64,(q>>16)&0xffffff],1).astype(np.int32); np.savez_compressed(f'합_차_{nm}.npz',c=c,b=b[m],a=a[m],keys=np.array(list(K))); print(nm,'옛',len(k0),'새',len(k1),'차이',len(c))
