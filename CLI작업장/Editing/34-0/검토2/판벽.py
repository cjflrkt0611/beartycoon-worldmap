"""판판한 벽(한 평면에 이어진 바위 옆면), 1칸 폭 계단 덩어리, 돌 테 줄, 외톨이 흙, 자연물로 센 인공 돌"""
from 세계 import *
A,V=two(); na,nv=names(A),names(V); H,Z,X=V.shape; T=TT; EA,EV=E_(A)|T['fluid'][A],E_(V)|T['fluid'][V]; ii,jj=np.mgrid[:Z,:X]; cM=(A!=V).any(0)
RK=['stone','andesite','tuff','cobblestone','mossy_cobblestone','moss_block','gravel']; SOIL=['dirt','grass_block','coarse_dirt','rooted_dirt','podzol']
near=ND.binary_dilation(cM,iterations=1)
def planes(E,n,kinds):
    o=[]; m=np.isin(n,kinds)&near[None]
    for ax,d,t in((1,1,'북향'),(1,-1,'남향'),(2,1,'서향'),(2,-1,'동향')):
        e=m&np.roll(E,d,ax); st=np.zeros((3,3,3),bool); st[1,1,1]=st[0,1,1]=st[2,1,1]=True; st[(1,1,0) if ax==1 else (1,0,1)]=st[(1,1,2) if ax==1 else (1,2,1)]=True; l,k=ND.label(e,st); c=np.bincount(l.ravel())
        for j,s in enumerate(ND.find_objects(l),1):
            if c[j]>=45: hh=s[0].stop-s[0].start; ww=(s[2] if ax==1 else s[1]); ww=ww.stop-ww.start; o.append((int(c[j]),t,'x',s[2].start+X0,s[2].stop-1+X0,'y',s[0].start+Y0,s[0].stop-1+Y0,'z',s[1].start+Z0,s[1].stop-1+Z0,f'폭{ww}높이{hh}'))
    return sorted(o,key=lambda a:-a[0])
print('판판한 벽 전(흙 포함) 45칸↑'); [print('  ',*a) for a in planes(EA,na,RK+SOIL)[:6]]
print('판판한 벽 후 45칸↑'); [print('  ',*a) for a in planes(EV,nv,RK+SOIL)[:22]]
def top(W): s=~(E_(W)|T['tree'][W]); s[-1]=False; g=H-1-s[::-1].argmax(0); return g
gA,gV=top(A),top(V); tV=nv[gV,ii,jj]; tA=na[gA,ii,jj]
def st4(g,n=4):
    r=np.zeros((Z,X),bool)
    for ax in(0,1):
        d=np.diff(g,axis=ax,append=np.take(g,[-1],axis=ax))
        for sg in(1,-1): k=ND.uniform_filter1d((d==sg).astype(float),n,axis=ax)>.99; r|=ND.maximum_filter1d(k,n,axis=ax)
    return r
for t,g,tt in(('전',gA,tA),('후',gV,tV)):
    r=st4(g)&cM&np.isin(tt,RK+SOIL+['mud']); l,k=ND.label(r,np.ones((3,3))); c=np.bincount(l.ravel())[1:]; o=np.argsort(-c)[:12]; sl=ND.find_objects(l); print(t,'1칸 폭·1칸 높이 계단 4단↑ 열',int(r.sum()),[(int(c[j]),(sl[j][1].start+X0,sl[j][0].start+Z0),(sl[j][1].stop-1+X0,sl[j][0].stop-1+Z0)) for j in o if c[j]>=25])
# 돌 테: 1칸 턱 가장자리에 새로 생긴 돌이 풀·진흙 사이에서 한 줄(폭 1)로 이어짐
rk=np.isin(tV,['stone','andesite','tuff','cobblestone','mossy_cobblestone']); g3=ND.uniform_filter(np.isin(tV,['mud','grass_block']).astype(float),5); ln=rk&cM&~np.isin(tA,RK)&(g3>.5)&(ND.uniform_filter(rk.astype(float),3)<.5); l,k=ND.label(ln,np.ones((3,3))); c=np.bincount(l.ravel())[1:]; sl=ND.find_objects(l); print('진흙·풀밭 턱을 따라 한 줄로 낀 돌',int(ln.sum()),'8칸↑ 줄',int((c>=8).sum()))
for j in np.argsort(-c)[:22]: s=sl[j]; m=l[s]==j+1; print('  ',int(c[j]),(s[1].start+X0,int(gV[s][m].min()+Y0),s[0].start+Z0),(s[1].stop-1+X0,s[0].stop-1+Z0),collections.Counter(tV[s][~m].tolist()).most_common(2))
# 이끼 줄
ms=(tV=='moss_block')&cM&(tA!='moss_block'); l,k=ND.label(ms,np.ones((3,3))); c=np.bincount(l.ravel())[1:]; sl=ND.find_objects(l); L=[]
for j in range(k):
    s=sl[j]; m=l[s]==j+1; w=ND.distance_transform_cdt(np.pad(m,1),'chessboard').max(); ex=max(m.shape)
    if ex>=12 and w<=1: L.append((int(c[j]),(s[1].start+X0,int(gV[s][m].min()+Y0),s[0].start+Z0),(s[1].stop-1+X0,s[0].stop-1+Z0)))
print('이끼 윗면 새로',int(ms.sum()),'길이 12칸↑ 폭 1~2 이끼 띠',len(L),sorted(L,key=lambda a:-a[0])[:14])
# 외톨이 흙·잔디: 바위 속 1~3칸
so=np.isin(tV,SOIL); l,k=ND.label(so); c=np.bincount(l.ravel()); rd=ND.uniform_filter(rk.astype(float),5); q=so&(c[l]<=3)&(rd>.45)&near; print('바위 속 1~3칸 흙·잔디',int(q.sum()),collections.Counter(tV[q].tolist()),[(int(b+X0),int(gV[a,b]+Y0),int(a+Z0)) for a,b in np.argwhere(q)[::max(1,int(q.sum()//14))]])
# 자연물로 센 인공 돌: 바뀐 칸 가운데 원래 돌이고 옛 지면 위로 솟았거나 별 보던 터 안
OX,OZ=1745,4445
bk=np.argwhere(np.isin(na,['oxidized_copper','oxidized_cut_copper','weathered_copper','ochre_froglight'])); print('별 보던 터 가운데',P([bk.mean(0).round()])) 
oc=bk.mean(0).round(); r=np.hypot(ii-oc[1],jj-oc[2]); q=(A!=V)&(r<=19)[None]; print('별 보던 터 반경 19 안 바뀐 칸',int(q.sum()),collections.Counter([f'{a}→{b_}' for a,b_ in zip(na[q],nv[q])]).most_common(14))
