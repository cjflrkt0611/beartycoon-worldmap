"""그림 속 점(픽셀) → 세계 좌표·블록. 눈.py와 같은 상자·눈"""
from 공 import *
import importlib.util,re
src=open('검토2/눈.py',encoding='utf-8').read(); Z=eval(src[src.index('Z={')+2:src.index('\nb,E=Z[k]')])
k=sys.argv[1]; pts=eval(sys.argv[2]); b,E=Z[k]; V=rdw(*b); O=(b[0],b[4],b[2]); g=hmap(V,O); s=Sc(V,O); W,H=1100,640; nv=names(V)
for px,py in pts:
    j=py//H; t,(x,y,z),l,fv=E[j]; y=max(y,int(g[int(z)-O[2],int(x)-O[0]])+2.6); py2=py-j*H; o0=-np.array(O,float)+[.5,0,.5]; e=np.array((x,y,z),float)+o0; f=np.array(l,float)+o0-e; f/=np.linalg.norm(f); r=np.cross(f,[0,1,0]); r/=np.linalg.norm(r); u=np.cross(r,f); T_=np.tan(np.radians(fv/2)); a=(px+.5)/W*2-1; c=1-(py2+.5)/H*2; d=f+a*T_*r+c*T_*H/W*u; d/=np.linalg.norm(d); t_,ax=s.march(e[None],d[None],700.); p=e+d*t_[0]
    n=np.zeros(3); n[ax[0]]=-np.sign(d[ax[0]]); q=np.floor(p-n*.02).astype(int) if np.isfinite(t_[0]) else None
    print((px,py),None if q is None else (int(q[0]+O[0]),int(q[1]+O[1]),int(q[2]+O[2]),str(nv[q[1],q[2],q[0]]),'윗면' if ax[0]==1 else '옆면'))
