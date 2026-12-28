"""걷기 견줌: 한 칸 턱만 오르며 가장 덜 오르는 길의 오름 합(칸)·길이. 1/3 축척 근사가 아니라 실제 칸."""
import numpy as np; from scipy import sparse; from scipy.sparse.csgraph import dijkstra
D=np.load('설계.npz'); X0=3400
R={'다리 동쪽 → 동해안':((4030,850),(5400,860)),'다리 서쪽 → 산장':((3870,850),(3750,400)),'교회 언덕 → 북쪽 바닷가':((4300,480),(4300,150)),'동쪽 산줄기 넘기(4640→5080, z 950)':((4640,950),(5080,950))}
import sys
def go(h,n):
    H,W=h.shape; I=np.arange(H*W).reshape(H,W); r=[];c=[];w=[]
    for a,b,ha,hb in((I[:-1],I[1:],h[:-1],h[1:]),(I[:,:-1],I[:,1:],h[:,:-1],h[:,1:])):
        d=(hb-ha).ravel(); a=a.ravel(); b=b.ravel()
        for p,q,e in((a,b,d),(b,a,-d)):
            k=(e<=1)&(e>=-3); r.append(p[k]); c.append(q[k]); w.append(1+3.*np.maximum(e[k],0))
    A=sparse.csr_matrix((np.concatenate(w),(np.concatenate(r),np.concatenate(c))),(H*W,H*W)); o={}
    for k,((x,z),(u,v)) in R.items():
        if k not in KS: continue
        d,p=dijkstra(A,indices=I[z,x-X0],return_predecessors=True); T=I[v-3:v+4,u-X0-3:u-X0+4].ravel(); t=T[np.argmin(d[T])]
        if not np.isfinite(d[t]): print(n,k,'걸어서는 못 감'); continue
        L=[t]
        while p[L[-1]]>=0: L.append(p[L[-1]])
        y=h.ravel()[L[::-1]].astype(int); print(n,k,'| 길이',len(L),'오른 합',int(np.maximum(np.diff(y),0).sum()),'가장 높은 y',int(y.max()),'시작/끝',int(y[0]),int(y[-1]))
n=sys.argv[1]; KS=list(R)[int(sys.argv[2])::2]; go(D['nat'] if n=='전' else D['new'],n)
