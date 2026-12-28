from 공 import *; import 걷기 as K, inspect
from scipy.sparse.csgraph import shortest_path,dijkstra
V,O=load(12); A,_=load(12,'전'); T=tabs(); N=names()
g2={}; exec(compile('from 걷기 import *\nfrom 표 import *\n'+inspect.getsource(K.graph).replace('dh<=1.25','dh<=.6').replace('>=-3.6','>=-.6'),'g','exec'),g2)
w=lambda p:(int(p[2])+O[0],int(p[0])+O[1],int(p[1])+O[2]); S=lambda st,x,y,z:(lambda q:tuple(q[np.argmin(abs(q-[y-O[1],z-O[2],x-O[0]]).sum(1))]))(np.argwhere(st))
zz,xx=np.mgrid[O[2]:O[2]+V.shape[1],O[0]:O[0]+V.shape[2]]; D=np.hypot(xx-4938,zz-1938)
R={}
for t,gr in(('뛰기',K.graph),('뛰지않고 오르내림',g2['graph'])):
    G,idx,st,h=gr(V); p1=S(st,4941,183,1941); F,B=K.reach(G,idx,int(idx[p1])); R[t]=(G,idx,st,h,F,B); print(t,'꼭대기',w(p1),h[p1]+O[1],'꼭대기에서 닿음',int(F.sum()),'꼭대기로 올 수 있음',int(B.sum()))
    for nm,p in(('들머리',(4918,167,1926)),('들 북서',(4893,165,1910)),('들 서',(4885,166,1942)),('들 남',(4940,162,1985)),('들 동',(4990,163,1940)),('들 북',(4940,164,1895)),('북 돌상 앞',(4938,166,1913)),('불가',(4911,166,1944)),('말',(4906,166,1924))):
        q=S(st,*p); print('   ',nm,w(q),'오름',bool(B[q]),'내림',bool(F[q]))
G,idx,st,h,F,B=R['뛰기']; q0=S(st,4893,165,1910); F2,B2=K.reach(G,idx,int(idx[q0])); trap=F2&~B2; print('들에서 가지만 못 돌아오는 칸',int(trap.sum())); l,k=ND.label(trap,np.ones((3,3,3))); print([(w(np.argwhere(l==i)[0]),int((l==i).sum())) for i in range(1,k+1)][:25])
no=st&~F2&(D<40)[None]; no&=ND.binary_dilation(A!=V,iterations=1); 
l,k=ND.label(no,np.ones((3,3,3))); print('못 닿는 선 자리',int(no.sum()),[(w(np.argwhere(l==i)[0]),int((l==i).sum())) for i in range(1,k+1)][:30])
# 전에서
G0,i0,s0,_=K.graph(A); q=S(s0,4893,165,1910); f0,b0=K.reach(G0,i0,int(i0[q])); print('전 못 돌아오는',int((f0&~b0).sum()))
# 길 최단 경로(뛰지 않고)
G,idx,st,h,F,B=R['뛰지않고 오르내림']; rev=np.argwhere(st)
a=S(st,4893,165,1910); b=S(st,4941,183,1941)
for nm,s in(('들머리',S(st,4917,166,1925)),):
    d,pr=dijkstra(G.tocsr().astype(float),indices=int(idx[s]),return_predecessors=True); e=int(idx[b]); 
    if not np.isfinite(d[e]): print(nm,'길 없음'); continue
    P=[e]
    while P[-1]!=idx[s]: P.append(int(pr[P[-1]]))
    P=P[::-1]; PP=rev[P]; print(nm,'걸음',len(P)); print(' '.join(f'({x},{h[p]+O[1]:.1f},{z})' for p in PP[::6] for x,y,z in[w(p)])); np.save('_길.npy',PP)
np.savez('_걷기.npz',st=st,F=F,B=B,h=h)
