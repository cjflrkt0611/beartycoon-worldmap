"""28-0 넣기 전 손질·검사 공용: 울타리 이음, 받침, 뜬 조각, 용암, 걷기, 밤빛, 목록"""
from 짓기 import *; import json,collections; from collections import deque
LP='../28-0/'
class Nm:
    """NM[V] 대신: 이름 조건을 블록 번호 표로 셈"""
    def __init__(s,V): s.V=V; s.nm=np.array(io.REG.names+['?']).astype(str); s.m=int(V.max())+1
    def isin(s,l): return np.isin(s.nm,l)[s.V]
    def end(s,e): return np.array([n.endswith(e) for n in s.nm])[s.V]
    def start(s,e): return np.array([n.startswith(e) for n in s.nm])[s.V]
    def prop(s,k,v): return np.array([p.get(k)==v for p in io.REG.props]+[False])[s.V]
def rd(f): d=np.load(f); return ids(d['keys'])[d['v']],tuple(int(q) for q in d['o'])
_fc={}
def full(i):
    if i not in _fc:
        n=io.REG.names[i]; b=[tuple(round(float(v),3) for v in q) for q in boxes(int(i))]; _fc[i]=b==[(0,0,0,1,1,1)] and not n.endswith('_leaves') and n not in('pumpkin','carved_pumpkin','jack_o_lantern','melon','barrier','water','lava','air')
    return _fc[i]
def lut(f,V):
    pr=np.zeros(len(io.REG.names)+1,bool); pr[V.ravel()]=1; t=np.zeros(len(pr),bool); t[[i for i in np.nonzero(pr)[0] if f(int(i))]]=1; return t[V]
D4=(('north',-1,0),('south',1,0),('west',0,-1),('east',0,1)); OP=dict(north='south',south='north',west='east',east='west')
def connect(V,ch):
    """바뀐 칸과 그 옆의 울타리·담·쇠창살 이음 상태를 게임 규칙대로 다시 정함"""
    N=Nm(V); near=ND.binary_dilation(ch); F=N.end('_fence'); Wl=N.end('_wall'); Pn=N.end('_pane')|N.isin(['iron_bars']); n=0
    gate=lambda i,d: io.REG.names[i].endswith('_fence_gate') and (io.REG.props[i].get('facing') in(('north','south') if d in('west','east') else ('west','east')))
    def stair(i,d): return io.REG.names[i].endswith('_stairs') and io.REG.props[i].get('facing')==OP[d]
    for y,z,x in np.argwhere((F|Wl|Pn)&near):
        i=int(V[y,z,x]); nm=io.REG.names[i]; pr=dict(io.REG.props[i]); c={}
        for d,a,b in D4:
            zz,xx=z+a,x+b
            if not(0<=zz<V.shape[1] and 0<=xx<V.shape[2]): c[d]=pr.get(d,'false') not in('false','none'); continue
            j=int(V[y,zz,xx]); m=io.REG.names[j]; st=full(j) or stair(j,d) or (m.endswith('_slab') and io.REG.props[j].get('type')=='double')
            if F[y,z,x]: c[d]=st or gate(j,d) or (m.endswith('_fence') and (m=='nether_brick_fence')==(nm=='nether_brick_fence'))
            elif Wl[y,z,x]: c[d]=st or gate(j,d) or m.endswith(('_wall','_pane')) and not m.endswith('_banner') or m=='iron_bars'
            else: c[d]=st or m.endswith(('_pane','_wall')) or m=='iron_bars'
        if Wl[y,z,x]:
            u=int(V[y+1,z,x]) if y+1<len(V) else AIR; um=io.REG.names[u]; cov=full(u); up_=io.REG.props[u]
            for d in c: c[d]=('tall' if cov or um.endswith('_wall') and up_.get(d) not in(None,'none') else 'low') if c[d] else 'none'
            k=[c[d]!='none' for d in('north','south','west','east')]; line=k in([1,1,0,0],[0,0,1,1]) ; pr['up']='false' if line and not(um not in('air',) and not cov) and not(um.endswith('_wall') and up_.get('up')=='true') else 'true'
        else: c={d:str(bool(v)).lower() for d,v in c.items()}
        pr.update(c); pr.setdefault('waterlogged','false'); k=io.REG.get(nm,**pr)
        if k!=i: V[y,z,x]=k; n+=1
    return n
