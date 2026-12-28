from 도구 import *; import heapq
def low(V):
    hf=np.array([('_slab' in n and 'type=bottom' in k) or '_stairs' in n for n,k in zip(io.REG.names,io.REG.keys)]+[False]); return hf[V]
def route(V,O,s,e,rad=2,verbose=True,wmax=5):
    """s,e=(x,y|None,z). 가장 편한 길: 좁은 곳·뛰는 턱에 벌점. → 길, 폭, 뛰는 턱"""
    H,Z,X=V.shape; C=V.copy(); C[names(V)=='cave_air']=AIR
    def st(p):
        x,y,z=p; c=[]
        for yy in range(1,H-2):
            if C[yy,z-O[2],x-O[0]]==AIR and C[yy-1,z-O[2],x-O[0]]!=AIR and not TT['fluid'][C[yy-1,z-O[2],x-O[0]]]: c.append(yy)
        return min(c,key=lambda q:abs(q+O[1]-(y if y is not None else 999)))
    a=(st(s),s[2]-O[2],s[0]-O[0]); D,_=walk(C,a); W=D>=0; W1=ND.binary_dilation(W,np.ones((7,1,1))); cl=np.zeros(W.shape,np.int8)
    for y in np.nonzero(W.any((1,2)))[0]:
        m=np.pad(W1[y],1)
        for w in range(1,wmax+1): cl[y][ND.binary_opening(m,np.ones((w,w)))[1:-1,1:-1]]=w
    cl[~W]=0; lo=low(V); jf=lambda u,v: bool(lo[u] or lo[u[0]-1,u[1],u[2]] or lo[v[0]-1,v[1],v[2]])
    best={a:0.}; par={}; pq=[(0.,a)]; T=(e[2]-O[2],e[0]-O[0]); end=None
    while pq:
        c,u=heapq.heappop(pq)
        if c>best[u]: continue
        if abs(u[1]-T[0])<=rad and abs(u[2]-T[1])<=rad and (e[1] is None or abs(u[0]+O[1]-e[1])<=2): end=u; break
        for dz,dx in((1,0),(-1,0),(0,1),(0,-1)):
            for dy in(0,1,-1,-2,-3):
                v=(u[0]+dy,u[1]+dz,u[2]+dx)
                if not(0<v[0]<H and 0<=v[1]<Z and 0<=v[2]<X) or not W[v]: continue
                q=c+1+{1:6,2:2.5,3:1,4:.4}.get(int(cl[v]),0)+(2 if dy==1 and not jf(u,v) else 0)+(3 if dy<=-2 else .3 if dy else 0)
                if q<best.get(v,1e9): best[v]=q; par[v]=u; heapq.heappush(pq,(q,v))
    if end is None: print(s,'→',e,'**못 감**','걷는 칸',int(W.sum())); return None
    p=[end]
    while p[-1] in par: p.append(par[p[-1]])
    p=p[::-1]; J=[(int(v[2]+O[0]),int(v[0]+O[1]),int(v[1]+O[2])) for u,v in zip(p,p[1:]) if v[0]>u[0] and not jf(u,v)]; dn=[(int(v[2]+O[0]),int(v[0]+O[1]),int(v[1]+O[2]),int(v[0]-u[0])) for u,v in zip(p,p[1:]) if v[0]-u[0]<=-2]; w=[int(cl[q]) for q in p]
    if verbose: print(s,'→',e,'길이',len(p),'폭(좁은곳)',min(w),'폭≤2 칸',sum(k<=2 for k in w),'뛰는 턱',len(J),'두칸↑낙차',dn[:4]); print('   길 5칸마다',[(int(q[2]+O[0]),int(q[0]+O[1]),int(q[1]+O[2]),k) for q,k in zip(p[::5],w[::5])]); print('   턱',J[:14])
    return [(int(q[2]+O[0]),int(q[0]+O[1]),int(q[1]+O[2])) for q in p],w,J
if __name__=='__main__':
    b=(4200,4420,1890,2060,-60,150) if sys.argv[1]=='1' else (5270,5480,2160,2340,-60,150); V=rdw(*b); O=(b[0],b[4],b[2])
    if sys.argv[1]=='1':
        route(V,O,(4240,None,1975),(4330,None,1972)); route(V,O,(4240,None,2030),(4330,None,1972)); 
    else:
        route(V,O,(5300,None,2310),(5346,None,2248)); route(V,O,(5400,None,2325),(5346,None,2248))
