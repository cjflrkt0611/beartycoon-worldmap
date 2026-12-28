"""2·4·5번 수치: 같은 폭 계단, 곧은 단, 흙벽, 구멍, 바늘, 담 밑 빈칸, 진흙 위 돌 줄"""
from 세계 import *
A,V=two(); na,nv=names(A),names(V); H,Z,X=V.shape; T=TT; EA,EV=E_(A),E_(V); ii,jj=np.mgrid[:Z,:X]
def top(W): s=~(E_(W)|T['tree'][W]); s[-1]=False; g=H-1-s[::-1].argmax(0); return g
gA,gV=top(A),top(V); tA,tV=na[gA,ii,jj],nv[gV,ii,jj]
SOIL=['dirt','grass_block','coarse_dirt','rooted_dirt','podzol','packed_mud']; RK=['stone','andesite','tuff','cobblestone','mossy_cobblestone','gravel','diorite','moss_block']
R=dict(별채언덕=(1770,1900,4534,4640),북둑=(1636,1908,4424,4534),동물가=(1816,1926,4492,4640),서언덕=(1664,1776,4578,4722))
def steps(g,t,m):
    """한 칸 폭 한 칸 높이 계단(기울기 1)이 한 방향으로 5칸 넘게: 그런 칸 비율"""
    r=np.zeros(g.shape,bool)
    for ax in(0,1):
        d=np.diff(g,axis=ax,append=np.take(g,[-1],axis=ax)); 
        for sg in(1,-1):
            e=(d==sg); k=ND.uniform_filter1d(e.astype(float),5,axis=ax)>.99; r|=ND.maximum_filter1d(k,5,axis=ax)&True
    return int((r&m).sum())
def straight(g,m,n=9):
    r=0; o=[]
    for ax in(0,1):
        e=(g!=np.roll(g,1,ax))&m; L=ND.uniform_filter1d(e.astype(float),n,axis=1-ax); q=L>.99; r+=int(q.sum()); o.append(q)
    return r,o
def side(W,n):
    a=T['air'][W]|T['plant'][W]; q=np.zeros_like(a); q[:,1:]|=a[:,:-1]; q[:,:-1]|=a[:,1:]; q[:,:,1:]|=a[:,:,:-1]; q[:,:,:-1]|=a[:,:,1:]; return np.isin(n,SOIL)&q
sA,sV=side(A,na),side(V,nv)
for k,(x0,x1,z0,z1) in R.items():
    m=np.zeros((Z,X),bool); m[z0-Z0:z1-Z0,x0-X0:x1-X0]=True; art=~np.isin(tA,SOIL+RK+['mud','clay','muddy_mangrove_roots','coal_ore','iron_ore','copper_ore','granite']); m&=~art
    slo=lambda g:(ND.maximum_filter(g,3)-ND.minimum_filter(g,3)>=2)&m
    print(k,'열',int(m.sum()),'비탈열',int(slo(gA).sum()),'→',int(slo(gV).sum()),'| 5칸↑ 45도 고른 계단 열',steps(gA,tA,m),'→',steps(gV,tV,m),'| 9칸↑ 곧은 턱',straight(gA,m)[0],'→',straight(gV,m)[0],'| 흙·잔디 옆면',int((sA&m[None]).sum()),'→',int((sV&m[None]).sum()),'| 2칸↑ 이어진 흙벽 칸',*[int(((s&np.roll(s,1,0))&m[None]).sum()) for s in(sA,sV)])
# 후: 45도 계단 덩어리
r=np.zeros((Z,X),bool)
for ax in(0,1):
    d=np.diff(gV,axis=ax,append=np.take(gV,[-1],axis=ax))
    for sg in(1,-1): k=ND.uniform_filter1d((d==sg).astype(float),5,axis=ax)>.99; r|=ND.maximum_filter1d(k,5,axis=ax)
cM=(A!=V).any(0); r&=np.isin(tV,RK+SOIL+['mud']); l,k=ND.label(r,np.ones((3,3))); L=[]
for j,s in enumerate(ND.find_objects(l),1):
    c=int((l[s]==j).sum()); 
    if c>=40: q=(l[s]==j); L.append((c,'x',s[1].start+X0,s[1].stop-1+X0,'z',s[0].start+Z0,s[0].stop-1+Z0,'y',int(gV[s][q].min()+Y0),int(gV[s][q].max()+Y0),'이번에 바뀐 열',int((cM[s]&q).sum()),collections.Counter(tV[s][q].tolist()).most_common(2)))
print('45도 고른 계단 덩어리(후)'); [print('  ',*a) for a in sorted(L,key=lambda a:-a[0])[:22]]
q,o=straight(gV,np.ones((Z,X),bool),12)
for ax in(0,1):
    l,k=ND.label(ND.maximum_filter1d(o[ax],12,axis=1-ax)&(gV!=np.roll(gV,1,ax))); L=[]
    for j,s in enumerate(ND.find_objects(l),1):
        c=int((l[s]==j).sum())
        if c>=14 and (cM[s]&(l[s]==j)).sum()>=5: L.append((c,'x',s[1].start+X0,s[1].stop-1+X0,'z',s[0].start+Z0,s[0].stop-1+Z0,'y',int(gV[s].min()+Y0),int(gV[s].max()+Y0),collections.Counter(tV[s].ravel().tolist()).most_common(2)))
    print('곧은 턱 14칸↑ 축',ax); [print('  ',*a) for a in sorted(L,key=lambda a:-a[0])[:14]]
