"""33-0 화산 속 마을 조명 줄이기: 걷는 칸이 모두 밝기 1 이상으로 남는 가장 적은 등만 남기고 걷음. → 합_등줄이기.npz"""
from 도구 import *; t0=time.time(); b_=(796,1204,976,1296,6,134); A=rdw(*b_); O=(b_[0],b_[4],b_[2]); V=A.copy(); H,Z,X=V.shape; V0=A.copy(); V0[names(A)=='cave_air']=AIR
n=names(V); so=~TT['air'][V]; roof=np.cumsum(so[::-1],0)[::-1]-so; ins=roof>3
P0=(985,1106); k=[y for y in range(1,H-2) if V0[y,P0[1]-O[2],P0[0]-O[0]]==AIR and V0[y-1,P0[1]-O[2],P0[0]-O[0]]!=AIR][0]; D,st=walk(V0,(k,P0[1]-O[2],P0[0]-O[0])); W=(D>=0)&ins; print('걷는 칸(굴 속)',int(W.sum()),round(time.time()-t0))
LG={'lantern':(15,1.),'shroomlight':(15,.38),'campfire':(15,.9),'soul_lantern':(10,.6),'glowstone':(15,.4),'ochre_froglight':(15,.5)}
cand=[(y,z,x) for y,z,x in np.argwhere(np.isin(n,list(LG))&ins) if x+b_[0]>=905]; print('등 후보',len(cand),collections.Counter(n[tuple(np.array(cand).T)].tolist()))
E0=V.copy(); 
for y,z,x in cand: E0[y,z,x]=io.REG.get('stone') if n[y,z,x]=='shroomlight' else AIR
base=light(E0); L0=light(V); print('원래 밝기 평균',round(float(L0[W].mean()),2),'빛 0',int((L0[W]==0).sum()),'용암만',round(float(base[W].mean()),2),'0',int((base[W]==0).sum()),round(time.time()-t0))
op=~lut(full,E0); R=14; WI=np.full(V.shape,-1,np.int32); need=W&(base<1); q=np.argwhere(need); WI[tuple(q.T)]=np.arange(len(q)); cov=[]
def flood(p,lv,mn=1):
    y,z,x=p; r=lv-mn; s=[slice(max(0,c-r),min(m,c+r+1)) for c,m in zip(p,V.shape)]; o=op[tuple(s)]; L=np.zeros(o.shape,bool); c=tuple(a-b.start for a,b in zip(p,s)); L[c]=1; F=L.copy()
    for _ in range(r):
        G=np.zeros_like(F); G[1:]|=F[:-1]; G[:-1]|=F[1:]; G[:,1:]|=F[:,:-1]; G[:,:-1]|=F[:,1:]; G[:,:,1:]|=F[:,:,:-1]; G[:,:,:-1]|=F[:,:,1:]; F=G&o&~L; L|=F
        if not F.any(): break
    w=WI[tuple(s)][L]; return w[w>=0]
for p in cand: cov.append(flood(tuple(int(v) for v in p),LG[n[tuple(p)]][0]))
print('덮개 계산',round(time.time()-t0)); un=np.ones(len(q),bool); alive=np.array([len(c) for c in cov],float); wt=np.array([LG[n[tuple(p)]][1] for p in cand]); keep=[]
while True:
    i=int(np.argmax(alive*wt)); g=un[cov[i]].sum()
    if alive[i]<=0: break
    if g<alive[i]: alive[i]=g; continue      # 게으른 갱신
    if g<5: break
    keep.append(i); un[cov[i]]=0; alive[i]=0
print('남길 등',len(keep),'못 덮은 칸',int(un.sum()),collections.Counter(n[tuple(cand[i])] for i in keep))
# 큰 화덕·광장처럼 모이는 곳의 모닥불은 셋 중 하나 남김
ks=set(keep); fires=[i for i,p in enumerate(cand) if n[tuple(p)]=='campfire' and i not in ks]; ks|=set(fires[::4])
SOL=~(TT['air']|TT['plant']|TT['fluid'])[V]; LGn=list(LG)+['magma_block','lava']
def nb(y,z,x):
    c=collections.Counter()
    for r_ in(1,2):
        for v in V[max(0,y-r_):y+r_+1,max(0,z-r_):z+r_+1,max(0,x-r_):x+r_+1].ravel():
            if TT['air'][v] or TT['plant'][v] or TT['fluid'][v]: continue
            m=nx(v); 
            if m in LGn or not full(int(v)): continue
            c[int(v)]+=1
        if c: return c.most_common(1)[0][0]
    return io.REG.get('stone')
