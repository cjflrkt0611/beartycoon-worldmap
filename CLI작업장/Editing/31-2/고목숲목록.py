"""안_고목숲길.npz − 정본 지금(_고목지금.npz) → 합_고목숲길.npz (쓰기 목록)"""
import sys; sys.path[:0]=['../28-0','../26-0']; from 짓기 import *; from 마무리도구 import *
V,O=rd('안_고목숲길.npz'); A,_=rd('_고목지금.npz'); X0,Y0,Z0=O; S8=np.ones((3,3,3)); NV=Nm(V); ch=V!=A
wl=NV.end(('_leaves','_log','_wood')); lb,k=ND.label(wl,S8); hw=np.zeros(k+1,bool); hw[np.unique(lb[NV.end(('_log','_wood'))])]=1; q=wl&~hw[lb]&ch; V[q]=A[q]
y,z,x=np.nonzero(V!=A); u,i=np.unique(np.r_[A[y,z,x],V[y,z,x]],return_inverse=True); k=len(y); np.savez_compressed('합_고목숲길.npz',c=np.c_[x+X0,y+Y0,z+Z0].astype(np.int32),b=i[:k].astype(np.int32),a=i[k:].astype(np.int32),keys=np.array([io.REG.keys[j] for j in u]))
print('칸',k,'블록 엔티티 자리: 옛',int((Nm(A).isin(BE)&(V!=A)).sum()),'새',int((Nm(V).isin(BE)&(V!=A)).sum()))
