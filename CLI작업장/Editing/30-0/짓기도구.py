"""덧짓기 도구: 정본 상자(V) 위에 칸을 놓고 바뀐 목록(npz)을 냄. 상태 이름은 다 적고, 물에 잠기는 것은 물 머금게, 담·울타리 이음은 끝에 맞춤."""
import sys; sys.path.insert(0,'../26-0'); from 공통 import *; import random,json,collections
ST=lambda k,f,h='bottom':f'{k}_stairs[facing={f},half={h},shape=straight,waterlogged=false]'
SL=lambda k,t='bottom':f'{k}_slab[type={t},waterlogged=false]'
LG=lambda k,a='y':f'{k}[axis={a}]'
LV=lambda k:f'{k}_leaves[distance=1,persistent=true,waterlogged=false]'
LN=lambda h=False,k='lantern':f'{k}[hanging={"true" if h else "false"},waterlogged=false]'
FN=lambda k:f'{k}_fence[east=false,north=false,south=false,waterlogged=false,west=false]'
WL=lambda k:f'{k}_wall[east=none,north=none,south=none,up=true,waterlogged=false,west=none]'
FC={'north':(0,-1),'south':(0,1),'west':(-1,0),'east':(1,0)}; OP={'north':'south','south':'north','west':'east','east':'west'}
class S:
    def __init__(s,B):
        s.B=B; s.V=C.load_box(Path('바탕섬'),*B); s.O={}; s.BE=[]; s.K={}; T=C.tables(); s.air=T['air'][s.V]; s.wat=np.isin(np.array(io.REG.names),['water','bubble_column'])[s.V]; s.plant=T['plant'][s.V]; s.tree=T['tree'][s.V]; so=~(s.air|s.wat|s.plant|s.tree); s.so=so; s.g=np.where(so.any(0),s.V.shape[0]-1-np.argmax(so[::-1],0),0)+B[4]; w=s.wat.any(0); s.w=np.where(w,s.V.shape[0]-1-np.argmax(s.wat[::-1],0)+B[4],-999); s.w[s.w<s.g]=-999
        T_=np.array([bool(C.ART(n)) for n in io.REG.names]+[False]); s.art=T_[s.V].any(0); s.NM=np.array(io.REG.names)
    def i(s,x,z): return int(z)-s.B[2],int(x)-s.B[0]
    def inn(s,x,z): return s.B[0]<=x<s.B[1] and s.B[2]<=z<s.B[3]
    def G(s,x,z): return int(s.g[s.i(x,z)])
    def W(s,x,z): return int(s.w[s.i(x,z)])
    def old(s,x,y,z): return str(s.NM[s.V[(int(y)-s.B[4],)+s.i(x,z)]])
    def isw(s,x,y,z): return bool(s.wat[(int(y)-s.B[4],)+s.i(x,z)])
    def put(s,x,y,z,k,soft=False):
        x,y,z=int(x),int(y),int(z)
        if not s.inn(x,z): return
        if soft:
            o=s.O.get((x,y,z)); 
            if (o and o!='air') or (not o and not(s.air[(y-s.B[4],)+s.i(x,z)] or s.plant[(y-s.B[4],)+s.i(x,z)] or s.isw(x,y,z))): return
        if s.isw(x,y,z):
            if k=='air': k='water[level=0]'
            elif 'waterlogged=false' in k and 'lantern' not in k: k=k.replace('waterlogged=false','waterlogged=true')
        elif k.startswith('lily_pad') and not s.isw(x,y-1,z): return
        s.O[(x,y,z)]=k
    def get(s,x,y,z):
        o=s.O.get((x,y,z)); return o.split('[')[0] if o else s.old(x,y,z)
    def solid(s,x,y,z):
        n=s.get(x,y,z); return not(n in('air','water','cave_air') or C.PLANT(n) or n.endswith(('_slab','_stairs','_fence','_wall','lantern','_trapdoor','_carpet','ladder','_bars','chain','bell','_leaves','_door','campfire','lily_pad')))
    def finish(s,nm,DROP=(),CUT=()):
        for (x,y,z),k in list(s.O.items()):
            n=k.split('[')[0]
            if n.endswith('_fence') or n.endswith('_wall') or n in('iron_bars','glass_pane'):
                c={}
                for f,(a,b) in FC.items(): m=s.get(x+a,y,z+b); c[f]=s.solid(x+a,y,z+b) or (m.endswith('_fence') and n.endswith('_fence')) or (n.endswith('_wall') and m.endswith('_wall')) or (n in('iron_bars','glass_pane') and m in('iron_bars','glass_pane'))
                wl='true' if 'waterlogged=true' in k else 'false'
                if n.endswith('_wall'):
                    v=[c[f] for f in('north','south','east','west')]; st=(v==[1,1,0,0] or v==[0,0,1,1]) and not s.solid(x,y+1,z); q=lambda f:'low' if c[f] else 'none'; s.O[(x,y,z)]=f"{n}[east={q('east')},north={q('north')},south={q('south')},up={'false' if st and s.get(x,y+1,z)=='air' else 'true'},waterlogged={wl},west={q('west')}]"
                else: q=lambda f:'true' if c[f] else 'false'; s.O[(x,y,z)]=f"{n}[east={q('east')},north={q('north')},south={q('south')},waterlogged={wl},west={q('west')}]"
        # 놓은 칸 때문에 떠 버린 풀·연잎은 비움
        for (x,y,z),k in list(s.O.items()):
            n=k.split('[')[0]
            for q in(1,2):
                if (x,y+q,z) not in s.O and y+q<s.B[5]:
                    m=s.old(x,y+q,z)
                    if C.PLANT(m) and (n in('air','water') or not s.solid(x,y,z) or m=='lily_pad' or m in('fern','large_fern','short_grass','tall_grass') and n not in('grass_block','dirt','mud','podzol','moss_block','coarse_dirt','rooted_dirt')): s.O[(x,y+q,z)]='air'
                    else: break
        for q in DROP: s.O.pop(q,None)
        for q in CUT: s.O[q]='air'
        if not s.O: s.O[(s.B[0],s.B[5]-1,s.B[2])]='stone'
        c=np.array(list(s.O),np.int32); K={}; b=[];a=[]; keep=[]
        nid=ids(['minecraft:'+k for k in s.O.values()]); od=s.V[c[:,1]-s.B[4],c[:,2]-s.B[2],c[:,0]-s.B[0]]; m=od!=nid; c,nid,od=c[m],nid[m],od[m]; kk=lambda q:np.array([K.setdefault(io.REG.keys[i],len(K)) for i in q.tolist()],np.int32); b,a=kk(od),kk(nid); np.savez_compressed(f'합_{nm}.npz',c=c,b=b,a=a,keys=np.array(list(K))); json.dump(s.BE,open(f'엔_{nm}.json','w')); s.V2=s.V.copy(); s.V2[c[:,1]-s.B[4],c[:,2]-s.B[2],c[:,0]-s.B[0]]=nid
        T=C.tables(); so=~T['air'][s.V2]&~T['fluid'][s.V2]&~np.isin(np.array(io.REG.names+['']),['lily_pad'])[s.V2]; lb,n=ndi.label(so,ndi.generate_binary_structure(3,3)); lb[:,[0,-1]]=0; big=np.argmax(np.bincount(lb.ravel())[1:])+1; fl=collections.Counter(lb[c[:,1]-s.B[4],c[:,2]-s.B[2],c[:,0]-s.B[0]].tolist()); fl.pop(0,None); fl.pop(big,None); N=np.array(io.REG.names); out=[]
        sl=ndi.find_objects(lb) if fl else []
        if fl:   # 네 칸 이하로 떨어진 부스러기는 놓지 않음
            sz=np.bincount(lb.ravel()); mo=np.isin(np.array(io.REG.names),['pale_hanging_moss','vine']+[n for n in io.REG.names if n.endswith(('_leaves','_log','_wood'))])[s.V2]; ms=np.bincount(lb[mo],minlength=len(sz)); sm=np.isin(lb,[q for q in fl if sz[q]<=12 or (sz[q]<60 and ms[q]>sz[q]*.5)]); D_=[(int(x+s.B[0]),int(y+s.B[4]),int(z+s.B[2])) for y,z,x in np.argwhere(sm)]
            st_=set(DROP); C_=[q for q in D_ if q in st_ and q not in set(CUT)]; D_=[q for q in D_ if q not in st_]
            if C_ and not D_: print('옛 부스러기 비움',len(C_)); return s.finish(nm,list(DROP),list(CUT)+C_)
            if D_: print('부스러기',len(D_)); return s.finish(nm,list(DROP)+D_,CUT)
        for q in list(fl)[:25]:
            o_=[t.start for t in sl[q-1]]; w=np.argwhere(lb[sl[q-1]]==q)+o_
            if len(w): out.append((int(w[0][2]+s.B[0]),int(w[0][0]+s.B[4]),int(w[0][1]+s.B[2]),len(w),str(N[s.V2[tuple(w[0])]])))
        print(nm,'바뀐 칸',len(c),'뜬 덩이',len(fl),out)
    def eye(s,nm,e,l,size=(760,460),fov=75,md=150):
        im=C.eye_img(s.V2,(s.B[0],s.B[4],s.B[2]),e,l,size=size,fov=fov,maxd=md); label(im,nm); im.save(f'../../Preview/30-0/{getattr(s,"PF","_늪_")}{nm}.png')
