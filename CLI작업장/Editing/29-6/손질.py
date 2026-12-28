"""손질.py <목록> <상자…> : 뜬 것·받침·선인장·이음·갇힘·막힌 빈칸·물길 계단·골목 빛을 고쳐 목록에 되넣음(바뀐 자리만)"""
from 공용 import *; from scipy.sparse.csgraph import connected_components as CC
lst=sys.argv[1]; N0=lambda:np.array(io.REG.names).astype(str); S26=np.ones((3,3,3)); t0=time.time()
def home(U):
    G,idx,st,h=K.graph(U); k,l=CC(G,directed=True,connection='strong'); s=int(np.bincount(l).argmax()); F,B=K.reach(G,idx,int(np.nonzero(l==s)[0][0])); return F,B,st
def floating(U): s=~K.tabs()['air'][U]&~K.tabs()['fl'][U]; l,n=ND.label(s,S26); e=np.zeros(n+1,bool); [e.__setitem__(np.unique(q),True) for q in(l[0],l[:,0],l[:,-1],l[:,:,0],l[:,:,-1])]; e[0]=1; return l,n,e
for n in sys.argv[2:]:
    b=BX[n]; A,V,O=view(b,lst); B=Bd(V[:1,:1,:1],O); B.V=V; I=B.id; H,Z,X=V.shape; at=lambda p:(int(p[2])+O[0],int(p[0])+O[1],int(p[1])+O[2]); R=[n]; ch=V!=A; tab=K.tab; R0=lambda *a:R.append(a)
    # 선인장: 옆이 막혔거나 밑이 모래·선인장이 아니면 그 기둥을 걷음(이번에 바뀐 둘레만)
    cac=tab(lambda n,p:n=='cactus'); c0=cac[V]; k=0
    for _ in range(30):
        c=cac[V]; so=~K.tabs()['pas'][V]&~c; sd=np.zeros_like(c); sd[:,1:]|=so[:,:-1]; sd[:,:-1]|=so[:,1:]; sd[:,:,1:]|=so[:,:,:-1]; sd[:,:,:-1]|=so[:,:,1:]; bl=np.zeros_like(c); bl[1:]=tab(lambda n,p:n in('sand','red_sand','cactus'))[V[:-1]]; q=c&(sd|~bl)&ND.binary_dilation(V!=A,iterations=2)
        if not q.any(): break
        k+=int(q.sum()); V[q]=AIR
    R0('선인장 걷음',k,'/',int(c0.sum()))
    # 받침
    PL_=tab(lambda n,p:n in('short_dry_grass','tall_dry_grass','dead_bush','short_grass','tall_grass','fern','large_fern','bush','azure_bluet','oxeye_daisy','cornflower','dandelion','allium','poppy','leaf_litter','lily_of_the_valley','firefly_bush')); SO_=tab(lambda n,p:n in('sand','red_sand','grass_block','dirt','coarse_dirt','podzol','moss_block','rooted_dirt','mud','farmland','clay') or n.endswith('terracotta')); tw=tab(lambda n,p:n in('tall_grass','large_fern','tall_dry_grass') and p.get('half')=='upper'); lo2=tab(lambda n,p:n in('tall_grass','large_fern') and p.get('half')=='lower'); k=0
    for _ in range(4):
        q=PL_[V]&~tw[V]; q[1:]&=~SO_[V[:-1]]; q[1:]&=~(tab(lambda n,p:n=='leaf_litter')[V[1:]]&K.tabs()['full'][V[:-1]]); u=tw[V]; u[1:]&=~lo2[V[:-1]]; w=lo2[V]; w[:-1]&=~tw[V[1:]]; m=(q|u|w)&ND.binary_dilation(V!=A); 
        if not m.any(): break
        k+=int(m.sum()); V[m]=AIR
    R0('받침 없는 풀',k)
    # 막힌 새 빈칸(바깥과 안 이어진 것) 메움
    a=K.tabs()['pas'][V]; l,m=ND.label(a); z=np.bincount(l.ravel()); e=np.zeros(m+1,bool); [e.__setitem__(np.unique(q),True) for q in(l[-1],l[:,0],l[:,-1],l[:,:,0],l[:,:,-1])]; ho=a&~e[l]&(V!=A)&K.tabs()['air'][V]; ho&=(z[l]<60); 
    if ho.any(): sol=~a&K.tabs()['full'][V]; _,ix=ND.distance_transform_edt(~sol,return_indices=True); V[ho]=V[ix[0][ho],ix[1][ho],ix[2][ho]]
    R0('막힌 빈칸 메움',int(ho.sum()))
    # 새로 뜬 덩이(26방)
    lA,_,eA=floating(A); fA=(~eA[lA])&(A==V); del lA; l,m,e=floating(V); z=np.bincount(l.ravel(),minlength=m+1); o=np.bincount(l[fA],minlength=m+1); q=(~e&(o<.5*z)&(z<400))[l]; R0('새로 뜬 것',int(q.sum()),collections.Counter(N0()[V[q]].tolist()).most_common(4)); V[q]=AIR
    # 물길 계단(매마린)
    if n=='마을':
        wt=tab(lambda n,p:n=='water'); L_=-11-O[1]; w=wt[V[L_]]&~wt[A[L_]]; ii=np.argwhere(w); done=[]; pas=K.tabs()['pas']; M=np.load('../29-0/지도_사막.npz'); mo=M['o']; art=M['art'][O[2]-mo[1]:O[2]-mo[1]+Z,O[0]-mo[0]:O[0]-mo[0]+X]>0
        for i,j in ii:
            if any(np.hypot(i-c,j-d)<11 for c,d in done): continue
            for di,dj in((0,1),(0,-1),(1,0),(-1,0)):
                p1,p2,p3=[(i+di*t,j+dj*t) for t in(1,2,3)]
                if w[p1] or w[p2] or any(art[p] or wt[V[L_-1:L_+3,p[0],p[1]]].any() for p in(p1,p2,p3)): continue
                tp=lambda p:int(np.nonzero(~pas[V[:L_+12,p[0],p[1]]])[0].max()); 
                if tp(p2)>L_+2 or tp(p3)>L_+3 or tp(p1)>L_+2: continue
                V[L_+1:L_+4,p1[0],p1[1]]=AIR; V[L_,p1[0],p1[1]]=I('smooth_sandstone'); V[L_+2:L_+5,p2[0],p2[1]]=AIR; V[L_+1,p2[0],p2[1]]=I('cut_sandstone'); 
                if tp(p3)>L_+2: V[L_+3:L_+5,p3[0],p3[1]]=AIR; V[L_+2,p3[0],p3[1]]=I('smooth_sandstone')
                done.append((i,j)); break
        R0('물길 계단',len(done))
    # 갇힘: 바닥을 한 칸씩 돋움
    if not n.startswith('사막'): F0,B0,_=home(A); old=F0&~B0
    for r in range(9 if not n.startswith('사막') else 0):
        F,Bk,st=home(V); w=ND.binary_dilation((V!=A).any(0),iterations=2); q=F&~Bk&~old&w[None]; 
        if not q.any() or r==8: R0('남은 갇힘',int(q.sum()),[at(p) for p in np.argwhere(q)[::max(1,int(q.sum())//5)]][:6]); break
        if r==0: R0('갇힘 처음',int(q.sum()))
        full_=K.tabs()['full']; pas=K.tabs()['pas']; wt=tab(lambda n,p:n=='water'); nn=0
        lv=tab(lambda n,p:n.endswith('_leaves')); NATU=tab(lambda n,p:n.endswith('terracotta') or n in('sand','red_sand','sandstone','smooth_sandstone','cut_sandstone','grass_block','dirt','coarse_dirt','podzol','stone','andesite','tuff','gravel','cobblestone','mossy_cobblestone','blackstone','packed_mud','smooth_basalt','deepslate','mud_bricks'))
        for y,z,x in np.argwhere(q):
            if wt[V[y,z,x]] or not pas[V[y,z,x]] or y<1 or y+3>=H: continue
            u=V[y-1,z,x]; 
            if not pas[V[y+1,z,x]] or not pas[V[y+2,z,x]]: 
                continue
            if lv[u] or not NATU[u]: continue
            V[y,z,x]=u if full_[u] else I('terracotta' if lst!='합_황혼.npz' else 'coarse_dirt'); nn+=1
            if N0()[V[y-1,z,x]]=='grass_block': V[y-1,z,x]=I('dirt')
        if not nn: R0('더 못 돋움',int(q.sum()),[at(p) for p in np.argwhere(q)[:4]]); break
    # 골목 빛
    if n=='마을':
        D=json.load(open('../29-3/_마을.json')); hut=np.zeros((Z,X),int); 
        for t,(xa,xb,za,zb,f,y,hh) in enumerate(D['hut'],1): hut[max(0,za-O[2]):zb-O[2]+1,xa-O[0]:xb-O[0]+1]=t
        RG=np.zeros((Z,X),bool); RG[3120-O[2]:3182-O[2],5126-O[0]:5212-O[0]]=1; RG[3096-O[2]:3132-O[2],5194-O[0]:5230-O[0]]=1; RG|=ND.binary_dilation(hut>0,iterations=5); F,Bk,st=home(V); air=K.tabs()['air']; add=[]
        def dark(): 
            L1=LI.light(V[:60]); sp=np.zeros(L1.shape,bool); sp[1:-1]=K.tabs()['full'][V[:58]]&K.tabs()['pas'][V[1:59]]&K.tabs()['air'][V[2:60]]; return L1,sp&F[:60]&RG[None]
        L1,q=dark(); R0('골목 빛0 전',f'{(q&(L1==0)).sum()/q.sum():.0%}')
        for r in range(4):
            d=np.argwhere(q&(L1==0)); np.random.default_rng(r).shuffle(d)
            for y,z,x in d:
                if any(abs(y-a)+abs(z-c)+abs(x-e)<13 for a,c,e in add): continue
                # 벽에 붙은 자리: 모난 기둥 등
                best=None
                for z2 in range(max(1,z-4),min(Z-1,z+5)):
                    for x2 in range(max(1,x-4),min(X-1,x+5)):
                        if not q[y,z2,x2] or not K.tabs()['air'][V[y:y+3,z2,x2]].all(): continue
                        nb=[(z2+a,x2+c) for a,c in((0,1),(0,-1),(1,0),(-1,0))]; s_=[~K.tabs()['pas'][V[y:y+2,a,c]] for a,c in nb]; k=sum(bool(t.all()) for t in s_)
                        if k not in(1,2) : continue
                        # 옆 칸들이 문간이 아니고 지나갈 폭이 남는지
                        fr=sum(bool(F[y-1:y+2,a,c].any()) for a in range(z2-1,z2+2) for c in range(x2-1,x2+2))
                        if fr<5: continue
                        e=abs(z2-z)+abs(x2-x)
                        if best is None or e<best[0]: best=(e,z2,x2)
                if best is None: continue
                _,z2,x2=best; V[y,z2,x2]=I('mud_brick_wall',up='true'); V[y+1,z2,x2]=I('lantern',hanging='false'); add.append((y,z2,x2)); q[y,z2,x2]=0
            L1,q=dark()
            if (q&(L1==0)).sum()/q.sum()<.1: break
        F2,B2,_=home(V); R0('등',len(add),'골목 빛0 후',f'{(q&(L1==0)).sum()/q.sum():.0%}','등 때문에 못 닿음',int((F&~F2).sum()))
        sk=np.zeros(V.shape,bool)
    sd=tab(lambda n,p:n in('sand','red_sand','gravel'))[V]; u=np.zeros_like(sd); u[1:]=K.tabs()['pas'][V[:-1]]; q=sd&u&(V!=A); V[q]=I('orange_terracotta' if '사막' in lst else 'dirt'); R0('떨어질 모래',int(q.sum())); R0('이음',connect(V,V!=A))
    put(lst,b,A,V,O); R0('바뀐 칸',int((V!=A).sum()),f'{time.time()-t0:.0f}s'); print(*R,sep='\n   ',flush=True)
