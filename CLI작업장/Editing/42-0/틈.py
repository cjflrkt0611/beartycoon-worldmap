"""사람이 들어가면 못 나오는 새 틈·구덩이를 찾아 메움: fill(N,V,nm키들,돌,겉돌,지킬물 표시) — 검토/h_덫.py의 걷기 계산을 씀"""
import sys,os; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'검토'))
import numpy as np
from scipy import ndimage as ND
from f_걷기 import masks,U,D,side
class Q:
    def __init__(s,K): s.nm=np.array([q.split('[')[0].split(':')[-1] for q in K]); s.pr=[dict(a.split('=') for a in q[:-1].split('[')[1].split(',')) if '[' in q else {} for q in K]
    def T(s,f): return np.array([bool(f(n,p)) for n,p in zip(s.nm,s.pr)])
def trap(A,K,g):
    M=masks(Q(K),A); n,w,fl,hb,sol=M; u1=D(n); u1[-1]=1; u2=D(u1); u2[-1]=1; land=((n&~w&U(sol))|hb)&u1; surf=w&~D(w)&u1; wc=w&~fl; js=(land|surf)&u2; nu=(n|land)&u1
    r=np.abs(np.arange(A.shape[0])[:,None,None]-g[None]-1)<=1; ed=np.zeros(A.shape[1:],bool); ed[[0,-1]]=1; ed[:,[0,-1]]=1; r&=ed[None]; O=[]
    for fwd in(1,0):
        seen=r&land; fr=seen.copy()
        while fr.any():
            if fwd: new=side(fr)&nu|side(fr&w)&w|side(U(fr&js))&land|D(fr&~land)&n|D(fr&w)&w|U(fr&wc)&w
            else: new=(side(fr&nu)|(w&side(fr&w))|(js&D(side(fr&land)))|(~land&U(fr&n))|(w&U(fr&w))|(wc&D(fr&w)))&(n|hb)
            fr=new&~seen; seen|=fr
        O.append(seen)
    return O[0]&~O[1]&(land|w),w
def fill(N,V,K,g,STO,CAL,keep,n=24,log=True):
    N=N.copy(); tot=0
    for it in range(n):
        t,w=trap(N,K,g); ch=ND.binary_dilation(N!=V,np.ones((3,3,3))); t&=ch&~(keep[None]&w); t[:3]=0
        l,c=ND.label(t,np.ones((3,3,3))); a=np.bincount(l.ravel()); t&=a[l]<=60
        if not t.any(): break
        N[t]=CAL; N[1:-1][t[1:-1]&t[2:]]=STO; tot+=int(t.sum())
    if log: print('메운 틈',tot,'돌림',it,'남은 덫',int((trap(N,K,g)[0]&ND.binary_dilation(N!=V,np.ones((3,3,3)))).sum()))
    return N
