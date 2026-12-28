"""깊은 구멍(걸어 나올 수 없는 곳), 바늘 바위, 담·길 밑 빈칸, 통행(문), 진흙 위 돌 줄, 이끼 줄, 외톨이 흙"""
from 세계 import *
A,V=two(); na,nv=names(A),names(V); H,Z,X=V.shape; T=TT; EA,EV=E_(A),E_(V); ii,jj=np.mgrid[:Z,:X]; cM=(A!=V).any(0)
def top(W): s=~(E_(W)|T['tree'][W]|T['fluid'][W]); s[-1]=False; g=H-1-s[::-1].argmax(0); return g
gA,gV=top(A),top(V); tV=nv[gV,ii,jj]; tA=na[gA,ii,jj]
# 구멍: 땅 높이만으로, 한 칸씩만 오를 수 있을 때 빠져나오지 못하는 덩이(물은 헤엄쳐 나옴)
def pits(g,W):
    wat=T['fluid'][W].any(0); wl=np.where(wat,H-1-T['fluid'][W][::-1].argmax(0),-1); h=np.where(wl>g,wl,g); ok=np.zeros((Z,X),bool); ok[[0,-1]]=True; ok[:,[0,-1]]=True
    # 거꾸로: 바깥에 닿을 수 있는 칸 = 이웃 n이 ok이고 h[n]-h[c]<=1
    while True:
        n=ok.copy()
        for ax,d in((0,1),(0,-1),(1,1),(1,-1)): hn=np.roll(h,d,ax); on=np.roll(ok,d,ax); n|=on&(hn-h<=1)
        if (n==ok).all(): break
        ok=n
    return ~ok,h
pA,_=pits(gA,A); pV,hv=pits(gV,V); q=pV&~pA; l,k=ND.label(q); print('땅에서 못 나오는 열',int(pA.sum()),'→',int(pV.sum()),'새로',int(q.sum())); L=[]
for j,s in enumerate(ND.find_objects(l),1):
    m=l[s]==j; r=ND.binary_dilation(l==j)&~(l==j); d=int(hv[r].min()-hv[s][m].max()); L.append((int(m.sum()),'가장 낮은 턱까지',d,(s[1].start+X0,int(hv[s][m].min()+Y0)+1,s[0].start+Z0),(s[1].stop-1+X0,s[0].stop-1+Z0)))
[print('  ',*a) for a in sorted(L,key=lambda a:-a[2]*100-a[0])[:20]]
# 바늘: 네 옆보다 3칸↑ 높은 외톨이 열
FP=np.array([[0,1,0],[1,0,1],[0,1,0]],bool)
for t,g,tt in(('전',gA,tA),('후',gV,tV)):
    n=np.isin(tt,['stone','andesite','tuff','cobblestone','mossy_cobblestone','moss_block','grass_block','dirt'])&(g-ND.maximum_filter(g,footprint=FP)>=2); z,x=np.nonzero(n&cM); print(t,'바늘(네 옆보다 2칸↑)',len(z),[(int(b+X0),int(g[a,b]+Y0),int(a+Z0),int(g[a,b]-ND.maximum_filter(g,footprint=FP)[a,b])) for a,b in zip(z,x)][:15])
# 담·길·건물 바로 밑이 새로 빔
NAT=['dirt','grass_block','coarse_dirt','rooted_dirt','podzol','packed_mud','mud','granite','dripstone_block','stone','andesite','diorite','tuff','deepslate','cobblestone','mossy_cobblestone','moss_block','smooth_basalt','gravel','sand','clay','calcite','coal_ore','iron_ore','copper_ore','muddy_mangrove_roots','moss_carpet']
art=~(EV|T['tree'][V]|T['fluid'][V]|np.isin(nv,NAT)); un=np.zeros_like(art); un[:-1]=art[1:]; q=un&EV&~EA; print('건물 바로 밑 새 빈칸',int(q.sum()),P(np.argwhere(q)[:10]))
sd=np.zeros_like(art); sd[:,1:]|=art[:,:-1]; sd[:,:-1]|=art[:,1:]; sd[:,:,1:]|=art[:,:,:-1]; sd[:,:,:-1]|=art[:,:,1:]
new=EV&~EA&sd; lo=np.zeros_like(new); lo[1:]=(~EV)[:-1]; l,k=ND.label(new,np.ones((3,3,3))); c=np.bincount(l.ravel())[1:]; print('건물 옆 새 빈칸',int(new.sum()),'덩이',[(int(c[j]),(s[2].start+X0,s[0].start+Y0,s[1].start+Z0),(s[2].stop-1+X0,s[0].stop-1+Y0,s[1].stop-1+Z0)) for j,s in enumerate(ND.find_objects(l)) if c[j]>=6][:20])
# 담 밑 받침 높이: 건물 열 바로 바깥 땅이 전보다 낮아진 정도
f=art.any(0); near=ND.binary_dilation(f)&~f; dd=(gA-gV); q=near&(dd>=2); print('담·건물 옆 땅이 2칸↑ 낮아진 열',int(q.sum()),[(int(b+X0),int(gV[a,b]+Y0),int(a+Z0),int(dd[a,b])) for a,b in np.argwhere(q)][:20])
# 진흙 턱에 새로 낀 돌: 바뀐 칸이 돌이고 8방 이웃 윗면 진흙이 40%↑, 폭 1
mud=np.isin(tV,['mud']); rk=np.isin(tV,['stone','andesite','tuff','cobblestone','mossy_cobblestone','moss_block'])&cM&(tA!=tV); mf=ND.uniform_filter(mud.astype(float),7); q=rk&(mf>.35); l,k=ND.label(q,np.ones((3,3))); L=[]
for j,s in enumerate(ND.find_objects(l),1): L.append((int((l[s]==j).sum()),(s[1].start+X0,int(gV[s][l[s]==j].min()+Y0),s[0].start+Z0),(s[1].stop-1+X0,s[0].stop-1+Z0)))
print('진흙 속 돌·이끼 줄',int(q.sum()),sorted(L,key=lambda a:-a[0])[:20])
