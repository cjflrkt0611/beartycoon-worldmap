"""새_피라미드안.npz 와 정본의 차이 → 27-0_빛의우물.npz (22-7_배열쓰기 꼴), 블록 엔티티 자리 json"""
import sys,json; sys.path.insert(0,'../26-0'); from 공통 import *
E2=Path(__file__).resolve().parent; b=(4968-170,4968+171,3493-170,3493+171,-64,200); A=C.load_box(Path(L.AR),*b); a0=np.load(E2/'지금2_피라미드.npz'); print('정본=바탕',bool((A==ids(a0['keys'])[a0['v']]).all()))
d=np.load(E2/'새_피라미드안.npz'); V=ids(d['keys'])[d['v']]; y,z,x=np.nonzero(V!=A); u,i=np.unique(np.r_[A[y,z,x],V[y,z,x]],return_inverse=True); k=len(y)
np.savez_compressed(E2/'27-0_빛의우물.npz',c=np.c_[x+b[0],y+b[4],z+b[2]].astype(np.int32),b=i[:k].astype(np.int32),a=i[k:].astype(np.int32),keys=np.array([io.REG.keys[j] for j in u]))
NM=np.array(io.REG.names+['?']); q=np.isin(NM[V],['decorated_pot','campfire','soul_campfire'])&(V!=A); json.dump([[int(c+b[0]),int(a+b[4]),int(e+b[2]),str(NM[V[a,e,c]])] for a,e,c in np.argwhere(q)],open(E2/'_엔티티자리.json','w')); print('칸',k,'리전',sorted({(int(p)>>9,int(r)>>9) for p,r in zip(x+b[0],z+b[2])}),'엔티티',int(q.sum()),'없앤 상자',int(((NM[A]=='chest')&(V!=A)).sum()))
