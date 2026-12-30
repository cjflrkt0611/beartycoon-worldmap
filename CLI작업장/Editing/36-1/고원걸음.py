"""고원 일대 걸음 수: 유성의 폭포 두 굴 앞에서 모든 자리까지(정본은 읽기만). → 고원걸음.npz"""
from 틀 import *
from scipy.sparse import csr_matrix; from scipy.sparse.csgraph import dijkstra
X0,X1,Z0,Z1,Y0,Y1=4180,5560,1560,2480,-28,200; H,Z,X=Y1-Y0,Z1-Z0,X1-X0; P=np.zeros((H,Z,X),bool); C=np.zeros((H,Z,X),bool); top=np.zeros((Z,X),np.int16)
okn={'rail','lily_pad','iron_chain','hanging_roots','glow_lichen','candle','torch','wall_torch','cave_vines','cave_vines_plant'}; cln={'water','bubble_column','ladder','vine','weeping_vines','weeping_vines_plant','twisting_vines','twisting_vines_plant','cave_vines','cave_vines_plant','scaffolding'}
for x in range(X0,X1,230):
    V=rdw(x,min(x+230,X1),Z0,Z1,Y0,Y1); n=np.array(io.REG.names+['?']).astype(str); c=np.isin(n,list(cln)); p=TT['air']|TT['plant']|c|np.isin(n,list(okn))|np.char.endswith(n,'_carpet')|np.char.endswith(n,'_door')|np.char.endswith(n,'banner'); P[:,:,x-X0:x-X0+V.shape[2]]=p[V]; C[:,:,x-X0:x-X0+V.shape[2]]=c[V]; top[:,x-X0:x-X0+V.shape[2]]=hmap(V,(x,Y0,Z0)); del V
S=np.zeros_like(P); S[1:-1]=P[1:-1]&P[2:]&(~P[:-2]|C[1:-1]|C[:-2]); idx=np.flatnonzero(S); print('설 칸',len(idx),flush=True); a,b,w=[],[],[]; Pf=P.ravel(); N=Z*X
def at(f): i=np.searchsorted(idx,f); i[i>=len(idx)]=0; return i,idx[i]==f
yy,zz,xx=np.unravel_index(idx,P.shape); me=np.arange(len(idx))
for dz,dx in((1,0),(-1,0),(0,1),(0,-1)):
    ok=(zz+dz>=0)&(zz+dz<Z)&(xx+dx>=0)&(xx+dx<X)&(yy<H-4)&(yy>4); f=idx+dz*X+dx; done=~ok
    for dy in(0,1,-1,-2,-3):
        q=~done; j,h=at(np.where(q,f+dy*N,0)); m=q&h
        if dy==1: m&=Pf[np.minimum(idx+2*N,len(Pf)-1)]
        if dy<0: m&=Pf[np.clip(f,0,len(Pf)-1)]&Pf[np.clip(f+N,0,len(Pf)-1)]
        a.append(me[m]); b.append(j[m]); w.append(np.full(m.sum(),1.+(.6 if dy==1 else 0),np.float32)); done|=m
c=C.ravel()[idx]; 
for dy in(1,-1): j,h=at(np.clip(idx+dy*N,0,len(Pf)-1)); m=h&(c|(C.ravel()[idx[j]])); a.append(me[m]); b.append(j[m]); w.append(np.full(m.sum(),1.5,np.float32))
G=csr_matrix((np.concatenate(w),(np.concatenate(a),np.concatenate(b))),shape=(len(idx),)*2)
def near(x,y,z,r=6): d=abs(xx+X0-x)+abs(zz+Z0-z)+abs(yy+Y0-y)*1.; i=int(d.argmin()); print('자리',(x,y,z),'→',(int(xx[i]+X0),int(yy[i]+Y0),int(zz[i]+Z0))); return i
SRC={'굴① 앞':near(4230,5,1979),'굴② 앞':near(5312,-6,2318)}; D={}; Pr={}
for k,s in SRC.items(): D[k],Pr[k]=dijkstra(G,indices=s,return_predecessors=True); print(k,'닿는 칸',int(np.isfinite(D[k]).sum()),flush=True)
np.savez_compressed('고원걸음.npz',x=xx+X0,y=yy+Y0,z=zz+Z0,d1=D['굴① 앞'].astype(np.float32),d2=D['굴② 앞'].astype(np.float32),p1=Pr['굴① 앞'],p2=Pr['굴② 앞'],top=top)
for t,q in {'광6 지금':(5036,45,1999),'하늘제단 앞':(5062,150,1800),'서쪽 작은 제단 고원':(4805,130,1811),'하얀접시 못':(5078,4,2410),'들판 후보':(4886,0,2268),'바람마을?':(5000,140,1700)}.items(): i=near(*q); print(t,'굴①에서',float(D['굴① 앞'][i]),'굴②에서',float(D['굴② 앞'][i]))