def ndnoise(shape,s,seed):
    r=np.random.default_rng(seed); a,b=shape; n=ndi.zoom(r.standard_normal((int(a/s)+5,int(b/s)+5)),s,order=3)[int(s):int(s)+a,int(s):int(s)+b]; return n/n.std()
class T_(S):
    """땅 모양까지 바꾸는 판: V0(정본) → 땅 고침 V → 칸 놓기 O → 견줌"""
    def __init__(s,B): super().__init__(B); s.V0=s.V.copy(); s.Y=np.arange(B[4],B[5])[:,None,None]; s.zz,s.xx=np.mgrid[B[2]:B[3],B[0]:B[1]]; s.h=s.g.copy(); s.drop=np.zeros_like(s.art); s.comps()
    def comps(s):
        from scipy.spatial import cKDTree; from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
        N=np.array(io.REG.names+['']); sn=np.isin(N,['vine','pale_hanging_moss','cocoa','snow'])[s.V]&ndi.binary_dilation(s.tree,iterations=1); q=np.argwhere(s.tree|sn); wd=np.array([n.endswith(('_log','_wood','_stem')) or n=='mangrove_roots' for n in N])[s.V[tuple(q.T)]]; l=np.flatnonzero(wd); s.tq=q; s.tl=np.full(len(q),-1)
        if len(l):
            p=cKDTree(q[l]).query_pairs(1.8,output_type='ndarray'); _,lb=connected_components(coo_matrix((np.ones(len(p)),(p[:,0],p[:,1])),(len(l),)*2),directed=False); s.tl[l]=lb; o=np.flatnonzero(~wd); d,j=cKDTree(q[l]).query(q[o],distance_upper_bound=11); k=np.isfinite(d); s.tl[o[k]]=lb[j[k]]
        s.twd=wd
    def reshape(s,H,fill,sea=-18,surf=None):
        """H: 새 땅 높이(정수), fill: 돋운 속을 채울 번호 배열(열마다), surf: {번호: 마스크} 겉 한 칸. 나무는 밑동 따라 통째로."""
        h=s.g; sea=np.where(s.w>-900,np.maximum(s.w,sea),sea) if not hasattr(s,'wl') else s.wl; s.wl=sea; H=H.astype(int); d=H-h; ch=d!=0; V=s.V; B=s.B; q=s.tq; l=s.tl; n=l.max()+1 if len(l) else 0; o=np.argsort(l,kind='stable'); st=np.searchsorted(l[o],np.arange(n+1)); mv=[]; dr=0
        wet=(H<=sea)&(h>sea)
        for i in range(n):
            j=o[st[i]:st[i+1]]; c=q[j]; 
            if not (ch|s.drop)[c[:,1],c[:,2]].any(): continue
            w=c[s.twd[j]]; b=w[w[:,0]==w[:,0].min()][0]; v=V[tuple(c.T)].copy(); mv.append((c,v,b,int(d[b[1],b[2]]))); 
        for c,v,b,e in mv: V[tuple(c.T)]=0 if False else ids(['minecraft:air'])[0]
        lone=np.flatnonzero(l<0); c=q[lone]; k=ch[c[:,1],c[:,2]]; V[tuple(c[k].T)]=ids(['minecraft:air'])[0]
        AIR=ids(['minecraft:air'])[0]; WAT=ids(['minecraft:water[level=0]'])[0]; Y=s.Y; b0=h-2
        idx=np.where(Y>=b0+d,Y-d,Y)-B[4]; N=np.take_along_axis(V,idx.clip(0,V.shape[0]-1),0); N=np.where((Y>=b0)&(Y<b0+d),fill[None],N); T=C.tables(); fl=T['fluid'][N]; pl=T['plant'][N]
        up=(Y>H)&ch[None]; N=np.where(up&fl,AIR,N); N=np.where(up&((h<=sea)|(H<=sea))[None]&pl,AIR,N); N=np.where(up&(Y<=sea[None])&(H<sea)[None]&(T['air'][N]|(T['plant'][N])),WAT,N)
        if surf:
            for k,m in surf.items():
                zz,xx=np.nonzero(m); N[H[zz,xx]-B[4],zz,xx]=k; a=N[H[zz,xx]+1-B[4],zz,xx]; p=T['plant'][a]; zz,xx=zz[p],xx[p]; N[H[zz,xx]+1-B[4],zz,xx]=np.where(H[zz,xx]<sea[zz,xx],WAT,AIR); a=N[H[zz,xx]+2-B[4],zz,xx]; p=T['plant'][a]; zz,xx=zz[p],xx[p]; N[H[zz,xx]+2-B[4],zz,xx]=np.where(H[zz,xx]+1<sea[zz,xx],WAT,AIR)
        s.V=N; keep=0
        for c,v,b,e in mv:
            if wet[b[1],b[2]] or s.drop[b[1],b[2]]: dr+=1; continue
            e=int(H[b[1],b[2]])-int(h[b[1],b[2]]); y=c[:,0]+e; k=(y>=0)&(y<B[5]-B[4]); yy,zz,xx=y[k],c[k,1],c[k,2]; a=N[yy,zz,xx]; f=T['air'][a]|T['plant'][a]; N[yy[f],zz[f],xx[f]]=v[k][f]; keep+=1
        print('땅 고침 열',int(ch.sum()),'옮긴 나무',keep,'뺀 나무',dr); s.refresh()
    def refresh(s):
        T=C.tables(); s.air=T['air'][s.V]; N=np.array(io.REG.names); s.wat=np.isin(N,['water','bubble_column'])[s.V]; s.plant=T['plant'][s.V]; s.tree=T['tree'][s.V]; so=~(s.air|s.wat|s.plant|s.tree); s.so=so; s.g=np.where(so.any(0),s.V.shape[0]-1-np.argmax(so[::-1],0),0)+s.B[4]; w=s.wat.any(0); s.w=np.where(w,s.V.shape[0]-1-np.argmax(s.wat[::-1],0)+s.B[4],-999); s.w[s.w<s.g]=-999; s.NM=N; s.art=np.array([bool(C.ART(n)) for n in N])[s.V].any(0)
    def faces(s,m,mat,cap=None):
        """드러난 옆면(이웃보다 높은 칸)을 mat(y,z,x→번호) 로. cap: 윗칸을 남길 열"""
        H=s.g; lo=ndi.minimum_filter(H,3); Y=s.Y; f=m[None]&(Y<=H)&(Y>=lo-1)
        if cap is not None: f&=~(cap[None]&(Y==H))
        k=np.argwhere(f); s.V[tuple(k.T)]=mat(k[:,0]+s.B[4],k[:,1],k[:,2]); up=np.argwhere(m&~(cap if cap is not None else np.zeros_like(m))); a=s.V[H[up[:,0],up[:,1]]+1-s.B[4],up[:,0],up[:,1]]; T=C.tables(); p=T['plant'][a]; up=up[p]
        for q in(1,2): 
            y=H[up[:,0],up[:,1]]+q-s.B[4]; a=s.V[y,up[:,0],up[:,1]]; p=T['plant'][a]; s.V[y[p],up[p,0],up[p,1]]=np.where(y[p]+s.B[4]<=s.wl[up[p,0],up[p,1]],ids(['minecraft:water[level=0]'])[0],ids(['minecraft:air'])[0])
    def done(s,nm):
        s.refresh(); s.V_t=s.V; s.finish(nm+'_칸'); V2=s.V2; T=C.tables()
        for _ in range(3):   # 밑 잃은 풀·모래
            p=T['plant'][V2]&~T['tallp'][V2]; b=p.copy(); b[1:]&=T['air'][V2[:-1]]; V2[b]=ids(['minecraft:air'])[0]
        # 검토 고침: 끊긴 잎 뭉치, 반쪽 풀, 돌 위 풀, 밑 빈 바위
        N=np.array(io.REG.names); AIR=ids(['minecraft:air'])[0]; wd=np.array([n.endswith(('_log','_wood','_stem')) or n=='mangrove_roots' for n in N])
        tr=T['tree'][V2]; lb,k=ndi.label(tr,ndi.generate_binary_structure(3,3)); hl=np.zeros(k+1,bool); hl[np.unique(lb[wd[V2]&tr])]=1; so=~T['air'][V2]&~T['plant'][V2]&~tr&~T['fluid'][V2]; sp=tr.copy(); sp[1:]&=so[:-1]; sp[0]=0; hl[np.unique(lb[sp])]=1; tc=ndi.binary_dilation((s.g!=s.h)|s.drop|(V2!=s.V0).any(0),iterations=2); cg=np.zeros(k+1,bool); cg[np.unique(lb[tr&tc[None]])]=1; q=tr&~hl[lb]&cg[lb]; print('끊긴 잎',int(q.sum())); V2[q]=AIR
        ks=np.array(io.REG.keys); lw=np.array(['half=lower' in a and 'door' not in a for a in ks])&T['plant'][:len(ks)]; up=np.array(['half=upper' in a and 'door' not in a for a in ks])&T['plant'][:len(ks)]; a,b=lw[V2],up[V2]; h1=a.copy(); h1[:-1]&=~b[1:]; h2=b.copy(); h2[1:]&=~a[:-1]; h2[0]=0; q=(h1|h2)&tc[None]; print('반쪽 풀',int(q.sum())); V2[q&~T['water'][V2]]=AIR
        V2[1:][V2[1:]==-1]=AIR; gr=np.isin(N,['short_grass','fern','tall_grass','large_fern','bush','firefly_bush','dandelion','oxeye_daisy','azure_bluet','white_tulip','pink_tulip','allium','lilac','peony','sunflower','cornflower','lily_of_the_valley','blue_orchid','poppy','rose_bush','azalea','flowering_azalea','pink_petals','leaf_litter'] ); rk=np.array([n in('stone','andesite','tuff','diorite','calcite','granite','sandstone','cobblestone','mossy_cobblestone','sand','gravel') or 'terracotta' in n for n in N]); 
        for _ in range(2): q=gr[V2]; q[1:]&=rk[V2[:-1]]|T['air'][V2[:-1]]; q[0]=0; q&=(V2!=s.V0)|tc[None]; print('돌 위 풀',int(q.sum())); V2[q]=AIR
        rc=np.isin(N,['stone','andesite','mossy_cobblestone','cobblestone'])
        for _ in range(4): q=rc[V2]&(V2!=s.V0); q[1:]&=T['air'][V2[:-1]]|T['plant'][V2[:-1]]; q[0]=0; q&=s.Y>-17; V2[q]=AIR
        fs=T['fall'][V2]; b=fs.copy(); b[1:]&=T['air'][V2[:-1]]|T['fluid'][V2[:-1]]; b[0]=0; k=np.argwhere(b&(V2!=s.V0)); print('받침 없는 모래·자갈',len(k)); V2[tuple((k-[1,0,0]).T)]=ids(['minecraft:stone'])[0]
        W0=ids(['minecraft:water[level=0]'])[0]; tcc=ndi.binary_dilation((V2!=s.V0).any(0),iterations=2)
        for _ in range(12):   # 바다 밑 빈 주머니는 물로
            sr=V2==W0; ar=T['air'][V2]&(s.Y<=-19)&tcc[None]; nb_=np.zeros_like(sr); nb_[:,1:]|=sr[:,:-1]; nb_[:,:-1]|=sr[:,1:]; nb_[:,:,1:]|=sr[:,:,:-1]; nb_[:,:,:-1]|=sr[:,:,1:]; nb_[:-1]|=sr[1:]; q=ar&nb_
            if not q.any(): break
            V2[q]=W0
        w=T['water'][V2]; a=T['air'][V2]; dd=(V2!=s.V0); d3=ndi.binary_dilation(dd,iterations=1); lk=np.zeros_like(w); src=w&(V2==ids(['minecraft:water[level=0]'])[0]); lk[:,1:]|=src[:,1:]&a[:,:-1]; lk[:,:-1]|=src[:,:-1]&a[:,1:]; lk[:,:,1:]|=src[:,:,1:]&a[:,:,:-1]; lk[:,:,:-1]|=src[:,:,:-1]&a[:,:,1:]; lk[1:]|=src[1:]&a[:-1]; k=np.argwhere(lk&d3); print('물 새는 칸',len(k),[(int(x+s.B[0]),int(y+s.B[4]),int(z+s.B[2])) for y,z,x in k[:12]])
        c=np.argwhere(dd); od,nw=s.V0[tuple(c.T)],V2[tuple(c.T)]; K={}; kk=lambda q:(lambda u,i:np.array([K.setdefault(io.REG.keys[j],len(K)) for j in u.tolist()],np.int32)[i])(*np.unique(q,return_inverse=True)); b_,a_=kk(od),kk(nw); np.savez_compressed(f'합_{nm}.npz',c=(c[:,[2,0,1]]+[s.B[0],s.B[4],s.B[2]]).astype(np.int32),b=b_,a=a_,keys=np.array(list(K))); json.dump(s.BE,open(f'엔_{nm}.json','w')); print(nm,'합 바뀐 칸',len(c)); Path(f'합_{nm}_칸.npz').unlink(); Path(f'엔_{nm}_칸.json').unlink(missing_ok=True)
        aa=np.zeros(s.V0.shape,bool); an=np.array([bool(C.ART(n)) for n in io.REG.names]); aa=an[s.V0]&dd; print('바뀐 사람 손 칸',int(aa.sum()),__import__('collections').Counter(np.array(io.REG.names)[s.V0[aa]].tolist()).most_common(6)); pt=np.array(io.REG.names)=='dirt_path'; p0=pt[s.V0]; print('흙길',int(p0.sum()),'→',int(pt[V2].sum()))
        N=io.REG.names; ct=np.array([C.color_of(n) for n in N]+[(0,0,0)],np.uint8); ct[[i for i,n in enumerate(N) if n=='water']]=(50,80,150); na=~T['air'][V2]; h=V2.shape[0]-1-np.argmax(na[::-1],0); im=ct[np.take_along_axis(V2,h[None],0)[0]].astype(np.float32); so=na&~T['fluid'][V2]; g=V2.shape[0]-1-np.argmax(so[::-1],0); dp=np.clip(h-g,0,30); im[dp>0]=im[dp>0]*(1-dp[dp>0]/60)[:,None]+np.array((60,120,130))*np.clip(1-dp[dp>0]/8,0,1)[:,None]*.6; gy,gx=np.gradient(ndi.gaussian_filter(g.astype(float),1)); im=im*np.clip(1+(gx+gy)*-.1,.6,1.3)[...,None]; Image.fromarray(im.clip(0,255).astype(np.uint8)).save(f'../../Preview/30-0/_위_{nm}.png')
