"""절벽에 붙은 작은 턱(서는 칸 1~8)과 작은 홈이 한 기둥에서 세로로 되풀이되는 곳"""
from 공통검 import *
d=np.load('검토/_칸.npz'); sh=tuple(d['sh']); P,S,L=[np.unpackbits(d[k])[:np.prod(sh)].reshape(sh).astype(bool) for k in 'PSL']; X0,Z0,Y0=4230,1250,-40
st=np.zeros(sh,bool); st[1:-1]=P[1:-1]&P[2:]&S[:-2]
sky=np.cumprod(P[::-1],0,dtype=np.uint8)[::-1].astype(bool)
H=np.where(S.any(0),sh[0]-1-S[::-1].argmax(0),0)          # 맨 위 땅
near=ND.maximum_filter(H,9)-ND.minimum_filter(H,9)
cl=near>=30                                                # 절벽 열
s=st&cl[None]
l,k=ND.label(s,ND.generate_binary_structure(3,1)); sz=np.bincount(l.ravel()); sz[0]=0
ob=ND.find_objects(l); C=[]
for i in np.nonzero((sz>=1)&(sz<=10))[0]:
    a=ob[i-1]; y=a[0].start; z=(a[1].start+a[1].stop-1)/2; x=(a[2].start+a[2].stop-1)/2; iz,ix=int(z),int(x)
    if y<20 or y>195: continue
    z0,z1,x0,x1=max(iz-3,0),iz+4,max(ix-3,0),ix+4
    up=S[min(y+6,sh[0]-1),z0:z1,x0:x1].any(); dn=P[y-6:y-1,z0:z1,x0:x1].all(0).any()
    if up and dn: C.append((x+X0,y+Y0,z+Z0,int(sz[i]),bool(sky[y,iz,ix])))
C=np.array(C,float); print('절벽의 작은 턱',len(C))
from scipy.spatial import cKDTree; from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
T=cKDTree(C[:,[0,2]]); e=np.array([p for p in T.query_pairs(2.6) if abs(C[p[0],1]-C[p[1],1])<=14]); n,lb=connected_components(coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),shape=(len(C),len(C))),directed=False)
R=[]
for i in range(n):
    q=C[lb==i]
    if len(q)<6: continue
    y=np.sort(np.unique(q[:,1])); g=np.diff(y); w=max(np.ptp(q[:,0]),np.ptp(q[:,2])); R.append((len(q),int(np.ptp(y)),[int(q[:,0].min()),int(q[:,0].max())],[int(y[0]),int(y[-1])],[int(q[:,2].min()),int(q[:,2].max())],round(float(w),1),g.astype(int).tolist()[:24]))
R.sort(key=lambda r:-r[0]/max(r[5],3)); print('턱 6개↑ 세로 줄',len(R)); [print(r) for r in R[:45]]
np.save('검토/_턱.npy',C)