post=lambda v: nx(v).endswith(('_fence','_wall')) or nx(v) in('iron_chain','lightning_rod')
cnt=collections.Counter()
for i,p in enumerate(cand):
    if i in ks: continue
    y,z,x=(int(v) for v in p); m=n[y,z,x]; cnt[m]+=1
    if m in('shroomlight','glowstone','ochre_froglight'): V[y,z,x]=nb(y,z,x); continue
    V[y,z,x]=AIR
    for dy in(1,-1):
        yy=y+dy; g=0
        while 0<yy<H-1 and post(V[yy,z,x]) and g<7 and not any(post(V[yy,z+a,x+c]) for a,c in((1,0),(-1,0),(0,1),(0,-1)) if 0<=z+a<Z and 0<=x+c<X):
            V[yy,z,x]=AIR; yy+=dy; g+=1; cnt['기둥·사슬']+=1
print('걷은 것',dict(cnt))
# 마그마: 용암에서 4칸 넘게 떨어진 드러난 마그마를 둘레 돌로
lv=names(V)=='lava'; far=ND.distance_transform_cdt(~lv,'taxicab')>4; mg=(names(V)=='magma_block')&far&ins&(np.arange(b_[0],b_[1])[None,None]>=905); a=TT['air'][V]; ex=np.zeros_like(a)
for ax in range(3):
    for sg in(1,-1): ex|=np.roll(a,sg,ax)
rr=np.random.default_rng(5).random(V.shape); pick=mg&ex&(rr<.8); idx=np.argwhere(pick)
for y,z,x in idx: V[y,z,x]=nb(int(y),int(z),int(x))
print('마그마 드러남',int((mg&ex).sum()),'바꿈',len(idx))
# 남은 어둠 보충: 걷는 칸이 0이면 가장 가까운 걷은 등을 되살림
for it in range(6):
    V1=V.copy(); V1[names(V)=='cave_air']=AIR; L=light(V1); dk=np.argwhere(W&(L==0)&(L0>0)); 
    if not len(dk): break
    rem=[(i,p) for i,p in enumerate(cand) if i not in ks]; pts=np.array([p for _,p in rem]); done=[]; add=0
    for c in dk:
        if any(np.abs(c-e).sum()<16 for e in done): continue
        w=np.abs(pts-c).sum(1)+np.array([0 if n[tuple(p)]=='lantern' else 3 for p in pts]); j=int(np.argmin(w)); i,p=rem[j]; y,z,x=p; 
        for yy in range(max(0,y-7),min(H,y+8)): 
            if post(A[yy,z,x]) : V[yy,z,x]=A[yy,z,x]
        V[y,z,x]=A[y,z,x]; ks.add(i); done.append(c); add+=1
    print('되살림',it,'어두운 칸',len(dk),'더함',add)
V1=V.copy(); V1[names(V)=='cave_air']=AIR; L=light(V1); print('뒤 밝기 평균',round(float(L[W].mean()),2),'빛 0',int((L[W]==0).sum()),'(전부터 0)',int(((L0==0)&W).sum()),'밝기 12↑ 비율 전/후',round(float((L0[W]>=12).mean()),2),round(float((L[W]>=12).mean()),2)); nn=names(V); print('남은 등',{k:int(((nn==k)&ins).sum()) for k in LG})
print('이음',connect(V,V!=A)); print('받침',support(V,V!=A)); D2,_=walk(V1,(k,P0[1]-O[2],P0[0]-O[0])); print('걷기 전/후',int((D>=0).sum()),int((D2>=0).sum())); lst('합_등줄이기',A,V,O); np.save('_등_걷는칸.npy',np.argwhere(W)); print(round(time.time()-t0))
