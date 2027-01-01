"""41-1 검사: 물샘·뜬 것·지은 것·사람과 곰·동굴·물가 곧은 선·낚시 자리·걷기"""
from 강 import *
def rl(t): V=load(t); [io.REG.get(k.split('[')[0].split(':')[-1],**(dict(a.split('=') for a in k[:-1].split('[')[1].split(',')) if '[' in k else {})) for k in json.load(open('_N_이름.json'))]; return V,np.load(f'_N{t}.npy')
rl('가'); nm=np.array(io.REG.names+['?']).astype(str); ky=np.array(list(io.REG.keys)+['?']).astype(str)
airT,plT,trT,flT=[np.append(TT[k],False)[:len(nm)] if len(TT[k])<len(nm) else TT[k] for k in('air','plant','tree','fluid')]
wT=np.isin(nm,['water','seagrass','tall_seagrass','kelp','kelp_plant','lily_pad'])&(nm!='lily_pad'); srcT=np.array([k.endswith('water[level=0]') or 'seagrass' in k for k in ky]); fence=np.char.endswith(nm,'_fence'); tree=trT|fence
solT=~(airT|plT|trT|flT|fence)
NAT=np.isin(nm,['stone','andesite','diorite','granite','tuff','dirt','grass_block','coarse_dirt','gravel','moss_block','rooted_dirt','podzol','clay','sand','deepslate','calcite','cobblestone','mossy_cobblestone','mud','sandstone','dripstone_block','smooth_basalt'])|np.char.endswith(nm,'_ore')|airT|plT|trT|flT|fence
new=np.zeros((1400,1600),bool); op=np.zeros((1400,1600),bool); lvl=np.full((1400,1600),-999)
for t in('가','나'):
    V,N=rl(t); B=BOX[t]; O=(B[0],B[4],B[2]); w=np.s_[B[2]-Z0:B[3]-Z0,B[0]-X0:B[1]-X0]; ch=N!=V; c2=ch.any(0); near=ND.binary_dilation(ch,iterations=1); H,Z,X=N.shape; print('==',t,'바뀐 칸',int(ch.sum()),'열',int(c2.sum()),'가장자리 닿음',bool(c2[[0,-1]].any() or c2[:,[0,-1]].any()))
    src=srcT[N]; pas=(airT|plT)[N]&~wT[N]; lk=np.zeros_like(src); lk[1:]|=src[1:]&pas[:-1]
    for ax,s in((1,1),(1,-1),(2,1),(2,-1)): lk|=src&np.roll(pas,s,ax)
    p=np.argwhere(lk&near); print('옆·밑이 빈 고인 물',len(p),[(int(x)+O[0],int(y)+O[1],int(z)+O[2]) for y,z,x in p[:6]])
    g=np.isin(nm,['gravel','sand'])[N]; q=g[1:]&~solT[N[:-1]]&near[1:]; print('밑 빈 자갈',int(q.sum()))
    bt=ch&~NAT[V]; print('지은 것이 바뀐 칸',int(bt.sum()),collections.Counter(nm[V[bt]].tolist()).most_common(12)); p=np.argwhere(bt); print('   자리',sorted({(int(x)+O[0]>>3<<3,int(z)+O[2]>>3<<3) for y,z,x in p})[:20])
    # 뜬 덩이: 땅에 안 이어진 것이 늘었나
    def floating(A):
        m=~(airT|plT|flT)[A]; m2=m[:, :, :]; l,k=ND.label(m2,np.ones((3,3,3))); n=np.bincount(l.ravel(),minlength=k+1); e=np.unique(np.r_[l[0].ravel(),l[:,0].ravel(),l[:,-1].ravel(),l[:,:,0].ravel(),l[:,:,-1].ravel()]); n[e]=0; n[0]=0; return l,n
    l1,n1=floating(N); l0,n0=floating(V); i=np.nonzero(n1)[0]; o=ND.find_objects(l1); new_=[]
    for a in i:
        s=o[a-1]; m=l1[s]==a
        if (ch[s]&m).any() or n0[np.unique(l0[s][m])].sum()==0: new_.append((int(n1[a]),s[2].start+O[0],s[0].start+O[1],s[1].start+O[2],collections.Counter(nm[N[s][m]].tolist()).most_common(2)))
    print('새로 뜬 덩이',len(new_),sorted(new_,reverse=True)[:8],'| 원래 뜬 덩이',int((n0>0).sum()))
    tb=tree[N]&near; print('잎만 남은 나무(줄기 없는 덩이)',end=' '); l,k=ND.label(tree[N],np.ones((3,3,3))); lg=np.array([a.endswith(('_log','_wood')) for a in nm])[N]; hl=np.zeros(k+1,bool); hl[np.unique(l[lg])]=1; tc=np.unique(l[tree[N]&ND.binary_dilation(ch,iterations=2)]); print(sum(1 for a in tc if a and not hl[a]))
    # 땅속 빈 곳과 이어졌나
    dig=ch&pas|ch&wT[N]; old=(airT|flT)[V]; gr=hmap(V.astype(np.int32),O)-O[1]; yy=np.arange(H)[:,None,None]; cave=old&(yy<gr[None]-3); tc=ND.binary_dilation(dig,ND.generate_binary_structure(3,1))&cave&~ch; p=np.argwhere(tc); print('뚫린 땅속 빈 곳',len(p),[(int(x)+O[0],int(y)+O[1],int(z)+O[2]) for y,z,x in p[:5]])
    d=ND.distance_transform_edt(~c2); J=F['J']; r=sorted((round(float(d[int(z)-O[2],int(x)-O[0]]),1),float(x),float(z)) for x,z in J if O[0]<=x<O[0]+X and O[2]<=z<O[2]+Z)[:5]; print('사람·곰까지 가장 가까운 바뀐 열',r)
    top=np.where(src.any(0),H-1-np.argmax(src[::-1],0),-1); 
    def openw(A):
        s=srcT[A]; tp=np.where(s.any(0),H-1-np.argmax(s[::-1],0),0); zz,xx=np.mgrid[0:Z,0:X]; ok=s.any(0)&airT[A[np.minimum(tp+1,H-1),zz,xx]]; lv=np.where(ok,tp,-1); r=np.zeros((Z,X),bool)
        for L in np.unique(lv[lv>=0]):
            if L<1 or L+2>=H or (lv==L).sum()<25: continue
            a=s[L]&s[L-1]&airT[A[L+1]]&airT[A[L+2]]; r|=ND.minimum_filter(a.astype(np.uint8),5)>0
        return r,lv
    o1,lv=openw(N); o0,lv0=openw(V); print('트인 물',int(o0.sum()),'→',int(o1.sum()),'| 물 표면',int((lv0>=0).sum()),'→',int((lv>=0).sum())); new[w]|=o1&~o0
    wm=F['wat'][w]; e=[]
    for ax in(0,1):
        for s in(1,-1):
            a=wm&~np.roll(wm,s,ax); a=a if ax==0 else a.T
            for li in range(a.shape[0]):
                k=0
                for j,v in enumerate(a[li]):
                    k=k+1 if v else 0
                    if k: e.append((k,ax,li,j))
    e.sort(reverse=True); print('물가 가장 긴 곧은 선',[(k,(j+O[0],li+O[2]) if ax==0 else (li+O[0],j+O[2])) for k,ax,li,j in e[:4]])
    # 물에서 나오기: 물가 땅이 수면과 같은 높이(또는 +1)인 비율
    sol=solT[N]; L=F['LV'][w]-O[1]; k=ok=0; 
    for a,b in((0,1),(1,0),(0,-1),(-1,0)):
        nb=wm&~np.roll(wm,(a,b),(0,1)); 
        for z,x in np.argwhere(nb):
            zz,xx=z-a,x-b
            if 0<=zz<Z and 0<=xx<X: k+=1; ok+=not sol[min(H-1,L[z,x]+2),zz,xx] and not sol[min(H-1,L[z,x]+1),zz,xx]
    print('올라설 수 있는 물가 %d/%d'%(ok,k))
    del l1,l0,l
Zq=np.load('../41-0/_물전체.npz'); g,w_,d=[Zq[k][2500:3900,2400:4000] for k in 'gwd']; b=np.load('../41-0/_방안.npz'); S4=4; fs=b['fs']|b['cave']; nn=np.zeros((6000,6000),bool); nn[2500:3900,2400:4000]=new; n4=ND.uniform_filter(nn.astype(np.float32),4)[::4,::4]>.3
land=~b['wet']&(np.load('../41-0/_흐름.npz')['g']>-40); hill=np.zeros_like(land); hill[2690//4:3700//4,2450//4:3820//4]=1; hill&=land; mn=land.copy(); mn[4150//4:,2700//4:4200//4]=0
for t,f in(('동굴 뒤',fs),('강과 못 뒤',fs|n4)): D=ND.distance_transform_edt(~f)*4; print(t,'언덕 가운데값',round(float(np.median(D[hill&~n4]))),'200칸 넘음 %d%%'%round(100*(D[hill&~n4]>200).mean()),'| 맵',round(float(np.median(D[mn]))),'%d%%'%round(100*(D[mn]>200).mean()))
