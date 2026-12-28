"""산들바람 언덕: 벽의 좁은 틈·꺼진 구덩이·우물 동굴이 아닌 굴을 메움. 입력 _언덕.npy(정본 사본) → _언덕_후.npy + 합_언덕.npz. 정본은 안 씀"""
import sys,json,time,collections; sys.path[:0]=['../28-0','../26-0']; from 짓기 import *; import scipy.sparse as sp; from scipy.sparse.linalg import spsolve; from collections import deque; t0=time.time(); tick=lambda s:print(f'[{time.time()-t0:.0f}초] {s}',flush=True)
K=json.load(open('_언덕_이름.json')); T_=ids(K); nm=NM[T_]; back={int(T_[i]):i for i in range(len(T_))}; X0,Z0,YY=2560,2540,-64; y0,y1=-34,140; F_=np.load('_언덕.npy',mmap_mode='r'); V=np.array(F_[y0-YY:y1-YY]); H,Z,X=V.shape; TT=C.tables(); r=np.random.default_rng(31)
def bid(n,**p): return next(i for i in range(len(K)) if K[i].split(':')[1].split('[')[0]==n and all(f'{a}={b}' in K[i] for a,b in p.items()))
AIRi,STONE,DIRT,GRASS=bid('air'),bid('stone'),bid('dirt'),bid('grass_block',snowy='false')
NATN=('grass_block','dirt','coarse_dirt','podzol','rooted_dirt','moss_block','stone','andesite','diorite','granite','tuff','deepslate','gravel','sand','sandstone','clay','calcite','mud','packed_mud','dripstone_block','snow_block','bedrock','cobbled_deepslate','mycelium'); NAT=np.array([n in NATN or n.endswith('_ore') or n.endswith('terracotta') and 'glazed' not in n for n in nm])
OPEN=TT['air'][T_]|TT['plant'][T_]|TT['fluid'][T_]|TT['tree'][T_]; FL=TT['fluid'][T_]; TREE=TT['tree'][T_]; MADE=~OPEN&~NAT
so=~OPEN[V]; g=np.where(so.any(0),H-1-np.argmax(so[::-1],0),0).astype(np.int32); fl=FL[V]; wt=np.where(fl.any(0),H-1-np.argmax(fl[::-1],0),-99); top=V[g,np.arange(Z)[:,None],np.arange(X)[None]]; tick('읽음')
# 손대지 않을 열: 건물·물·길·밭·나무 줄기
COB=np.array([n in('cobblestone','mossy_cobblestone') for n in nm]); M2=MADE&~COB
bl=ND.binary_dilation(ND.binary_closing(np.pad(M2[V].sum(0)>=2,8),np.ones((7,7)))[8:-8,8:-8],iterations=2); l,n=ND.label(bl); z=np.bincount(l.ravel()); z[0]=0; bl&=~(z>9000)[l]; print('건물로 보지 않은 큰 덩이(꽃 언덕 등)',[(int(z[k]),*[int((q.start+q.stop)//2+o) for q,o in zip(ND.find_objects(l)[k-1],(Z0,X0))]) for k in np.flatnonzero(z>9000)]); ix=ND.distance_transform_edt(bl,return_distances=False,return_indices=True); gn=g[ix[0],ix[1]]      # 건물을 뺀 땅 높이로 절벽을 찾음(건물 둘레가 절벽으로 잡히던 것 고침)
go=ND.grey_opening(gn,(9,9)); mx=ND.maximum_filter(go,13); mn=ND.minimum_filter(go,13); cl0=ND.binary_dilation((mx-mn>=14),iterations=3); dbl=ND.distance_transform_edt(~bl); print('건물 열',int(bl.sum()))
made=np.where(cl0,M2[V[60:]].any(0)|M2[top]|(M2[V].sum(0)>=3),MADE[V[60:]].any(0)|MADE[top]|(MADE[V].sum(0)>=3)); near_b=ND.binary_dilation(ND.binary_opening(M2[V[60:]].any(0),np.ones((3,3))),iterations=6); made|=near_b&MADE[top]
wat=wt>=g-1; l,n=ND.label(wat,np.ones((3,3))); sm=np.bincount(l.ravel(),minlength=n+1)<=4; sm[0]=0; seep=sm[l]&cl0; wat&=~seep; print('벽에 새는 물 열',int(seep.sum()),[(int(j+X0),int(g[i,j]+y0),int(i+Z0)) for i,j in np.argwhere(seep)])
path=np.isin(nm[top],['dirt_path','farmland','cobblestone','mossy_cobblestone','stone_bricks','mossy_stone_bricks']); path&=~(cl0&COB[top]&~near_b); logs=np.array([n.endswith(('_log','_wood')) for n in nm])[V].any(0)
P0=ND.binary_dilation(made,iterations=2)|ND.binary_dilation(wat,iterations=2)|ND.binary_dilation(path,iterations=1); thin=(g-ND.grey_opening(g,(9,9))>=4)&~cl0&~np.isin(nm[top],['grass_block','dirt','podzol','coarse_dirt','rooted_dirt','moss_block'])&(ND.gaussian_filter(g.astype(float),5)>60-y0); thin=ND.binary_dilation(thin,iterations=2); P0|=thin; print('선돌·바위로 보고 지킨 열',int(thin.sum())); P=P0|ND.binary_dilation(logs); PT=P&~P0
hs=ND.gaussian_filter(g.astype(float),5); lab,_=ND.label(hs>45-y0); hill=lab==lab[3200-Z0,3100-X0]; HZ=ND.distance_transform_edt(~hill)<=45; tick(f'언덕 {int(hill.sum())} 손댈 수 있는 띠 {int((HZ&~P).sum())}')
def flood(h):
    """우선순위 물채움: 구덩이가 넘치는 높이. 손댈 띠 밖은 벽으로 보지 않고 그대로 둠"""
    import heapq; hl=h.tolist(); f=[[10**6]*X for _ in range(Z)]; q=[]
    for i in range(Z):
        for j in((0,X-1) if 0<i<Z-1 else range(X)): f[i][j]=hl[i][j]; q.append((hl[i][j],i,j))
    heapq.heapify(q); pop,push=heapq.heappop,heapq.heappush
    while q:
        v,i,j=pop(q)
        for a,b in((i+1,j),(i-1,j),(i,j+1),(i,j-1)):
            if 0<=a<Z and 0<=b<X and f[a][b]==10**6: w=hl[a][b]; w=w if w>v else v; f[a][b]=w; push(q,(w,a,b))
    return np.array(f,np.int32)
base=np.where(wat,np.maximum(g,wt),g)
# ① 벽의 좁은 틈: 폭 8칸까지 닫기
yy,xx=np.mgrid[-4:5,-4:5]; disk=yy*yy+xx*xx<=18; cl=cl0&HZ
c1=ND.grey_closing(base,footprint=disk); up=c1-base; m=(up>=1)&cl&~P; l,n=ND.label(m,np.ones((3,3))); pk=ND.maximum(up,l,np.arange(n+1)); keep=pk>=4; keep[0]=0; m=keep[l]; h=np.where(m,c1,base).astype(np.int32); slit=m.copy(); tick(f'틈 덩이 {int(keep.sum())} 열 {int(m.sum())} 최대 {int(up[m].max())}')
# ② 구덩이: 깊이 3칸↑이고 1500열 이하 → 둘레와 함께 매끈한 비탈로
f=flood(h); dep=f-h; l,n=ND.label((dep>=1)&HZ); ar=np.bincount(l.ravel(),minlength=n+1); md=ND.maximum(dep,l,np.arange(n+1)); pr=ND.mean(P,l,np.arange(n+1)); big=(md>=3)&(ar<=1500)&(pr<.4); big[0]=0; pit=big[l]; tick(f'깊이 3칸↑ 구덩이 {int(big.sum())} 열 {int(pit.sum())}')
steep=(ND.maximum_filter(h,3)-ND.minimum_filter(h,3))>=6; zn=ND.binary_closing(ND.binary_dilation(pit,iterations=6),iterations=4)&HZ&~P&(~steep|pit); zn[:2]=zn[-2:]=0; zn[:,:2]=zn[:,-2:]=0
idx=-np.ones(h.shape,np.int64); q=np.argwhere(zn); idx[zn]=np.arange(len(q)); A_=[]; b=np.zeros(len(q)); rr,cc,dd=[],[],[]
for a,c in((0,1),(0,-1),(1,0),(-1,0)):
    nb=idx[q[:,0]+a,q[:,1]+c]; ins=nb>=0; rr.append(np.flatnonzero(ins)); cc.append(nb[ins]); dd.append(-np.ones(ins.sum())); b+=np.where(ins,0,h[q[:,0]+a,q[:,1]+c])
M=sp.csr_matrix((np.concatenate(dd),(np.concatenate(rr),np.concatenate(cc))),(len(q),len(q)))+sp.identity(len(q))*4; s=spsolve(M.tocsc(),b); no=ND.gaussian_filter(r.standard_normal(h.shape),3); no/=no.std(); e=np.minimum(ND.distance_transform_edt(zn)/4,1); h2=h.copy(); h2[zn]=np.round(s+(no*e*.55)[zn]).astype(int); h=h2; tick(f'비탈로 고른 열 {len(q)}')
# ③ 남은 작은 구덩이(깊이 2칸↑, 200열 이하)는 넘치는 높이까지 채움
for _ in range(2):
    f=flood(h); dep=f-h; l,n=ND.label((dep>=1)&HZ); ar=np.bincount(l.ravel(),minlength=n+1); md=ND.maximum(dep,l,np.arange(n+1)); k=(md>=2)&(ar<=200); k[0]=0; m=k[l]&~P; h[m]=f[m]; print('  작은 구덩이',int(k.sum()),'열',int(m.sum()))
h=np.where(P|~HZ,g,h); h=np.where((h!=g)&(wat),g,h)
def 턱(h,only=None):
    o=[]
    for a,b in(((slice(1,None),slice(None)),(slice(None,-1),slice(None))),((slice(None),slice(1,None)),(slice(None),slice(None,-1)))):
        for u,v in((a,b),(b,a)): o.append((u,v,(np.abs(g[u]-g[v])<=2)&(h[u]-h[v]>=3)&(h[u]>g[u])))
    return o
def 턱수(h): m=np.zeros(h.shape,bool); [m.__setitem__(u,m[u]|c) for u,v,c in 턱(h)]; return m
free_s=~(slit&(dbl>16)); print('새 턱(고치기 전)',int((턱수(h)&free_s).sum()),'건물 16칸 안',int((턱수(h)&(dbl<=16)).sum()))
low=np.zeros(h.shape,bool)                                     # ⓐ 못 건드리는 칸 옆은 올린 땅을 낮춰 비탈로
for 판 in range(3):
    for _ in range(60):
        n0=0
        for u,v,c in 턱(h):
            c=c&free_s[u]&(P0[v]|low[v]); t=np.maximum(h[v]+1,g[u]); w=c&(t<h[u]); a=h[u]; a[w]=t[w]; b_=low[u]; b_[w]=1; n0+=int(w.sum())
        if not n0: break
    for _ in range(60):                                            # ⓑ 남은 턱은 낮은 쪽을 올려 비탈로(반만 메운 구덩이)
        n0=0
        for u,v,c in 턱(h):
            c=c&free_s[u]&~P[v]&~low[v]; t=h[u]-1; w=c&(t>h[v]); a=h[v]; a[w]=t[w]; n0+=int(w.sum())
        if not n0: break
# ⓒ 구멍 속에 남은 나무: 둘레 여덟 칸 가운데 땅이 오른 높이까지 줄기 둘레를 채움(줄기는 그대로)
l,n=ND.label(PT,np.ones((3,3))); nt=0
for i,sl in enumerate(ND.find_objects(l),1):
    sl=tuple(slice(max(q.start-1,0),q.stop+1) for q in sl); m=l[sl]==i; rg=ND.binary_dilation(m,np.ones((3,3)))&~m&~P0[sl]
    if not rg.any(): continue
    t=int(np.median(h[sl][rg])); up_=(h[sl][rg]>g[sl][rg]).mean()
    if up_>.35 and t-int(np.median(g[sl][m]))>=2: a=h[sl]; q=m&(a<t); a[q]=t; nt+=1
for 판 in range(2):
    for _ in range(60):
        n0=0
        for u,v,c in 턱(h):
            c=c&free_s[u]&(P0[v]|low[v]); t=np.maximum(h[v]+1,g[u]); w=c&(t<h[u]); a=h[u]; a[w]=t[w]; b_=low[u]; b_[w]=1; n0+=int(w.sum())
        if not n0: break
    for _ in range(60):                                            # ⓑ 남은 턱은 낮은 쪽을 올려 비탈로(반만 메운 구덩이)
        n0=0
        for u,v,c in 턱(h):
            c=c&free_s[u]&~P[v]&~low[v]; t=h[u]-1; w=c&(t>h[v]); a=h[v]; a[w]=t[w]; n0+=int(w.sum())
        if not n0: break
for x,z in((3032,3699),(2841,3568)):          # 외톨이 통나무가 박힌 깊은 한 칸 구멍
    i,j=z-Z0,x-X0; h[i,j]=int(np.median(np.delete(h[i-1:i+2,j-1:j+2].ravel(),4))); print('외톨이 구멍',(x,z),int(g[i,j]+y0),'→',int(h[i,j]+y0))
print('줄기 둘레 채운 나무',nt); print('새 턱(고친 뒤)',int((턱수(h)&free_s).sum()),'건물 16칸 안',int((턱수(h)&(dbl<=16)).sum()),[(int(j+X0),int(g[i,j]+y0),int(h[i,j]+y0),int(i+Z0)) for i,j in np.argwhere(턱수(h)&free_s)[:12]])
ch=h!=g; tick(f'높이 바뀐 열 {int(ch.sum())} 올림 {int((h-g)[h>g].sum())} 내림 {int((g-h)[h<g].sum())}')
# ④ 굴: 우물 동굴 빼고, 둘레가 모두 자연 땅인 땅속 빈 곳
YS=np.arange(H)[:,None,None]; op=OPEN[V]; und=op&(YS<g[None]); lb,n=ND.label(und); well=lb[83-y0,3170-Z0,3375-X0]; sz=np.bincount(lb.ravel(),minlength=n+1); mk=MADE[V]; tm=np.zeros(n+1,int)
for ax in range(3):
    a=[slice(None)]*3; c=[slice(None)]*3; a[ax]=slice(1,None); c[ax]=slice(None,-1); a,c=tuple(a),tuple(c); tm+=np.bincount(lb[a][mk[c]],minlength=n+1)+np.bincount(lb[c][mk[a]],minlength=n+1)
south=lb[94-y0,3283-Z0,3233-X0]; print('  남쪽 굴',int(sz[south]),'그 안팎 만든 블록 면',int(tm[south])); cb=np.bincount(lb[:,cl],minlength=n+1) if 0 else np.bincount(np.where(cl[None],lb,0).ravel(),minlength=n+1); hz=np.bincount(np.where(HZ[None],lb,0).ravel(),minlength=n+1)
fill=(tm==0)&(hz>0)&(sz>=np.where(cb*2>sz,12,3)); fill[[0,well]]=0; fill[south]=1; q_=int(lb[73-y0,3569-Z0,2842-X0]); print('  자갈돌 지붕 밑 빈 곳',q_,int(sz[q_])); fill[q_]=q_>0 and sz[q_]<200; vm=fill[lb]; tick(f'메울 빈 곳 {int(fill.sum())} 덩이 {int(vm.sum())} 칸 (우물 동굴 {int(sz[well])}칸은 그대로)')
wn=ND.binary_dilation(lb==well,iterations=2); print('  우물 동굴 둘레 2칸과 겹침',int((vm&wn).sum()))
objs=mk&ND.binary_dilation(lb==south,np.ones((3,3,3)),iterations=1); print('  남쪽 굴 속 물건',collections.Counter(nm[V[objs]].tolist()).most_common(12)); 
# 쓰기
LOGC=np.array([n.endswith(('_log','_wood')) for n in nm])
src=ND.distance_transform_edt(ch|P|MADE[top]&~COB[top]|~(NAT|COB)[top],return_distances=False,return_indices=True); R=V.copy(); gs=g[src[0],src[1]]; tops=V[gs,src[0],src[1]]; soft=ND.maximum_filter(h,3)-ND.minimum_filter(h,3)<=3
for i,j in np.argwhere(h>g):
    a,c=int(g[i,j]),int(h[i,j]); si,sj=src[0][i,j],src[1][i,j]; ga=int(g[si,sj]); col=V[:,si,sj]
    for y in range(a,c+1):
        b=int(col[y]) if y<=ga else STONE; b=b if (NAT[b] or COB[b]) and nm[b] not in('grass_block','podzol','sand','gravel') else (DIRT if c-y<4 and soft[i,j] else STONE)
        R[y,i,j]=b if not LOGC[V[y,i,j]] else V[y,i,j]
    tb=int(tops[i,j]); R[c,i,j]=GRASS if soft[i,j] else (tb if NAT[tb] or COB[tb] else STONE)
    if soft[i,j]: q=V[max(c-3,a):c,i,j]; R[max(c-3,a):c,i,j]=np.where(LOGC[q],q,DIRT)
    if logs[i,j]:
        if LOGC[V[c,i,j]]: R[c,i,j]=V[c,i,j]
        if TREE[V[c+1,i,j]]: continue
    R[c+1:g[i,j]+4 if g[i,j]+4>c+1 else c+1,i,j]=AIRi
    if OPEN[R[c+1,i,j]] and not TREE[R[c+1,i,j]]: p=int(V[ga+1,si,sj]); R[c+1,i,j]=p if soft[i,j] and nm[p] in('short_grass','fern','dandelion','oxeye_daisy','azure_bluet','cornflower','poppy') else AIRi
for i,j in np.argwhere(h<g):
    c=int(h[i,j]); z=V[c+1:,i,j]; R[c+1:,i,j]=np.where(TREE[z],z,AIRi); R[c,i,j]=GRASS if soft[i,j] or nm[V[g[i,j],i,j]]=='grass_block' else V[g[i,j],i,j]; R[max(c-2,0):c,i,j]=np.where(~OPEN[V[max(c-2,0):c,i,j]],V[max(c-2,0):c,i,j],DIRT)
sw=np.broadcast_to(seep[None],V.shape)&fl&(YS>=g[None]-2); R[sw]=STONE; print('막은 새는 물',int(sw.sum())); dph=h[None]-YS; R[vm]=np.where(np.broadcast_to(dph,V.shape)[vm]<4,DIRT,STONE).astype(np.uint16); s1=vm&(YS==h[None]); R[s1]=GRASS
gb=(R!=V)|ND.binary_dilation(R!=V); bur=np.zeros(V.shape,bool); bur[:-1]=~OPEN[R[1:]]; q=R==GRASS; q&=bur&gb; R[q]=DIRT; tick('놓음')
d=R!=V; print('바뀐 칸',int(d.sum()),'열',int(d.any(0).sum()),'만든 블록 바뀜',int((d&mk).sum()),collections.Counter(nm[V[d&mk]].tolist()).most_common(6)); print('나무 칸 바뀜',int((d&TREE[V]).sum()),'물 칸 바뀜',int((d&fl).sum()),collections.Counter(nm[V[d&fl]].tolist()))
full=np.lib.format.open_memmap('_언덕_후2.npy','w+',np.uint16,F_.shape); full[:]=F_; full[y0-YY:y1-YY]=R; full.flush(); y,z,x=np.nonzero(d); np.savez_compressed('합_언덕_새.npz',c=np.c_[x+X0,y+y0,z+Z0].astype(np.int32),b=V[d].astype(np.int32),a=R[d].astype(np.int32),keys=np.array(K)); np.savez_compressed('_언덕고침_판2.npz',h=(h+y0).astype(np.int16),g=(g+y0).astype(np.int16),slit=slit,pit=pit,P=P,HZ=HZ,bl=bl,cl0=cl0); tick('저장')
