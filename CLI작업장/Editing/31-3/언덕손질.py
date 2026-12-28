"""31-3 언덕 검토 지적 손질: 지금 정본(_언덕_후.npy)에서 건물 옆 흙턱을 되돌리고, 남은 턱은 비탈로, 나무 구멍·반만 메운 구덩이를 마저 메움 → _언덕_후2.npy, 합_언덕손질.npz (정본 안 씀)"""
import sys,json,time,collections; sys.path[:0]=['../28-0','../26-0']; from 짓기 import *; t0=time.time()
s=open('언덕고침.py',encoding='utf8').read(); a=s.index("# 손대지 않을 열"); exec(s[s.index("K=json.load"):a].replace("tick('읽음')","")); LOGC=np.array([n.endswith(('_log','_wood')) for n in nm]); logs=LOGC[V].any(0)
W=np.array(np.load('_언덕_후.npy',mmap_mode='r')[y0-YY:y1-YY]); d=np.load('_언덕고침_판.npz'); hW=d['h'].astype(np.int32)-y0; assert (d['g']-y0==g).all(); slit=d['slit'].copy(); P=d['P'].copy(); bl=np.load('_언덕고침_판2.npz')['bl']; dbl=ND.distance_transform_edt(~bl); rv=np.load('검토/되돌릴열_안.npz')['col']; h=hW.copy()
ring=np.zeros(g.shape,bool); ring[2895-Z0:2942-Z0,2945-X0:3000-X0]=1                     # 돌 고리
h[rv|ring]=g[rv|ring]; slit&=~(rv|ring); P|=ring; PT=P&ND.binary_dilation(logs); P0=P&~PT; print('되돌린 열',int((rv&(hW!=g)).sum()),'돌 고리',int((ring&(hW!=g)).sum()))
E=[((slice(1,None),slice(None)),(slice(None,-1),slice(None))),((slice(None),slice(1,None)),(slice(None),slice(None,-1)))]
def 턱(h): return [(u,v,(np.abs(g[u]-g[v])<=2)&(h[u]-h[v]>=3)&(h[u]>g[u])) for a,b in E for u,v in((a,b),(b,a))]
def 수(h):
    m=np.zeros(h.shape,bool)
    for u,v,c in 턱(h): w=m[u]; w|=c
    return m
fs=~(slit&(dbl>16)); low=np.zeros(h.shape,bool); print('턱: 정본',int((수(hW)&fs).sum()),'되돌린 뒤',int((수(h)&fs).sum()))
def 비탈(k):
    for _ in range(k):
        for _ in range(60):
            n0=0
            for u,v,c in 턱(h):
                c=c&fs[u]&(P0[v]|low[v]|(rv[v])); t=np.maximum(h[v]+1,g[u]); a=h[u]; w=c&(t<a); a[w]=t[w]; b=low[u]; b[w]=1; n0+=int(w.sum())
            if not n0: break
        for _ in range(60):
            n0=0
            for u,v,c in 턱(h):
                c=c&fs[u]&~P[v]&~low[v]&~rv[v]; t=h[u]-1; a=h[v]; w=c&(t>a); a[w]=t[w]; n0+=int(w.sum())
            if not n0: break
비탈(3); l,n=ND.label(PT,np.ones((3,3))); nt=[]
for i,sl in enumerate(ND.find_objects(l),1):
    sl=tuple(slice(max(q.start-1,0),q.stop+1) for q in sl); m=l[sl]==i; rg=ND.binary_dilation(m,np.ones((3,3)))&~m&~P0[sl]
    if not rg.any(): continue
    t=int(np.median(h[sl][rg])); up=(h[sl][rg]>g[sl][rg]).mean()
    if up>.35 and t-int(np.median(h[sl][m]))>=2: a=h[sl]; q=m&(a<t); a[q]=t; b,c=np.argwhere(m)[0]; nt.append((int(c+sl[1].start+X0),t+y0,int(b+sl[0].start+Z0)))
비탈(2); P0=P0|PT; 비탈(1)
import heapq
def 넘침(w):                                                              # 작은 창 안 물채움: 구덩이가 넘치는 높이
    n,m=w.shape; f=np.full(w.shape,10**6); q=[(int(w[i,j]),i,j) for i in range(n) for j in range(m) if i in(0,n-1) or j in(0,m-1)]; [f.__setitem__((i,j),v) for v,i,j in q]; heapq.heapify(q)
    while q:
        v,i,j=heapq.heappop(q)
        for a,b in((i+1,j),(i-1,j),(i,j+1),(i,j-1)):
            if 0<=a<n and 0<=b<m and f[a,b]==10**6: f[a,b]=max(int(w[a,b]),v); heapq.heappush(q,(int(f[a,b]),a,b))
    return f
for x0,x1,z0,z1 in((3216,3225,3673,3677),(2569,2571,3037,3044),(2603,2609,2862,2868),(2575,2577,3056,3063),(3789,3794,3378,3383),(3740,3745,3422,3425),(2775,2780,2691,2694),(3006,3010,3711,3713),(2622,2626,2847,2850),(2992,2995,3705,3707),(2914,2917,3644,3647)):      # 반만 메운 구덩이는 끝까지
    w=(slice(max(z0-Z0-18,0),z1-Z0+19),slice(max(x0-X0-18,0),x1-X0+19)); f=넘침(h[w]); dp=f-h[w]; l,n=ND.label(dp>=1); c=np.unique(l[max(z0-Z0,18)-Z0*0-(w[0].start)-4 if 0 else max(z0-Z0-w[0].start-3,0):z1-Z0-w[0].start+4,max(x0-X0-w[1].start-3,0):x1-X0-w[1].start+4]); m=np.isin(l,c[c>0])&~P[w]; hh=h[w]; hh[m]=f[m]; print('구덩이',(x0,z0),'채운 열',int(m.sum()),'깊이',int(dp[m].max()) if m.any() else 0)
