"""다시 재기 1: 저장 상태, 1~4, 10, 13번, 건물·나무·물, 뜬 칸(면 기준), 문·통행"""
from 세계2 import *
last={}
for f in L:
    d=np.load(f'합_{f}.npz',allow_pickle=True); k=np.asarray(d['keys']); print(f,len(d['c']),d['c'].min(0).tolist(),d['c'].max(0).tolist()); last.update(zip(map(tuple,d['c'].tolist()),k[d['a']].tolist()))
A,M,V=three(); p=np.array(list(last)); w=np.array(list(last.values())); i=p-np.array(O); ok=((i>=0)&(i<[V.shape[2],V.shape[0],V.shape[1]])).all(1); k=np.array(io.REG.keys)[V[i[ok,1],i[ok,2],i[ok,0]]]; print('목록 끝 상태',len(p),'상자 밖',int((~ok).sum()),'저장과 다름',int((k!=w[ok]).sum()))
na,nm,nv=names(A),names(M),names(V); EA,EM,EV=E_(A),E_(M),E_(V); H,Z,X=V.shape; T=TT; ii,jj=np.mgrid[:Z,:X]; Y=np.arange(H)[:,None,None]
# 1 선돌
for x,y0,y1,z in((1716,1,5,4444),(1716,0,4,4460),(1780,2,5,4454),(1764,2,4,4457),(1776,2,6,4434),(1728,1,7,4469),(1704,-1,4,4428)):
    s=np.s_[y0-Y0:y1+1-Y0,z-Z0,x-X0:x+2-X0]; a=np.isin(na[s],RK); print('선돌',(x,z),'처음 돌',int(a.sum()),'지금 같은 칸',int((a&(A[s]==V[s])).sum()),'밑 땅 처음/지금',[(int(gA_),int(gV_)) for gA_,gV_ in [(0,0)]] and [str(nv[y0-1-Y0,z-Z0,x+c-X0]) for c in(0,1)])
# 2 구멍
print('마당 구멍 자리',nv[3-Y0,4629-Z0,1858-X0])
# 3 나무: 모든 줄기 덩이의 면 닿음
lg=(np.char.endswith(na,'_log')|np.char.endswith(na,'_wood'))&T['tree'][A]; l,_=ND.label(lg,np.ones((3,3,3))); F6=ND.generate_binary_structure(3,1); so=lambda W:~(E_(W)|T['fluid'][W]|T['tree'][W]); sa,sv=so(A),so(V); r=[]
for j,s in enumerate(ND.find_objects(l),1):
    s2=tuple(slice(max(a.start-1,0),a.stop+1) for a in s); m=l[s2]==j
    if m.sum()<4: continue
    q=ND.binary_dilation(m,F6)&~m; dn=np.zeros_like(m); dn[:-1]=m[1:]; dn&=~m; a,b_,c,d=int((q&sa[s2]).sum()),int((q&sv[s2]).sum()),int((dn&sa[s2]).sum()),int((dn&sv[s2]).sum()); o=np.argwhere(m)[0]
    if (a,c)!=(b_,d): r.append(((int(o[2]+s2[2].start+X0),int(o[0]+s2[0].start+Y0),int(o[1]+s2[1].start+Z0)),int(m.sum()),'면',a,'→',b_,'밑',c,'→',d))
print('밑동 달라진 나무',r)
# 4·13 마당 되돌림
bx=(jj+X0>=1796)&(jj+X0<=1862)&(ii+Z0>=4552)&(ii+Z0<=4660); q=(A!=V)&bx[None]&(Y+Y0>=2)&(Y+Y0<=8); art=~(EA|T['tree'][A]|T['fluid'][A]|np.isin(na,NAT)); up=np.zeros_like(EA); up[:-1]=EA[1:]; q1=q&up&~EA; q0=(A!=M)&bx[None]&(Y+Y0>=2)&(Y+Y0<=8)&up&~EA
print('마당 상자 y2~8 처음과 다른 칸',int(q.sum()),'그중 윗면',int(q0.sum()),'→',int(q1.sum()),collections.Counter([f'{a}→{b_}' for a,b_ in zip(na[q],nv[q])]).most_common(8),P(np.argwhere(q)[:12]))
print('담 톱니·길 밑',[(p_,str(nv[p_[1]-Y0,p_[2]-Z0,p_[0]-X0])) for p_ in((1826,4,4574),(1796,1,4559),(1800,2,4553),(1804,-2,4557))])
# 건물·나무·물
ch=A!=V; print('건물 재료 바뀜',int((art&ch).sum()),'나무',int((T['tree'][A]&ch).sum()),'물',int((T['fluid'][A]!=T['fluid'][V]).sum()),'떨어질 것',int((ch&T['fall'][V]).sum()))
W_=T['fluid'][V]; nb=np.zeros_like(W_); nb[:-1]|=W_[1:]; nb[:,1:]|=W_[:,:-1]; nb[:,:-1]|=W_[:,1:]; nb[:,:,1:]|=W_[:,:,:-1]; nb[:,:,:-1]|=W_[:,:,1:]; q=EV&~EA&nb; print('물 옆 새 빈칸',int(q.sum()),P(np.argwhere(q)[:6]))
def fl(W):
    s=~(T['air']|T['plant']|T['fluid'])[W]; l,k=ND.label(s); e=np.unique(np.concatenate([l[0].ravel(),l[:,0].ravel(),l[:,-1].ravel(),l[:,:,0].ravel(),l[:,:,-1].ravel()])); return s&~np.isin(l,e)
f=fl(V)&~fl(A); l,k=ND.label(f); print('면 기준 새로 뜬 칸',int(f.sum()),[(int((l[s]==j).sum()),P([[a.start for a in s]])[0],str(nv[s][l[s]==j][0])) for j,s in enumerate(ND.find_objects(l),1)][:12])
# 10 구멍
FP=np.array([[0,1,0],[1,0,1],[0,1,0]],bool); gA,gM,gV=top(A),top(M),top(V); dp=lambda g:ND.minimum_filter(g,footprint=FP)-g
for t,g in(('고치기 전',gM),('지금',gV)): q=(dp(g)>=2)&(dp(gA)<2); print('1칸 구멍 깊이 2↑',t,int(q.sum()),[(int(x+X0),int(g[z,x]+Y0+1),int(z+Z0),int(dp(g)[z,x])) for z,x in np.argwhere(q)][:12])
def pits(g,W):
    wat=T['fluid'][W].any(0); wl=np.where(wat,H-1-T['fluid'][W][::-1].argmax(0),-1); h=np.where(wl>g,wl,g); ok=np.zeros((Z,X),bool); ok[[0,-1]]=True; ok[:,[0,-1]]=True
    while True:
        n=ok.copy()
        for ax,d in((0,1),(0,-1),(1,1),(1,-1)): n|=np.roll(ok,d,ax)&(np.roll(h,d,ax)-h<=1)
        if (n==ok).all(): return ~ok
        ok=n
q=pits(gV,V)&~pits(gA,A); l,k=ND.label(q); print('땅에서 못 나오는 새 열',int(q.sum()),[(int((l[s]==j).sum()),(s[1].start+X0,int(gV[s][l[s]==j].min()+Y0+1),s[0].start+Z0)) for j,s in enumerate(ND.find_objects(l),1)][:12])
np.savez_compressed('검토2/_다시높이.npz',gA=gA+Y0,gM=gM+Y0,gV=gV+Y0)
