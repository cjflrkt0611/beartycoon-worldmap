from 세계 import *
A,V=two(); na,nv=names(A),names(V); H,Z,X=V.shape; T=TT; ii,jj=np.mgrid[:Z,:X]
def top(W): s=~(E_(W)|T['tree'][W]); s[-1]=False; return H-1-s[::-1].argmax(0)
gA,gV=top(A),top(V); tV=nv[gV,ii,jj]
def show(t,x0,x1,z0,z1,g=gV):
    print(t,'x',x0,'~',x1); [print(z,' '.join(f'{int(g[z-Z0,x-X0])+Y0:3d}' for x in range(x0,x1+1))) for z in range(z0,z1+1)]
show('길 북쪽 끝 밑(후)',1796,1816,4540,4564); show('북쪽 둑 가운데(후)',1770,1796,4503,4522); show('북쪽 둑 동쪽(후)',1826,1850,4476,4496)
for x,z in((1872,4595),(1858,4629),(1811,4541),(1840,4562),(1854,4567),(1798,4589),(1765,4633)):
    print((x,z),'전',[[int(gA[z+a-Z0,x+c-X0])+Y0 for c in(-1,0,1)] for a in(-1,0,1)],'후',[[int(gV[z+a-Z0,x+c-X0])+Y0 for c in(-1,0,1)] for a in(-1,0,1)],str(tV[z-Z0,x-X0]))
# 별 보던 터: 북쪽 둑 상자 안 프로그라이트
bk=np.argwhere(nv[:,:4480-Z0]=='ochre_froglight'); print('빛나는 구',P(bk)); o=bk[0]; r=np.hypot(ii-o[1],jj-o[2])
q=(A!=V)&(r<=19)[None]; print('반경 19 안 바뀐 칸',int(q.sum()),collections.Counter([f'{a}→{b_}' for a,b_ in zip(na[q],nv[q])]).most_common(30))
RKN=['stone','andesite','tuff','cobblestone','mossy_cobblestone','gravel','diorite']; q2=q&np.isin(na,RKN); print('그중 원래 돌',[(str(na[tuple(a)]),str(nv[tuple(a)]),*P([a])[0],round(float(r[a[1],a[2]]),1)) for a in np.argwhere(q2)][:40])
# 벽 바깥 발치 높이 변화
w=(r>=16)&(r<=24)&((gA!=gV)); print('벽 둘레 16~24칸 높이 바뀐 열',int(w.sum()),collections.Counter((gV-gA)[w].tolist()))
# 돌 솟음(옛 지면 위) 남은 것·없어진 것 모두
SO=np.isin(na,['grass_block','dirt','mud','moss_block','coarse_dirt','podzol']); gs=np.where(SO.any(0),H-1-SO[::-1].argmax(0),0); med=ND.percentile_filter(gs,50,size=9); Y=np.arange(H)[:,None,None]; st=np.isin(na,RKN)&(Y>med); l,k=ND.label(st&(r<=55)[None],np.ones((3,3,3))); 
for j,s in enumerate(ND.find_objects(l),1):
    m=l[s]==j; n=int(m.sum()); 
    if 4<=n<=40 and s[0].stop-s[0].start>=2: print('  돌',n,'→',int((m&~E_(V)[s]&np.isin(nv[s],RKN+['moss_block'])).sum()),'x',s[2].start+X0,s[2].stop-1+X0,'y',s[0].start+Y0,s[0].stop-1+Y0,'z',s[1].start+Z0,s[1].stop-1+Z0,'가운데에서',round(float(r[s[1].start,s[2].start]),0))
