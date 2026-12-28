"""분수(3117,3219) 반지름 45: 반 칸 격자로 떠 있는 덩이, 낮은 블록 위에 얹혀 틈이 보이는 것"""
from 공 import *
b=(3060,3176,3162,3278,70,170); V=rdw(*b); O=(b[0],b[4],b[2]); X0,Y0,Z0=O; H,Z,X=V.shape; A=put(V.copy(),O,['분수'],'b'); ii,jj=np.mgrid[:Z,:X]; R=np.hypot(ii+Z0-3219,jj+X0-3117)<=45; K=np.array(io.REG.keys+['?']).astype(str); T=TT
import inspect; print(inspect.getsource(half)[:700])
def run(W,t,show):
    n=names(W); k=K[W]; air=T['air'][W]; pl=T['plant'][W]|np.char.endswith(n,'_leaves')|np.char.endswith(n,'vine')|np.char.endswith(n,'vines'); fl=T['fluid'][W]; so=~air&~pl&~fl; leaf=np.char.endswith(n,'_leaves')
    # 1) 면으로 안 이어진 덩이
    l,_=ND.label(so); e=np.unique(np.concatenate([l[0].ravel(),l[:,0].ravel(),l[:,-1].ravel(),l[:,:,0].ravel(),l[:,:,-1].ravel()])); f=so&~np.isin(l,e)&R[None]; l2,_=ND.label(f); L=[]
    for j,s in enumerate(ND.find_objects(l2),1): m=l2[s]==j; L.append((int(m.sum()),(s[2].start+X0,s[0].start+Y0,s[1].start+Z0),dict(collections.Counter(n[s][m].tolist()).most_common(3))))
    print(t,'면으로 안 이어진 덩이',len(L),'칸',int(f.sum())); [print('   ',*a) for a in sorted(L,key=lambda a:-a[0])[:show]]
    # 2) 반 칸 격자(잎·식물·물 뺌)
    W2=W.copy(); W2[~so]=AIR; g=half(W2); l,_=ND.label(g); e=np.unique(np.concatenate([l[0].ravel(),l[:,0].ravel(),l[:,-1].ravel(),l[:,:,0].ravel(),l[:,:,-1].ravel()])); f2=g&~np.isin(l,e); c=np.zeros_like(so)
    for a in(0,1):
        for b_ in(0,1):
            for d in(0,1): c|=f2[a::2,b_::2,d::2]
    c&=so&R[None]&~f; l2,_=ND.label(c,np.ones((3,3,3))); L=[]
    for j,s in enumerate(ND.find_objects(l2),1): m=l2[s]==j; L.append((int(m.sum()),(s[2].start+X0,s[0].start+Y0,s[1].start+Z0),(s[2].stop-1+X0,s[0].stop-1+Y0,s[1].stop-1+Z0),dict(collections.Counter(n[s][m].tolist()).most_common(3))))
    print(t,'반 칸 틈 때문에 떠 보이는 덩이',len(L),'칸',int(c.sum())); [print('   ',*a) for a in sorted(L,key=lambda a:-a[0])[:show]]
    # 3) 낮은 블록 위에 얹힌 것
    bs=(np.char.find(k,'_slab[')>=0)&(np.char.find(k,'type=bottom')>=0); low=dict(반블록=bs,깔개=np.char.endswith(n,'_carpet'),흙길=np.isin(n,['dirt_path','farmland']),등불류=np.isin(n,['lantern','soul_lantern','campfire','flower_pot','candle'])|np.char.endswith(n,'_candle'),뚜껑문=(np.char.endswith(n,'_trapdoor')&(np.char.find(k,'half=bottom')>=0)&(np.char.find(k,'open=false')>=0)),계단=(np.char.endswith(n,'_stairs')&(np.char.find(k,'half=bottom')>=0)),압력판=np.char.endswith(n,'_pressure_plate'))
    hang=np.isin(n,['lantern','soul_lantern'])&(np.char.find(k,'hanging=true')>=0)
    for nm_,m in low.items():
        u=np.zeros_like(so); u[1:]=m[:-1]; q=u&(so|(np.char.endswith(n,'_carpet')))&R[None]&~hang; L=collections.Counter(); B=np.full_like(n,''); B[1:]=n[:-1]
        print(t,'위에 얹힘',nm_,int(q.sum()),collections.Counter([f'{a}/{b_}' for a,b_ in zip(n[q],B[q])]).most_common(6),[(int(a[2]+X0),int(a[0]+Y0),int(a[1]+Z0)) for a in np.argwhere(q)[:show]] if nm_!='계단' else '')
    # 4) 밑이 빈 블록(위·옆 어느 하나로만 붙음): 밑이 공기고 옆 네 면도 공기, 위만 붙음
    dn=np.zeros_like(so); dn[1:]=so[:-1]; sd=np.zeros_like(so); sd[:,1:]|=so[:,:-1]; sd[:,:-1]|=so[:,1:]; sd[:,:,1:]|=so[:,:,:-1]; sd[:,:,:-1]|=so[:,:,1:]; q=so&~dn&~sd&R[None]&~f&~hang&~np.isin(n,['chain','iron_chain']); print(t,'위로만 매달린 블록',int(q.sum()),collections.Counter(n[q].tolist()).most_common(6),[(int(a[2]+X0),int(a[0]+Y0),int(a[1]+Z0),str(n[tuple(a)])) for a in np.argwhere(q)[:show]])
    # 5) 물 위에 얹힌 받침 없는 기둥
    wt=np.zeros_like(so); wt[1:]=fl[:-1]; q=so&wt&~sd&R[None]&~f; print(t,'물 위에 선 블록(옆 안 붙음)',int(q.sum()),[(int(a[2]+X0),int(a[0]+Y0),int(a[1]+Z0),str(n[tuple(a)])) for a in np.argwhere(q)[:show]])
run(A,'고치기 전',4); run(V,'지금',30)
wl=lambda W:T['fluid'][W]; print('물 칸 바뀜',int((wl(A)!=wl(V)).sum())); E=T['air'][V]|T['plant'][V]; w=T['source'][V]; nb=np.zeros_like(w); nb[:,1:]|=w[:,:-1]; nb[:,:-1]|=w[:,1:]; nb[:,:,1:]|=w[:,:,:-1]; nb[:,:,:-1]|=w[:,:,1:]; nb[:-1]|=w[1:]; q=E&nb&R[None]; E0=T['air'][A]|T['plant'][A]; print('원천 물 옆·밑 빈칸 지금',int(q.sum()),'이번에 새로',int((q&~E0).sum()))
n=names(V); KK=K[V]
for x,z,y0,y1 in((3112,3214,99,107),(3122,3224,99,107),(3113,3215,99,107),(3157,3209,92,97),(3117,3219,110,117),(3097,3255,89,95),(3084,3243,89,96),(3119,3217,101,107),(3137,3255,88,95),(3157,3199,94,100)):
    print((x,z),[(y,KK[y-Y0,z-Z0,x-X0].replace('minecraft:','')[:46]) for y in range(y1,y0-1,-1)])
