import sys; sys.path.insert(0,'.')
from 도구 import *
R32=Path('../32-0')
def chg(tag):
    d=np.load(R32/f'합_{tag}.npz'); k=ids(d['keys']); return d['c'],k[d['b']],k[d['a']]
def two(tag,x0,x1,z0,z1,y0,y1):
    V=rdw(x0,x1,z0,z1,y0,y1); c,b,a=chg(tag); m=((c>=[x0,y0,z0])&(c<[x1,y1,z1])).all(1); c,b,a=c[m],b[m],a[m]; I=(c[:,1]-y0,c[:,2]-z0,c[:,0]-x0); A=V.copy(); A[I]=b; ch=np.zeros(V.shape,bool); ch[I]=1; return V,A,ch,I,a
def P3(p,O): return (int(p[2]+O[0]),int(p[0]+O[1]),int(p[1]+O[2]))
def cnt(a,n=6): return dict(collections.Counter(np.asarray(a).ravel().tolist()).most_common(n))
def floats(V,cn=26):
    so=~(TT['air']|TT['fluid']|TT['plant'])[V]; l,n=ND.label(so,np.ones((3,3,3)) if cn==26 else None); an=np.zeros(n+1,bool); an[0]=1
    for e in(l[0],l[:,0],l[:,-1],l[:,:,0],l[:,:,-1]): an[np.unique(e)]=1
    return ~an[l],l
def small(V,most=4000):
    """땅과 이어지지 않은 덩이(상자 끝에 닿아도 작은 것 말고 26이웃)"""
    return floats(V)
