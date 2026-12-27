"""겉_새.npz 와 지금 정본의 차이 → <이름>.npz (22-7_배열쓰기 꼴). 겉목록.py <이름>. 바탕(겉_지금)과 정본이 다르면 알림"""
import sys; sys.path.insert(0,'../26-0'); from 공통 import *; from collections import Counter
b=(4968-250,4968+251,3493-250,3493+251,-64,160); A=C.load_box(Path(L.AR),*b); d=np.load('겉_새.npz'); V=ids(d['keys'])[d['v']]; e=np.load('겉_지금.npz'); print('정본=바탕',bool((A==ids(e['keys'])[e['v']]).all()))
y,z,x=np.nonzero(V!=A); u,i=np.unique(np.r_[A[y,z,x],V[y,z,x]],return_inverse=True); k=len(y); NM=np.array(io.REG.names+['?'])
np.savez_compressed(f'{sys.argv[1]}.npz',c=np.c_[x+b[0],y+b[4],z+b[2]].astype(np.int32),b=i[:k].astype(np.int32),a=i[k:].astype(np.int32),keys=np.array([io.REG.keys[j] for j in u]))
print('칸',k,'x',x.min()+b[0],x.max()+b[0],'z',z.min()+b[2],z.max()+b[2],'y',y.min()-64,y.max()-64,'리전',sorted({(int(p)>>9,int(r)>>9) for p,r in zip(x+b[0],z+b[2])})); print('바뀌는 옛 블록',Counter(NM[A[y,z,x]]).most_common(30)); print('새 블록',Counter(NM[V[y,z,x]]).most_common(60))
