"""새벽녘: 새로 공기와 닿게 된 물(옆·밑). 원천/흐름 구분, 묶음 자리."""
from 공통 import *
P=[]
for n in [k for k in B if k[:2]=='새벽']:
    A,N=get(n,'전'),get(n,'후'); T=C.tables(); f=T['fluid'][N]; op=lambda V:T['air'][V]|T['plant'][V]
    def ex(o,f):
        e=np.zeros_like(f); e[1:]|=f[1:]&o[:-1]; e[:,1:]|=f[:,1:]&o[:,:-1]; e[:,:-1]|=f[:,:-1]&o[:,1:]; e[:,:,1:]|=f[:,:,1:]&o[:,:,:-1]; e[:,:,:-1]|=f[:,:,:-1]&o[:,:,1:]; return e
    e1=ex(op(N),f); e0=ex(op(A),T['fluid'][A]); q=np.argwhere(e1&~e0); nm=np.array(io.REG.keys); a=np.argwhere(e0&(ndi.binary_dilation(A!=N,iterations=2)))
    print(n,'새로 드러난 물 칸',len(q),'원천',int(T['source'][N[tuple(q.T)]].sum()) if len(q) else 0,'그 둘레 원래 드러난 물',len(a),set(nm[N[tuple(q.T)]].tolist()) if len(q) else '')
    for y,z,x in q: P.append((x+B[n][0],y+Y[n][0],z+B[n][2]))
P=np.array(P); from scipy.cluster.hierarchy import fcluster,linkage
c=fcluster(linkage(P,'single'),12,'distance')
for j in np.unique(c): p=P[c==j]; m=p[len(p)//2]; print('  묶음',len(p),'칸 자리',m.tolist(),'y',p[:,1].min(),p[:,1].max())