def solidmask(V): return ~Nm(V).isin(['air','water','lava','cave_air'])
STAND=['short_grass','tall_grass','fern','large_fern','azure_bluet','oxeye_daisy','allium','cornflower','poppy','dandelion','lily_of_the_valley','bush','leaf_litter','moss_carpet','flower_pot','decorated_pot','cake','campfire','flowering_azalea','snow','torch','firefly_bush']
def support(V,ch):
    """받침 없는 것을 걷어 냄(바뀐 칸 둘레만). 걷은 이름별 수"""
    out=collections.Counter(); w=np.argwhere(ch); lo=np.maximum(w.min(0)-3,0); hi=w.max(0)+4; bx=tuple(slice(a,b) for a,b in zip(lo,hi)); V=V[bx]; near=ND.binary_dilation(ch[bx],iterations=2)
    for _ in range(6):
        N=Nm(V); fl=N.isin(['air','water','lava']); B=np.ones(V.shape,bool); B[1:]=fl[:-1]; U=np.ones(V.shape,bool); U[:-1]=fl[1:]
        kill=near&B&(N.start('potted_')|N.end('_carpet')|N.isin(STAND))
        soil=N.isin(['grass_block','dirt','coarse_dirt','podzol','moss_block','rooted_dirt','mud','farmland']); S=np.zeros(V.shape,bool); S[1:]=soil[:-1]; low=np.zeros(V.shape,bool); low[1:]=N.isin(['tall_grass','large_fern','peony','rose_bush','lilac','sunflower'])[:-1]; kill|=near&N.isin(['short_grass','tall_grass','fern','large_fern','azure_bluet','oxeye_daisy','allium','cornflower','poppy','dandelion','lily_of_the_valley','bush','flowering_azalea','firefly_bush'])&~S&~low
        L=N.isin(['lantern','soul_lantern']); hg=N.prop('hanging','true'); kill|=near&L&((hg&U)|(~hg&B))
        up2=N.prop('half','upper'); same=np.zeros(V.shape,bool); nid=np.unique(N.nm,return_inverse=True)[1][V]; same[1:]=nid[1:]==nid[:-1]; kill|=near&up2&~same
        s2=np.zeros(V.shape,bool); s2[:-1]=same[1:]; kill|=near&N.isin(['tall_grass','large_fern'])&~up2&~s2
        for y,z,x in np.argwhere(near&N.isin(['ladder'])):
            d=io.REG.props[V[y,z,x]]['facing']; dz,dx={'north':(1,0),'south':(-1,0),'west':(0,1),'east':(0,-1)}[d]
            if not full(int(V[y,z+dz,x+dx])): kill[y,z,x]=1
        if not kill.any(): break
        out.update(N.nm[V[kill]].tolist()); V[kill]=AIR
    return dict(out)
def loose(V,ch,most=400,pre=None):
    """바뀐 자리에 닿는, 땅에 안 이어진 덩이를 걷음"""
    s=solidmask(V); l,n=ND.label(s); z=np.bincount(l.ravel()); z[0]=0; q=(z>0)&(z<most)&(np.arange(n+1)!=z.argmax()); t=np.zeros(n+1,bool); t[np.unique(l[ND.binary_dilation(ch)&s])]=1; q&=t; m=q[l]&ND.binary_dilation(ch,iterations=8)
    if pre is not None: N=Nm(V); p=np.bincount(l[N.end(('_leaves','_wood','_log','_carpet'))|N.isin(['vine','dirt'])],minlength=n+1); o=np.bincount(l[pre],minlength=n+1); m&=((p>.7*z)&(o<.5*z))[l]
    c=collections.Counter(NM[V[m]].tolist()); V[m]=AIR; return int(m.sum()),c.most_common(8)
def lava(V,A):
    """새로 드러난 용암 옆 빈칸을 막음"""
    N=NM[V]; lv=lut(lambda i:io.REG.names[i]=='lava' and io.REG.props[i].get('level')=='0',V); a=N=='air'; a0=NM[A]=='air'; old=(A==V)&lv; n=0; mg=io.REG.get('magma_block'); bs=io.REG.get('smooth_basalt')
    src=lv&~(old&ND.binary_dilation(a0)); t=np.zeros_like(a)
    for ax in(1,2):
        for sg in(1,-1): t|=np.roll(src,sg,ax)&a
    d=np.zeros_like(a); d[:-1]=src[1:]&a[:-1]; V[t]=mg; V[d]=bs; return int(t.sum()),int(d.sum())
