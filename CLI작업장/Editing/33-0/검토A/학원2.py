import sys; sys.path.insert(0,'검토A'); from 공 import *; from 길재기 import route
b=(1680,1920,4690,4950,-28,115); V=rdw(*b); O=(b[0],b[4],b[2]); N=put(V,O,['합_학원땅_가']); n=names(N); nv=names(V)
door=np.char.endswith(nv,'_door'); g=[P(O,p) for p in np.argwhere(door) if not nv[p[0]-1,p[1],p[2]].endswith('_door')]; print('문',len(g),g[:30])
S=[('북',(1840,0,4704)),('서',(1696,-3,4790)),('남',(1770,-7,4934))]
def st(A,s):
    C=np.where(names(A)=='cave_air',AIR,A); _,S_=walk(C,(5,5,5)); g=np.argwhere(S_); t=np.array([s[1]-O[1],s[2]-O[2],s[0]-O[0]]); d=np.abs(g-t).sum(1); q=g[d.argmin()]; return C,tuple(int(v) for v in q)
for lab,A in(('전',V),('후',N)):
    for t,s in S:
        C,a=st(A,s); D,_=walk(C,a); R=D>=0; q=[(d,int(D[max(0,d[1]-O[1]-1):d[1]-O[1]+2,d[2]-O[2]-1:d[2]-O[2]+2,d[0]-O[0]-1:d[0]-O[0]+2].max())) for d in g]; ok=[d for d,v in q if v>=0]; m=np.argwhere(R); print(lab,t,s,'걷는 칸',int(R.sum()),'닿는 문',len(ok),'/',len(g),'가장 높은 곳',P(O,m[m[:,0].argmax()]) if len(m) else '')

    if lab=='후':
        for t,s in S:
            r=route(C,O,(st(A,s)[1][2]+O[0],st(A,s)[1][0]+O[1],st(A,s)[1][1]+O[2]),(1809,38,4822),verbose=False); print('  ',t,'→ 문(1809,38,4822)','못 감' if r is None else (len(r[0]),'좁은 폭',min(r[1]),'뛰는 턱',len(r[2]),r[2][:12]))
