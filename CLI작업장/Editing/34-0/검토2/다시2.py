"""다시 재기 2: 5~9, 11, 12, 14, 15번 모양"""
from 세계2 import *
A,M,V=three(); N=[names(W) for W in(A,M,V)]; G=[top(W) for W in(A,M,V)]; H,Z,X=V.shape; ii,jj=np.mgrid[:Z,:X]; TP=[n[g,ii,jj] for n,g in zip(N,G)]; cM=(A!=V).any(0)
bx=lambda x0,x1,z0,z1:(jj+X0>=x0)&(jj+X0<=x1)&(ii+Z0>=z0)&(ii+Z0<=z1)
def st4(g,n=4):
    r=np.zeros((Z,X),bool)
    for ax in(0,1):
        d=np.diff(g,axis=ax,append=np.take(g,[-1],axis=ax))
        for sg in(1,-1): k=ND.uniform_filter1d((d==sg).astype(float),n,axis=ax)>.99; r|=ND.maximum_filter1d(k,n,axis=ax)
    return r
def lines(g,m,n=12):
    o=[]
    for ax in(0,1):
        e=(g!=np.roll(g,1,ax))&m; k=ND.maximum_filter1d((ND.uniform_filter1d(e.astype(float),n,axis=1-ax)>.99).astype(np.uint8),n,axis=1-ax).astype(bool)&e; o.append(k)
    return o
nat=np.isin(TP[2],SOIL+RK+['mud','moss_block']); NB=bx(1636,1908,4424,4534)
for t,g,tp in zip(('처음','앞판','지금'),G,TP):
    a=np.isin(tp,SOIL+RK+['mud','moss_block']); o=lines(g,a&NB); s=st4(g)&NB&a; print('5 북둑',t,'12칸↑ 곧은 턱',int(sum(q.sum() for q in o)),'1x1 계단 4단↑ 열',int(s.sum()))
o=lines(G[2],nat)
for ax in(0,1):
    l,k=ND.label(ND.binary_dilation(o[ax]&cM,np.ones((3,3)))); R=[]
    for j,s in enumerate(ND.find_objects(l),1):
        q=(l[s]==j)&o[ax][s]&cM[s]; c=int(q.sum())
        if c>=14: R.append((c,(s[1].start+X0,s[0].start+Z0),(s[1].stop-1+X0,s[0].stop-1+Z0),'y',int(G[2][s][q].min()+Y0),int(G[2][s][q].max()+Y0),collections.Counter(TP[2][s][q].tolist()).most_common(1)[0][0]))
    print('  지금 곧은 턱 축',ax,sorted(R,key=lambda a:-a[0])[:10])
s=st4(G[2])&cM&nat; l,k=ND.label(s,np.ones((3,3))); print('  지금 1x1 계단 무리',sorted([(int((l[q]==j).sum()),(q[1].start+X0,q[0].start+Z0),(q[1].stop-1+X0,q[0].stop-1+Z0)) for j,q in enumerate(ND.find_objects(l),1)],key=lambda a:-a[0])[:6])
print('6 경사판 높이(지금) x1802~1813'); [print('  ',z,[int(v)+Y0 for v in G[2][z-Z0,1802-X0:1814-X0]]) for z in range(4546,4557)]; print('  네모 x1798~1804',[[int(v)+Y0 for v in G[2][z-Z0,1798-X0:1805-X0]] for z in range(4549,4555)])
def side(W,n): a=E_(W); q=np.zeros_like(a); q[:,1:]|=a[:,:-1]; q[:,:-1]|=a[:,1:]; q[:,:,1:]|=a[:,:,:-1]; q[:,:,:-1]|=a[:,:,1:]; return np.isin(n,SOIL)&q
S=[side(W,n) for W,n in zip((A,M,V),N)]; two=lambda s:s&(np.roll(s,1,0)|np.roll(s,-1,0))
for t,m in dict(북둑=NB,별채언덕=bx(1770,1899,4534,4639),동물가=bx(1836,1925,4492,4599),서언덕=bx(1664,1775,4578,4721),별채동쪽=bx(1872,1889,4612,4627),다리밑=bx(1614,1626,4860,4882)).items(): print('7·14',t,'흙·잔디 옆면',[int(s[:,m].sum()) for s in S],'2칸↑',[int(two(s)[:,m].sum()) for s in S])
rg=ND.maximum_filter(G[2],9)-ND.minimum_filter(G[2],9); d=ND.uniform_filter(S[2].sum(0).astype(float),9); m=S[2].any(0)&(rg>=4)&(d>.18)&(bx(1636,1926,4424,4722)); l,_=ND.label(ND.binary_dilation(m,np.ones((3,3)))); print('  지금 무리',sorted([(int(S[2][(slice(None),)+s][:,(l[s]==j)&m[s]].sum()),(s[1].start+X0,s[0].start+Z0),(s[1].stop-1+X0,s[0].stop-1+Z0)) for j,s in enumerate(ND.find_objects(l),1)],key=lambda a:-a[0])[:6])
R3=['stone','andesite','tuff','cobblestone','mossy_cobblestone']
for t,k in(('앞판',1),('지금',2)):
    tp,g=TP[k],G[k]; c0=(( A!=(M if k==1 else V)).any(0)); rk=np.isin(tp,R3); g3=ND.uniform_filter(np.isin(tp,['mud','grass_block']).astype(float),5); ln=rk&c0&~np.isin(TP[0],R3+['gravel'])&(g3>.5)&(ND.uniform_filter(rk.astype(float),3)<.5); l,n=ND.label(ln,np.ones((3,3))); c=np.bincount(l.ravel())[1:]; sl=ND.find_objects(l); print('8 돌 테',t,int(ln.sum()),'8칸↑ 줄',int((c>=8).sum()),[(int(c[j]),(sl[j][1].start+X0,sl[j][0].start+Z0),(sl[j][1].stop-1+X0,sl[j][0].stop-1+Z0)) for j in np.argsort(-c)[:5]])
    ms=(tp=='moss_block')&c0&(TP[0]!='moss_block'); l,n=ND.label(ms,np.ones((3,3))); Q=[]
    for j,s in enumerate(ND.find_objects(l),1):
        q=l[s]==j; w=ND.distance_transform_cdt(np.pad(q,1),'chessboard').max()
        if max(q.shape)>=12 and w<=1: Q.append((int(q.sum()),(s[1].start+X0,s[0].start+Z0),(s[1].stop-1+X0,s[0].stop-1+Z0)))
    print('9 이끼 윗면',t,int(ms.sum()),'12칸↑ 폭 1~2 띠',len(Q),sorted(Q,key=lambda a:-a[0])[:5])
