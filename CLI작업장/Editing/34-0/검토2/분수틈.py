"""모서리로도 안 닿아 정말 틈이 보이는 것: 반 칸 격자를 26방향으로 이어 봄(잎·풀·물 뺌)"""
from 공 import *
b=(3060,3176,3162,3278,70,170); V=rdw(*b); O=(b[0],b[4],b[2]); X0,Y0,Z0=O; n=names(V); K=np.array(io.REG.keys+['?']).astype(str)[V]; T=TT; H,Z,X=V.shape; ii,jj=np.mgrid[:Z,:X]; R=np.hypot(ii+Z0-3219,jj+X0-3117)<=45
lf=np.char.endswith(n,'_leaves'); so=~(T['air']|T['plant']|T['fluid'])[V]&~lf&(np.char.find(n,'vine')<0); W=V.copy(); W[~so]=AIR; g=half(W)
for t,st in(('면',None),('모서리까지',np.ones((3,3,3)))):
    l,_=ND.label(g,st); e=np.unique(np.concatenate([l[0].ravel(),l[:,0].ravel(),l[:,-1].ravel(),l[:,:,0].ravel(),l[:,:,-1].ravel()])); f=g&~np.isin(l,e); l2,k=ND.label(f,np.ones((3,3,3))); print(t,'떨어진 덩이',k)
    if st is None: continue
    for j,s in enumerate(ND.find_objects(l2),1):
        q=np.unique(np.argwhere(l2==j)//2,axis=0); q=[a for a in q if R[a[1],a[2]]]
        if q: a=q[0]; m=[(int(c[2]+X0),int(c[0]+Y0),int(c[1]+Z0),K[tuple(c)].replace('minecraft:','')[:40]) for c in q]; up=K[a[0]+1,a[1],a[2]].replace('minecraft:','')[:30]; dn=K[a[0]-1,a[1],a[2]].replace('minecraft:','')[:30]; print('  ',len(q),m[:4],'위',up,'| 밑',dn)
pot=np.isin(n,['flower_pot'])|np.char.startswith(n,'potted_'); q=np.argwhere(pot[1:]&pot[:-1]&R[None]); print('화분 위 화분',[(int(a[2]+X0),int(a[0]+Y0+1),int(a[1]+Z0)) for a in q]); 
low=pot|np.isin(n,['campfire','stonecutter','lantern','candle'])|np.char.endswith(n,'_candle')|np.char.endswith(n,'_bed')|(np.char.endswith(n,'_trapdoor')&(np.char.find(K,'half=bottom')>=0)&(np.char.find(K,'open=false')>=0))
hg=np.char.find(K,'hanging=true')>=0; ta=np.isin(n,['iron_chain','chain']); q=low[:-1]&so[1:]&~hg[:-1]&~hg[1:]&~ta[1:]&R[None]; print('그 밖의 낮은 블록 위에 얹힌 것',int(q.sum()),[(int(a[2]+X0),int(a[0]+Y0+1),int(a[1]+Z0),str(n[a[0]+1,a[1],a[2]]),'/',str(n[tuple(a)])) for a in np.argwhere(q)[:14]])
eyes(V,O,[('화분 위 화분 (3157,95,3209)',(3153.5,95.6,3206.5),(3157.5,95,3209.5),50),('울타리 (3135~3138,92,3255)',(3132,93,3250),(3137,92,3255.5),65),('위층 기둥 (3112,104,3214)',(3106,101,3208),(3114,103,3216),65)],'검토2_마지막_틈.png',size=(640,440),cols=3)
