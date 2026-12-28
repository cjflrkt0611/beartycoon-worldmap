"""다시 재기 3: 늘어난 흙 옆면 자리(마당 밖, 풀에 안 가린 것), 새 웅덩이, 다리 밑, 선돌 1칸, 문·통행"""
from 세계2 import *
A,M,V=three(); N=[names(W) for W in(A,M,V)]; G=[top(W) for W in(A,M,V)]; H,Z,X=V.shape; ii,jj=np.mgrid[:Z,:X]
bx=lambda x0,x1,z0,z1:(jj+X0>=x0)&(jj+X0<=x1)&(ii+Z0>=z0)&(ii+Z0<=z1)
def side(W,n,a): q=np.zeros_like(a); q[:,1:]|=a[:,:-1]; q[:,:-1]|=a[:,1:]; q[:,:,1:]|=a[:,:,:-1]; q[:,:,:-1]|=a[:,:,1:]; return np.isin(n,SOIL)&q
yard=bx(1796,1862,4552,4660)
S=[side(W,n,E_(W)) for W,n in zip((A,M,V),N)]; Q=[side(W,n,TT['air'][W]) for W,n in zip((A,M,V),N)]; two=lambda s:s&(np.roll(s,1,0)|np.roll(s,-1,0)); Y=np.arange(H)[:,None,None]
yl=(yard[None]&(Y+Y0>=2)&(Y+Y0<=8))
for t,m in dict(북둑=bx(1636,1908,4424,4534),별채언덕=bx(1770,1899,4534,4639),동물가=bx(1836,1925,4492,4599),서언덕=bx(1664,1775,4578,4721)).items():
    print(t,'마당 뺀 흙 옆면 처음/앞판/지금',[int((s&m[None]&~yl).sum()) for s in S],'풀에 안 가린 것',[int((s&m[None]&~yl).sum()) for s in Q],'2칸↑ 벽',[int((two(s)&m[None]&~yl).sum()) for s in S])
new=S[2]&~yl&bx(1636,1930,4424,4722)[None]; two_=two(new)
for nm_,s_ in(('흙 옆면 무리',new),('2칸↑ 벽 무리',two_)):
    l,k=ND.label(ND.binary_dilation(s_.any(0),np.ones((3,3)))); R=[]
    for j,s in enumerate(ND.find_objects(l),1): c=int((s_[(slice(None),)+s]&(l[s]==j)[None]).sum()); w=s_[(slice(None),)+s]&(l[s]==j)[None]; y=np.nonzero(w.any((1,2)))[0]; c0=int((S[1][(slice(None),)+s]&(l[s]==j)[None]).sum()); R.append((c,'앞판',c0,(s[1].start+X0,s[0].start+Z0),(s[1].stop-1+X0,s[0].stop-1+Z0),'y',int(y.min()+Y0),int(y.max()+Y0)))
    print(nm_); [print('  ',*a) for a in sorted(R,key=lambda a:-a[0])[:9]]
ch=(M!=V); q=new&ch; print('이번에 새로 깐 흙·잔디 옆면',int(q.sum()),collections.Counter([f'{a}→{b_}' for a,b_ in zip(N[1][q],N[2][q])]).most_common(6),'그중 처음에도 같은 블록',int((q&(A==V)).sum()))
# 웅덩이
g=[x+Y0 for x in G]
for t,(x0,x1,z0,z1) in dict(큰웅덩이=(1777,1790,4563,4575)).items():
    for k,nm_ in((0,'처음'),(1,'앞판'),(2,'지금')): print(t,nm_); [print('  ',z,[int(v) for v in g[k][z-Z0,x0-X0:x1+1-X0]],''.join('~' if TT['fluid'][(A,M,V)[k]][:,z-Z0,x-X0].any() else '.' for x in range(x0,x1+1))) for z in range(z0,z1+1)]
for x,z in((1790,4562),(1851,4577),(1882,4577),(1783,4594),(1879,4604),(1790,4630)): print((x,z),'처음',g[0][z-1-Z0:z+3-Z0,x-1-X0:x+4-X0].tolist(),'지금',g[2][z-1-Z0:z+3-Z0,x-1-X0:x+4-X0].tolist())
print('다리 밑',[(z,[(x,[str(N[2][y-Y0,z-Z0,x-X0]) for y in(-14,-13,-12)]) for x in(1616,1619,1623)]) for z in(4867,4880)],[(1617,[str(N[2][y-Y0,4863-Z0,1617-X0]) for y in(-14,-13,-12)])])
for y in range(-2,6): 
    r=[(str(N[0][y-Y0,28,x-X0]),str(N[2][y-Y0,28,x-X0])) for x in(1704,1705)]; print('선돌 1704',y,r) if any(a!=b_ for a,b_ in r) else 0
D=[]
for W in(A,V):
    E=E_(W); s=np.nonzero((~E[:-2]&E[1:-1]&E[2:])[:,4704-Z0,1840-X0])[0]+1; D.append(walk(W,(int(s[np.abs(s+Y0).argmin()]),4704-Z0,1840-X0))[0]>=0)
f=np.zeros((H,Z,X),bool); f[1:]=~np.isin(N[0][:-1],NAT)&~E_(A)[:-1]; dr=np.argwhere(np.char.endswith(N[0],'_door')&np.array(['half=lower' in q for q in io.REG.keys]+[False])[A]); bad=[P([d])[0] for d in dr if D[0][d[0],d[1]-1:d[1]+2,d[2]-1:d[2]+2].any() and not D[1][max(d[0]-1,0):d[0]+2,d[1]-1:d[1]+2,d[2]-1:d[2]+2].any()]
ds=np.char.endswith(N[0],'_door')|np.char.endswith(N[0],'pane')|np.char.endswith(N[0],'glass')|(N[0]=='iron_bars'); print('건물 바닥 닿음',int((D[0]&f).sum()),'→',int((D[1]&f).sum()),'못 닿게 된 문',bad,'문·창 새로 막힘',int((ND.binary_dilation(ds,np.ones((3,3,3)))&E_(A)&~E_(V)).sum()))