fam=lambda t:np.select([np.isin(t,SOIL),t=='moss_block',np.isin(t,['mud','clay','muddy_mangrove_roots']),np.isin(t,RK)],[1,2,3,4],0)
for k,m in dict(서언덕물가=(1683,1700,4640,4680),동물가=(1840,1885,4497,4540),서언덕북=(1690,1725,4598,4642),북둑가운데=(1760,1830,4480,4520)).items():
    r=[]
    for t in TP: a=fam(t)[m[2]-Z0:m[3]-Z0,m[0]-X0:m[1]-X0]; m1=(a[1:]>0)&(a[:-1]>0); m2=(a[:,1:]>0)&(a[:,:-1]>0); r.append(f'{(((a[1:]!=a[:-1])&m1).sum()+((a[:,1:]!=a[:,:-1])&m2).sum())/(m1.sum()+m2.sum()):.2f}')
    print('9 재질 갈림',k,r)
FP=np.array([[0,1,0],[1,0,1],[0,1,0]],bool)
def ratio(k,m): lip=(G[k]-ND.minimum_filter(G[k],footprint=FP)>=1)&m; return f'{(lip&np.isin(TP[k],R3+["moss_block"])).sum()/max(lip.sum(),1):.2f}'
for t,i,o_ in(('북 z4426',bx(1645,1924,4434,4441),bx(1645,1924,4418,4425)),('서 x1643',bx(1645,1654,4435,4799),bx(1633,1642,4435,4799)),('동 x1928',bx(1918,1927,4435,4799),bx(1930,1939,4435,4799))): print('11 경계',t,'안/밖 앞판',ratio(1,i),ratio(1,o_),'지금',ratio(2,i),ratio(2,o_))
r=np.hypot(ii+Z0-4436,jj+X0-1746); print('12 별 보던 터 26칸 안 처음과 다른 칸',int(((A!=M)&(r<=26)[None]).sum()),'→',int(((A!=V)&(r<=26)[None]).sum()),'높아진 열',int(((G[1]>G[0])&(r<34)).sum()),'→',int(((G[2]>G[0])&(r<34)).sum()))
nr=ND.binary_dilation(cM)
for t,k in(('앞판',1),('지금',2)):
    so=np.isin(TP[k],SOIL); l,n=ND.label(so); c=np.bincount(l.ravel()); q=so&(c[l]<=3)&(ND.uniform_filter(np.isin(TP[k],R3).astype(float),5)>.45)&nr; nd=np.isin(TP[k],R3+SOIL+['moss_block'])&(G[k]-ND.maximum_filter(G[k],footprint=FP)>=2)&cM; print('15',t,'외톨이 흙',int(q.sum()),'바늘',int(nd.sum()),[(int(x+X0),int(G[k][z,x]+Y0),int(z+Z0)) for z,x in np.argwhere(nd)][:6])
