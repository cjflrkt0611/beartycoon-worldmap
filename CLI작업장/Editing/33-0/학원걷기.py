from 도구 import *; b=(1690,1910,4700,4940,-24,110); A=rdw(*b); O=(b[0],b[4],b[2]); V=A.copy(); d=np.load('합_학원땅_가.npz',allow_pickle=True); K=np.asarray(ids(d['keys'])); c=d['c']; i=(c[:,1]-O[1],c[:,2]-O[2],c[:,0]-O[0]); print('전 다름',int((A[i]!=K[d['b']]).sum())); V[i]=K[d['a']]
n=names(A); art=TT['art'][A]
def st(V): p=(TT['air']|TT['plant'])[V]; a=~p&~TT['fluid'][V]; s=np.zeros_like(p); s[1:-1]=p[1:-1]&p[2:]&a[:-2]; return s
def start(V,x,z,y): 
    s=st(V)[:,z-O[2],x-O[0]]; ys=np.nonzero(s)[0]; return (int(ys[np.abs(ys+O[1]-y).argmin()]),z-O[2],x-O[0])
R={}
for t,q in(('전',A),('후',V)):
    s=start(q,1840,4704,0); D=walk(q,s)[0]; R[t]=D>=0; print(t,'시작',s,'걸어 닿는 칸',int((D>=0).sum()))
S1,S2=st(A),st(V); fl=np.zeros_like(art); fl[1:]=art[:-1]
print('건물 바닥에 서는 칸',int((S1&fl).sum()),'→',int((S2&fl).sum()),'· 걸어 닿는 건물 바닥',int((R['전']&fl).sum()),'→',int((R['후']&fl).sum()))
lost=(R['전']&fl)&~R['후']; l,k=ND.label(lost,np.ones((3,3,3))); sz=np.bincount(l.ravel()); sz[0]=0
for j in np.argsort(-sz)[:12]:
    if sz[j]: q=np.argwhere(l==j); print('잃은 바닥',sz[j],'x',q[:,2].min()+O[0],q[:,2].max()+O[0],'z',q[:,1].min()+O[2],q[:,1].max()+O[2],'y',q[:,0].min()+O[1],q[:,0].max()+O[1])
dr=np.char.endswith(n,'_door'); print('문 칸',int(dr.sum())); D8=ND.binary_dilation(dr,np.ones((1,5,5)))&(TT['air']|TT['plant'])[A]&~(TT['air']|TT['plant'])[V]; print('문 둘레 막힌 칸',int(D8.sum()))
w=np.isin(n,['iron_bars'])|np.char.endswith(n,'pane')|np.char.endswith(n,'_glass')|(n=='glass'); W=ND.binary_dilation(w,np.ones((1,3,3)))&(TT['air']|TT['plant'])[A]&~(TT['air']|TT['plant'])[V]; q=np.argwhere(W); print('창 앞 막힌 칸',len(q),[(int(x)+O[0],int(y)+O[1],int(z)+O[2]) for y,z,x in q[:8]])
print('물 바뀜',int((TT['fluid'][A]&(A!=V)).sum()),'물 옆 새 빈칸',int(((TT['air'][V]&~TT['air'][A])&ND.binary_dilation(TT['fluid'][V],iterations=1)).sum()))
g=(V!=A)&np.isin(names(V),['gravel','sand','red_sand']); print('떨어질 모래·자갈',int((g[1:]&TT['air'][V[:-1]]).sum()))

E_=np.load('_학원들머리.npy'); print('들어가는 자리 닿음',[(tuple(int(v) for v in e),bool(R['후'][max(e[1]-O[1]-1,0):e[1]-O[1]+2,e[2]-O[2],e[0]-O[0]].any())) for e in E_])
