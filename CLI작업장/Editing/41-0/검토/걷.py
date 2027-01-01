from 기본 import *
import heapq
def top(a,b):
    if a in('air','water','lava') or PLt[K.index(b)]: return 0.
    if a.endswith('_carpet') or a=='snow' : return 0.
    if a.endswith('_slab'): return .5 if 'type=bottom' in b else 1.
    if a.endswith(('_fence','_wall','_fence_gate')): return 1.5
    if a=='candle': return 0.
    return 1.
T=np.array([top(a,b) for a,b in zip(NM,K)]); NOEMP=m(lambda a,b:top(a,b)>0)
def field(A):
    """서는 자리 목록: dict (x,z)->[발높이]. 머리 위 1.8칸 빔, 발이 물에 안 잠김"""
    h=T[A]; w=(NM[A]=='water'); R={}
    Y,Z,X=A.shape
    for z in range(Z):
        for x in range(X):
            c=h[:,z,x]; r=[]
            for y in range(44,80):
                if c[y]<=0: continue
                f=y+c[y]; 
                if c[y]==1.5: continue
                # 몸 구간 f..f+1.8
                y1=int(np.floor(f+1.79)); ok=True
                for q in range(int(np.floor(f)),y1+1):
                    if q==y and f==int(f)+.5: continue
                    if h[q,z,x]>0 or w[q,z,x]:
                        b=K[A[q,z,x]]
                        if 'slab[type=top' in b and q+.5>=f+1.8: continue
                        ok=False; break
                if ok: r.append(f)
            if r: R[x,z]=r
    return R
def bfs(R,s,ban=None,jump=1.25,drop=3.5):
    P={s:None}; Q=collections.deque([s])
    while Q:
        u=Q.popleft(); x,z,f=u
        for a,b in((1,0),(-1,0),(0,1),(0,-1)):
            for g in R.get((x+a,z+b),()):
                if g-f<=jump and f-g<=drop:
                    v=(x+a,z+b,g)
                    if v not in P and not(ban and ban(v)): P[v]=u; Q.append(v)
    return P
def path(P,t):
    o=[]; 
    while t: o.append(t); t=P[t]
    return o[::-1]
def near(P,x,z): return [v for v in P if v[0]==x-OX and v[1]==z-OZ]