비탈(1)
for x,z in((3032,3699),(2841,3568)): i,j=z-Z0,x-X0; h[i,j]=int(np.median(np.delete(h[i-1:i+2,j-1:j+2].ravel(),4)))
m=수(h)&fs; print('줄기 둘레 채운 나무',len(nt),nt[:14]); print('턱: 손질 뒤',int(m.sum()),[(int(j+X0),int(g[i,j]+y0),int(h[i,j]+y0),int(i+Z0)) for i,j in np.argwhere(m)[:16]])
C_=(h!=hW)|(ring&(V!=W).any(0)); print('높이 바뀐 열(정본에서)',int(C_.sum()),'올림',int((h>hW).sum()),'내림',int((h<hW).sum()))
# 쓰기: 바뀐 열은 원래(V)로 되돌린 뒤 새 높이로. 땅속 메운 칸은 그대로
YS=np.arange(H)[:,None,None]; Rr=W.copy(); q=np.broadcast_to(C_[None],V.shape)&((YS>=g[None])|~OPEN[V]); Rr[q]=V[q]; R=Rr
src=ND.distance_transform_edt((h!=g)|P|MADE[top]|~NAT[top],return_distances=False,return_indices=True); soft=ND.maximum_filter(h,3)-ND.minimum_filter(h,3)<=3
for i,j in np.argwhere(C_&(h>g)):
    a,c=int(g[i,j]),int(h[i,j]); si,sj=src[0][i,j],src[1][i,j]; ga=int(g[si,sj]); col=V[:,si,sj]
    for y in range(a,c+1):
        if LOGC[V[y,i,j]] or MADE[V[y,i,j]]: continue
        b=int(col[y]) if y<=ga else STONE; b=b if NAT[b] and nm[b] not in('grass_block','podzol','sand','gravel') else (DIRT if c-y<4 and soft[i,j] else STONE)
        R[y,i,j]=GRASS if y==c and soft[i,j] else (int(col[ga]) if y==c and nm[col[ga]] not in('grass_block',) else DIRT if soft[i,j] and c-y<=3 else b)
    if logs[i,j]: continue
    for y in range(c+1,max(g[i,j]+4,c+3)):
        if y<=g[i,j]+3 or not TREE[V[y,i,j]]:
            if not TREE[R[y,i,j]] or y<=c+1: R[y,i,j]=AIRi if not MADE[R[y,i,j]] else R[y,i,j]
    p=int(V[ga+1,si,sj]); 
    if soft[i,j] and nm[p] in('short_grass','fern','dandelion','oxeye_daisy','azure_bluet','cornflower','poppy') and R[c+1,i,j]==AIRi: R[c+1,i,j]=p
for i,j in np.argwhere(C_&(h<g)):
    c=int(h[i,j]); z=V[c+1:,i,j]; R[c+1:,i,j]=np.where(TREE[z],z,AIRi); R[c,i,j]=GRASS if soft[i,j] or nm[V[g[i,j],i,j]]=='grass_block' else V[g[i,j],i,j]; R[max(c-2,0):c,i,j]=np.where(~OPEN[V[max(c-2,0):c,i,j]],V[max(c-2,0):c,i,j],DIRT)
seepq=(FL[V])&~FL[W]&np.broadcast_to(C_[None],V.shape); print('막았던 물이 되살아나는 칸',int(seepq.sum())); R[seepq&FL[R]]=STONE
op=OPEN[W]; g3=np.where(~op.any(0),0,0); lb,n=ND.label(OPEN[R]&(YS<h[None])); q_=int(lb[73-y0,3569-Z0,2842-X0]); print('자갈돌 지붕 밑 빈 곳',int((lb==q_).sum()) if q_ else 0)
if q_ and (lb==q_).sum()<200: R[(lb==q_)&~LOGC[R]]=STONE
gb=(R!=W); gb|=ND.binary_dilation(gb); bur=np.zeros(V.shape,bool); bur[:-1]=~OPEN[R[1:]]; q=(R==GRASS)&bur&gb; R[q]=DIRT
dd=R!=W; print([(int(c+X0),int(a+y0),int(b+Z0),str(nm[W[a,b,c]]),str(nm[V[a,b,c]]),str(nm[R[a,b,c]])) for a,b,c in np.argwhere(dd&(MADE[W]|LOGC[W]))]); print('바뀐 칸',int(dd.sum()),'만든 블록',collections.Counter(nm[W[dd&MADE[W]]].tolist()),'줄기',int((dd&LOGC[W]).sum()),'물',int((dd&FL[W]).sum()),'우물 동굴',int(dd[83-y0-2:83-y0+3,3170-Z0-2:3170-Z0+3,3375-X0-2:3375-X0+3].sum()))
F2=np.load('_언덕_후.npy',mmap_mode='r'); full=np.lib.format.open_memmap('_언덕_후2.npy','w+',np.uint16,F2.shape); full[:]=F2; full[y0-YY:y1-YY]=R; full.flush(); y,z,x=np.nonzero(dd); np.savez_compressed('합_언덕손질.npz',c=np.c_[x+X0,y+y0,z+Z0].astype(np.int32),b=W[dd].astype(np.int32),a=R[dd].astype(np.int32),keys=np.array(K)); np.savez_compressed('_언덕손질_판.npz',h=(h+y0).astype(np.int16),slit=slit,bl=bl); print(round(time.time()-t0),'초')
