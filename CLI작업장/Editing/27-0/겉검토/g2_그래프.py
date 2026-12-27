"""독립 걸음 그래프: 칸 가장자리 높이(계단 방향 반영)로 걸음 0.6, 점프 1.25, 떨어짐을 나눠 잼. 좌표는 가운데 기준 (x,y,z)."""
import sys; from pathlib import Path; H_=Path(__file__).resolve().parent; sys.path.insert(0,str(H_.parents[1]/'26-0')); from 공통 import *
import scipy.sparse as sp; from scipy.sparse import csgraph as cg; from collections import Counter
R=175; Y0=-24; Y1=140
def full(n='_정본'): p=(H_ if n[0]=='_' else H_.parent)/f'{n}.npz'; d=np.load(p); return ids(d['keys'])[d['v']]
def crop(V): return V[Y0+64:Y1+64,250-R:250+R+1,250-R:250+R+1]
OPEN={'air','cave_air','light','tripwire','short_grass','tall_grass','dead_bush','short_dry_grass','tall_dry_grass','candle','white_carpet','fern','bush','moss_carpet','sugar_cane','vine','leaf_litter','cactus_flower'}
FC={'south':0,'north':1,'east':2,'west':3}   # 가장자리 번호: +z,-z,+x,-x
class G:
    def __init__(s,V):
        s.V=V; nm=io.REG.names; pr=io.REG.props; n=len(nm); E=np.full((n,4,2),-1.,np.float32); op=np.zeros(n,bool); wat=np.zeros(n,bool); T=C.tables(); un=set()
        for i in np.unique(V):
            a=nm[i]; p=pr[i]
            if a in OPEN or T['air'][i] or a.endswith('_carpet'): op[i]=1; continue
            if a in('water','bubble_column'): wat[i]=1; E[i]=.9; continue
            if a.endswith('_slab') and p.get('type')=='bottom': E[i]=.5
            elif a.endswith('_stairs') and p.get('half')=='bottom':
                f=FC[p['facing']]; E[i,f]=1; E[i,f^1]=.5; o=[0,1] if f>1 else [2,3]
                hi=1 if p['facing'] in('south','east') else 0
                for e in o: E[i,e,hi]=1; E[i,e,1-hi]=.5
            elif a.endswith(('_wall','_fence','_bars')) or a in('iron_chain','lantern','soul_lantern','end_rod','lightning_rod'): E[i]=1.5; un.add(a)
            elif a=='lily_pad': E[i]=.1; un.add(a)
            else: E[i]=1
        s.op=op; o=op[V]; o1=np.zeros_like(o); o1[:-1]=o[1:]; o2=np.zeros_like(o); o2[:-2]=o[2:]; s.o=o; s.w=wat[V]
        st=~o&o1&o2&(E[V][...,0,0]<1.4); s.st=st; s.idx=np.full(V.shape,-1,np.int32); s.P=np.argwhere(st); s.idx[st]=np.arange(len(s.P)); s.E=E[V[st]]+s.P[:,0][:,None,None]  # (n,4,2)
        s.un=un; s.bad=~o&~st
        # 위로 빈 칸 수
        c=np.zeros(V.shape,np.int16)
        for y in range(V.shape[0]-2,-1,-1): c[y]=np.where(o[y+1],c[y+1]+1,0)
        s.clr=c[st]
        a,b,h=[],[],[]; N=len(s.P); L=V.shape
        # 떨어짐: 칸 y가 비었을 때 바로 아래 받침 y
        land=np.full(V.shape,-1,np.int16)
        for y in range(1,L[0]): land[y]=np.where(o[y],np.where(~o[y-1],np.where(st[y-1],y-1,-1),land[y-1]),-1)
        for e,(dz,dx) in enumerate(((1,0),(-1,0),(0,1),(0,-1))):
            z=s.P[:,1]+dz; x=s.P[:,2]+dx; ok=(z>=0)&(z<L[1])&(x>=0)&(x<L[2])
            for dy in(1,0,-1):
                y=s.P[:,0]+dy; k=np.nonzero(ok&(y>=0)&(y<L[0]))[0]; j=s.idx[y[k],z[k],x[k]]; m=j>=0; k=k[m]; j=j[m]
                d=(s.E[j,e^1]-s.E[k,e]).min(1)
                if dy==1: m=s.clr[k]>=3; k,j,d=k[m],j[m],d[m]
                if dy==-1: m=s.clr[j]>=3; k,j,d=k[m],j[m],d[m]
                a.append(k);b.append(j);h.append(d)
            # 2칸 이상 떨어짐
            y=s.P[:,0]+1; k=np.nonzero(ok&(y+1<L[0]))[0]; m=o[y[k],z[k],x[k]]&o[y[k]+1,z[k],x[k]]; k=k[m]; l=land[y[k],z[k],x[k]]; m=(l>=0)&(l<s.P[k,0]-1); k=k[m]; j=s.idx[l[m],z[k],x[k]]
            a.append(k);b.append(j);h.append((s.E[j,e^1]-s.E[k,e]).min(1))
        s.a=np.concatenate(a); s.b=np.concatenate(b); s.h=np.concatenate(h); s.N=N
    def node(s,x,y,z): return s.idx[y-Y0,z+R,x+R]
    def pos(s,i): p=s.P[i]; return (int(p[2])-R,int(p[0])+Y0,int(p[1])-R)
    def mat(s,up,down): m=(s.h<=up)&(s.h>=-down); return sp.csr_matrix((np.ones(m.sum(),np.float32),(s.a[m],s.b[m])),(s.N,s.N))
    def reach(s,src,up=.6,down=1.05,rev=False):
        M=s.mat(up,down); M=M.T.tocsr() if rev else M
        o=np.zeros(s.N,bool); o[cg.breadth_first_order(M,src,return_predecessors=False)]=1; return o
    def path(s,a,b,up=.6,down=1.05):
        M=s.mat(up,down); o,p=cg.breadth_first_order(M,a); q=[b]
        if p[b]<0: return None
        while q[-1]!=a: q.append(p[q[-1]])
        return q[::-1]
    def near(s,mask,x,y,z,r=2):
        c=s.P-np.array([y-Y0,z+R,x+R]); m=(abs(c)<=r).all(1)&mask; k=np.nonzero(m)[0]; return k[np.argmin(abs(c[k]).sum(1))] if len(k) else None
def rot(k,x,z):
    for _ in range(k): x,z=z,-x
    return x,z   # 0 남,1 동,2 북,3 서
SN=['남','동','북','서']; W=lambda p:(p[0]+4968,p[1],p[2]+3493)
