"""유리 빛 장식마다 붙은 곳: 나무 솎기 전 ↔ 지금(읽기만)"""
import sys; sys.path.insert(0,'../26-0'); from 공통 import *
B=(600,1420,2500,3240,-30,170); s26=np.ones((3,3,3),bool)
import tempfile,shutil
bk=WS/'백업/15-1/28-0_마을셋_전/region'; mix=Path('솎기전'); mix.mkdir(exist_ok=True)
for rx in(1,2):
    for rz in(4,5,6):
        n=f'r.{rx}.{rz}.mca'; q=mix/n
        if not q.exists(): shutil.copy2(bk/n if (bk/n).exists() else Path(L.AR)/n,q)
A=C.load_box(mix,*B); V=C.load_box(Path(L.AR),*B); T=C.tables(); N=np.array(io.REG.names+['?']); n=len(N)
gl=np.array([a.endswith('stained_glass') for a in N]); li=np.isin(N,['glowstone','ochre_froglight','pearlescent_froglight','verdant_froglight','sea_lantern','shroomlight']); lf=np.array([a.endswith('_leaves') for a in N]); wd=np.array([a.endswith(('_log','_wood')) for a in N]); so=~(T['air'][:n]|T['fluid'][:n]|T['plant'][:n]); so=np.resize(so,n); so[-1]=0
D=(gl|li)[V]; lb,k=ndi.label(D,s26); sz=np.bincount(lb.ravel()); sl=ndi.find_objects(lb); out=[]
G=gl[V]
for i,o in enumerate(sl,1):
    if sz[i]<1: continue
    o=tuple(slice(max(a.start-1,0),a.stop+1) for a in o); m=lb[o]==i
    if not (m&G[o]).any(): continue
    r=ndi.binary_dilation(m,s26)&~m; vn,an=V[o],A[o]; f=lambda W,t:int((r&t[W]).sum()); oth=so&~gl&~li
    # 장식 칸 가운데 나무·잎에 닿은 칸 비율
    c=lambda W: float((m&ndi.binary_dilation(oth[W]&~m,s26)).sum()/m.sum())
    x=np.unique(N[V[o][m]],return_counts=True); out.append((int(sz[i]),round(c(an),2),round(c(vn),2),f(an,lf),f(vn,lf),f(an,wd),f(vn,wd),(o[2].start+1+B[0],o[0].start+1+B[4],o[1].start+1+B[2]),[a.stop-a.start-2 for a in(o[2],o[0],o[1])],str(x[0][x[1].argmax()]).replace('_stained_glass',''),i))
import pickle; pickle.dump(out,open('유리.pkl','wb')); print('유리 장식',len(out),'칸',sum(q[0] for q in out))
h=np.array([(q[1],q[2],q[0]) for q in out]); print('닿은 비율 전',np.percentile(h[:,0],[5,10,25,50,75]).round(2),'지금',np.percentile(h[:,1],[5,10,25,50,75]).round(2))
big=[q for q in out if q[0]>=20]; print('20칸 이상',len(big))
for q in sorted(big,key=lambda q:q[2])[:110]: print(q[:10])
