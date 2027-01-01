"""플레이어가 주로 다닐 길(마을끼리 가까운 넷, 가까운 마을에서 구경거리·사당·던전까지의 가장 편한 길)과 지은 것·구경거리까지의 거리 → 본/발길.npz(4칸 눈금: 길 거리, 볼것 거리, 편함). python 발길.py"""
import sys,os; H=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[H+'/../43-0',H+'/../38-0']
from 끌림 import *; H=os.path.dirname(os.path.abspath(__file__)); import scipy.sparse as sp; from scipy.sparse.csgraph import dijkstra
S=np.load(H+'/본/가파름.npy'); n=1500; h=np.maximum(g,fl)[2::4,2::4].astype(np.float32); s=ND.minimum_filter(S,3)[2::4,2::4]; 물=(fl>g)[2::4,2::4]; 값=np.where(s<=3,1.,np.where(s<=4,1.3,np.where(s<=5,2.5,np.where(s<99,6.,60.))))*np.where(물,2.2,1.)
I=np.arange(n*n).reshape(n,n); E=[]
for a,b,L in((I[:,:-1],I[:,1:],1.),(I[:-1],I[1:],1.),(I[:-1,:-1],I[1:,1:],1.414),(I[:-1,1:],I[1:,:-1],1.414)): a,b=a.ravel(),b.ravel(); w=(값.ravel()[a]+값.ravel()[b])/2*L*4+np.abs(h.ravel()[a]-h.ravel()[b])*.8; E.append((a,b,w))
W=sp.csr_matrix((np.concatenate([e[2] for e in E]),(np.concatenate([e[0] for e in E]),np.concatenate([e[1] for e in E]))),shape=(n*n,n*n)); 마=[(k,x,z) for k,(x,z,_) in 마을.items()]; 볼=[q[:3] for q in json.load(open(H+'/../43-0/본/끌림_있는것.json',encoding='utf8'))]; 꾸=[(v['곰자리'][0],v['곰자리'][2]) for v in json.load(open(H+'/../49-0/자리.json',encoding='utf8')).values()]
from concurrent.futures import ThreadPoolExecutor
def 한(m): return dijkstra(W,directed=False,indices=(m[2]//4)*n+m[1]//4,return_predecessors=True)
with ThreadPoolExecutor(4) as p: T=list(p.map(한,마))
길=np.zeros(n*n,np.int32)
def 걷(i,j):
    pr=T[i][1]
    while j>=0: 길[j]+=1; j=pr[j]
c=lambda x,z:min(int(z)//4,n-1)*n+min(int(x)//4,n-1); 뭍섬=lambda z,x:z>4130 and x>2700
for i,(k,x,z) in enumerate(마):
    d=sorted((T[i][0][c(x2,z2)],j) for j,(_,x2,z2) in enumerate(마) if j!=i)
    for _,j in d[:4]: 걷(i,c(*마[j][1:]))
for x,z,_ in 볼: i=min(range(len(마)),key=lambda i:T[i][0][c(x,z)]); 걷(i,c(x,z))
길=길.reshape(n,n); dR=ND.distance_transform_edt(길==0)*4; lb,m=ND.label(ND.binary_closing(art[::4,::4]|art[2::4,2::4])); cc=np.bincount(lb.ravel()); cc[0]=0; 집=cc[lb]>=10; V=집.copy()
for x,z in [q[:2] for q in 볼]+꾸: V[int(z)//4,int(x)//4]=1
dV=ND.distance_transform_edt(~V)*4; np.savez(H+'/본/발길.npz',길=길,dR=dR.astype(np.float32),dV=dV.astype(np.float32)); q=(Q[:,1]//4,Q[:,0]//4); print('길 칸',int((길>0).sum()),'걷는 땅에서 길까지',np.percentile(dR[q],(25,50,75,90)).round(),'볼것까지',np.percentile(dV[q],(25,50,75,90)).round())
for i,nm in enumerate(이름):
    m=RQ==i; a,b=dR[q][m],dV[q][m]; m.any() and print(f'  {nm} 길 {np.median(a):.0f} 볼것 {np.median(b):.0f} 둘 다 60칸 넘음 {((a>60)&(b>60)).mean():.0%}')
from PIL import Image; Image.MAX_IMAGE_PIXELS=None; A=np.asarray(Image.open(H+'/../../../output/월드맵_전체지도/전체지도_20270101.png').convert('RGB').resize((n,n))).astype(float); L=(fl<=g)[2::4,2::4]; 빈=(dR>60)&(dV>60)&L; A[빈]=A[빈]*.5+np.array((60,220,90))*.5; A[V&L]=(40,60,230); A[ND.binary_dilation(길>0)]=(255,60,40); Image.fromarray(A.astype(np.uint8)).save(H+'/본/발길.jpg',quality=88)