PASSN=('_carpet','_door','_fence_gate','_sign','_banner','_sapling','_tulip')
PLN=['air','ladder','short_grass','tall_grass','fern','large_fern','azure_bluet','oxeye_daisy','allium','cornflower','poppy','dandelion','lily_of_the_valley','bush','leaf_litter','firefly_bush','vine','snow','pink_petals','wildflowers','blue_orchid','orange_tulip','moss_carpet','glow_lichen','hanging_roots','torch','wall_torch','short_dry_grass','cobweb','iron_chain','lantern']
def walk(V,s,y0=0):
    """걷기(한 칸 오르기, 세 칸 내리기, 사다리). s=(y,z,x) 배열 자리"""
    N=Nm(V); P=N.isin(PLN)|N.end(('_carpet','_door','_fence_gate')); F=N.end(('_fence','_wall')); hot=N.isin(['lava','campfire','water']); LAD=N.isin(['ladder','vine']); st=np.zeros(V.shape,bool); st[1:-1]=((~P[:-2]&~hot[:-2]&~F[:-2])|LAD[1:-1])&P[1:-1]&P[2:]; D=np.full(V.shape,-1,np.int32); D[s]=0; q=deque([s]); H,Z,X=V.shape
    st=st.astype(np.uint8)
    while q:
        y,i,j=q.popleft(); d=D[y,i,j]+1
        for a,c in((1,0),(-1,0),(0,1),(0,-1)):
            ii,jj=i+a,j+c
            if not(0<=ii<Z and 0<=jj<X): continue
            for dy in(1,0,-1,-2,-3):
                yy=y+dy
                if yy<1 or yy>=H-2 or not st[yy,ii,jj]: continue
                if D[yy,ii,jj]>=0: break
                if dy==1 and not P[y+2,i,j]: continue
                if dy<0 and not P[yy:y+2,ii,jj].all(): continue
                D[yy,ii,jj]=d; q.append((yy,ii,jj)); break
        if LAD[y,i,j]:
            for dy in(1,-1):
                if 0<y+dy<H-2 and P[y+dy,i,j] and P[y+dy+1,i,j] and D[y+dy,i,j]<0: D[y+dy,i,j]=d; q.append((y+dy,i,j))
    return D,st.astype(bool)
LGT={'lantern':15,'shroomlight':15,'lava':15,'campfire':15,'sea_lantern':15,'glowstone':15,'jack_o_lantern':15,'ochre_froglight':15,'verdant_froglight':15,'pearlescent_froglight':15,'magma_block':3,'soul_lantern':10,'torch':14,'wall_torch':14,'soul_campfire':10,'amethyst_cluster':5}
def light(V):
    N=Nm(V); E=np.array([LGT.get(n,0) for n in N.nm],np.int8)[V]
    op=~lut(full,V)|(E>0)|N.end('glass'); E[lut(lambda i:io.REG.props[i].get('lit')=='false',V)]=0; L=E.copy()
    for t in range(14):
        m=L.copy()
        for ax in range(3):
            a=[slice(None)]*3; b=[slice(None)]*3; a[ax]=slice(1,None); b[ax]=slice(None,-1); a,b=tuple(a),tuple(b); np.maximum(m[a],L[b]-1,out=m[a]); np.maximum(m[b],L[a]-1,out=m[b])
        L=np.where(op,m,E)
    return L
def keepdirt(V,A,lo=1):
    """땅속에서 단단하던 돌이 흙으로 바뀐 칸은 옛것으로(겉 두 칸 빼고)"""
    q=Nm(V).isin(['dirt'])&Nm(A).isin(['stone','andesite','tuff','granite','diorite','deepslate','gravel','cobblestone']); e=V!=AIR; b=np.zeros_like(q); b[:-2]=e[2:]&e[1:-1]; q&=b; V[q]=A[q]; return int(q.sum())
BE=['barrel','campfire','decorated_pot','lectern','chiseled_bookshelf','smoker','blast_furnace','furnace','chest','soul_campfire']
def listing(tag,V,O):
    """지금 정본과의 차이 목록 npz + 블록 엔티티 자리"""
    sys.path.insert(0,'../26-0'); from importlib import import_module; C=import_module('공통'); L=C.L; H,Z,X=V.shape; A=C.C.load_box(C.Path(L.AR),O[0],O[0]+X,O[2],O[2]+Z,O[1],O[1]+H); A=A[:H,:Z,:X]; y,z,x=np.nonzero(V!=A); u,i=np.unique(np.r_[A[y,z,x],V[y,z,x]],return_inverse=True); k=len(y)
    np.savez_compressed(f'{tag}.npz',c=np.c_[x+O[0],y+O[1],z+O[2]].astype(np.int32),b=i[:k].astype(np.int32),a=i[k:].astype(np.int32),keys=np.array([io.REG.keys[j] for j in u])); q=Nm(V).isin(BE)&(V!=A); json.dump([[int(c+O[0]),int(a+O[1]),int(e+O[2]),str(NM[V[a,e,c]])] for a,e,c in np.argwhere(q)],open(f'_{tag}_엔티티.json','w')); print(tag,'칸',k,'엔티티',int(q.sum()),'리전',sorted({(int(p)>>9,int(r)>>9) for p,r in zip(x+O[0],z+O[2])}),flush=True); return A
