"""안_숲마을.npz(시안) − 바탕(_자리.npz) → 합_숲마을.npz(쓰기 목록) + 엔티티 자리"""
import sys,json; sys.path[:0]=['../28-0','../26-0']; from 짓기 import *; from 마무리도구 import *
V,O=rd('안_숲마을.npz'); d=np.load('../31-1/_자리.npz'); o=d['o']; X0,Y0,Z0=O; A=ids(d['keys'])[d['v'][:V.shape[0],Z0-o[2]:Z0-o[2]+V.shape[1],X0-o[0]:X0-o[0]+V.shape[2]]]
y,z,x=np.nonzero(V!=A); u,i=np.unique(np.r_[A[y,z,x],V[y,z,x]],return_inverse=True); k=len(y); np.savez_compressed('합_숲마을.npz',c=np.c_[x+X0,y+Y0,z+Z0].astype(np.int32),b=i[:k].astype(np.int32),a=i[k:].astype(np.int32),keys=np.array([io.REG.keys[j] for j in u]))
N=Nm(V); q=(N.isin(BE)|N.end(('_bed','_sign','_banner')))&(V!=A); E=[[int(c+X0),int(a+Y0),int(e+Z0),str(NM[V[a,e,c]])] for a,e,c in np.argwhere(q)]; json.dump(E,open('_숲마을_엔티티.json','w')); print('칸',k,'엔티티',collections.Counter(e[3] for e in E),'옛 엔티티 자리',int(((Nm(A).isin(BE))&(V!=A)).sum()))
