import sys; from 볼거리 import *; n=sys.argv[1]; A=C.load_box(AR,*BB); V=A.copy(); c,b,a=rdl(f'안_{n}.npz'); V[c[:,1]-BB[4],c[:,2]-BB[2],c[:,0]-BB[0]]=a
def fl(V): l,k=ND.label(V!=la.__globals__['AIR'] if 0 else np.array(io.REG.names)[V]!='air',np.ones((3,3,3))); s=np.bincount(l.ravel()); s[0]=0; big=s.argmax(); return l,s,big
l,s_,bg=fl(V); m=(l>0)&(l!=bg); l0,s0,b0=fl(A); print(n,'뜬 칸 전',int(((l0>0)&(l0!=b0)).sum()),'후',int(m.sum()),[(np.argwhere(l==k)[0][[2,0,1]]+[BB[0],BB[4],BB[2]]).tolist()+[int(s_[k])] for k in np.unique(l[m])[:8]])
import scipy.sparse.csgraph as CG
def walk(V):
    G_,idx,st,h=K.graph(V); _,lb=CG.connected_components(G_,directed=True,connection='strong'); mn=int(np.bincount(lb).argmax()); return st,K.reach(G_,idx,int(np.nonzero(lb==mn)[0][0]))
st,(F,Bk)=walk(V); st0,(F0,B0)=walk(A); ok=F&Bk; print('  갇힘',int((F0&~B0).sum()),'→',int((F&~Bk).sum()),'오르내리는 자리 가운데 가장 높은 y(시안 둘레)',[int(np.nonzero(ok[:,z0-BB[2]:z1-BB[2],x0-BB[0]:x1-BB[0]].any((1,2)))[0].max())+BB[4] for x0,x1,z0,z1 in((4934,4958,1922,1996),(4924,4952,1924,1952))])
