"""28-0 독립 검토 지적 고치기: 고침2.py 고목|굴|새벽 → 28-0_고침_<곳>.npz (정본과의 차이 목록)"""
from 마무리도구 import *; import time; import 지금그림 as J; sys.path.insert(0,'../26-0'); t0=time.time(); w=sys.argv[1]; T=lambda *a:print(f'[{time.time()-t0:.0f}s]',*a,flush=True)
J.SC['로비']=('새벽녘',(2940,3370,2980,3350,60,215)); V0,O=rd(f'끝_{w}.npz'); A,_=J.load({'굴':'굴','새벽':'로비','고목':'큰고목'}[w]); V=V0.copy(); H,Z,X=V.shape; at=lambda x,y,z:(y-O[1],z-O[2],x-O[0]); I=lambda n,**k:Bd(V[:1,:1,:1],O).id(n,**k); S26=np.ones((3,3,3))
if w=='고목':
    N,NA=Nm(V),Nm(A); SOIL=['dirt','grass_block','podzol','moss_block','rooted_dirt','coarse_dirt','calcite','clay','mud']; so=N.isin(SOIL); woodA=NA.end(('_wood','_log')); nat=~(woodA|NA.end(('_leaves','glass','_planks','_fence','_stairs','_slab','_carpet'))|NA.isin(PLN+['water','air','vine','cocoa']))
    # 옛 땅 높이: 아래에서 이어진 흙·돌 맨 위(나무 열은 둘레 가운데 값)
    s0=nat|woodA|NA.isin(['water']); top=np.where((~s0).any(0),np.argmax(~s0,0)-1,0)       # 바닥부터 이어진 윗칸
    wc=np.zeros((Z,X),bool); ii,jj=np.mgrid[0:Z,0:X]
    for k in range(0,4): wc|=woodA[np.clip(top-k,0,H-1),ii,jj]
    big=ND.binary_dilation(ND.binary_opening(wc,iterations=14),iterations=16); gd=np.where(wc,np.nan,top).astype(float); ok=~wc; _,ix=ND.distance_transform_edt(~ok,return_indices=True); near_=gd[ix[0],ix[1]]; sm=ND.gaussian_filter(np.where(ok,gd,0),3)/np.maximum(ND.gaussian_filter(ok.astype(float),3),1e-3); g=np.where(wc,np.minimum(np.where(ND.gaussian_filter(ok.astype(float),3)>.05,sm,near_),near_+1.5),gd); g=np.rint(g).astype(int)
    yy=np.arange(H)[:,None,None]; ch=V!=A; bad=so&ch&(yy>g[None])&~big[None]; T('흙기둥 칸',int(bad.sum()),'열',int((bad.sum(0)>3).sum()),'큰 고목 둘레 안(따로)',int((so&ch&(yy>g[None]+3)&big[None]).sum())); V[bad]=AIR
    # 땅 겉: 옛 줄기 자리 맨 위는 잔디
    ed=bad.any(0); tt=np.where(ed,H-1-np.argmax((~Nm(V).isin(PLN))[::-1],0),0)
    for z,x in np.argwhere(ed):
        k=g[z,x]; 
        if V[k,z,x]==AIR: 
            q=k
            while q>0 and V[q,z,x]==AIR and k-q<8: V[q,z,x]=I('dirt'); q-=1
        if NM[V[k,z,x]] in('dirt','rooted_dirt') and V[k+1,z,x]==AIR: V[k,z,x]=I('grass_block',snowy='false')
    # 새로 뜬 것(26방): 유리 든 덩이는 두고 나머지는 걷음
    def flo(U): s=solidmask(U); l,n=ND.label(s,S26); q=np.ones(n+1,bool); q[0]=0; q[np.unique(l[:36][s[:36]])]=0; return l,n,q
    lA,nA,qA=flo(A); fA=qA[lA]&(A==V); del lA
    for _ in range(3):
        l,n,q=flo(V); z=np.bincount(l.ravel(),minlength=n+1); gl=Nm(V).end(('glass','froglight','lantern'))|Nm(V).isin(['sea_lantern','glowstone']); hg=np.bincount(l[gl],minlength=n+1)>.25*z; o=np.bincount(l[fA],minlength=n+1)>.5*z; k=q&~hg&~o; m=k[l]; T('새로 뜬 것 걷음',int(m.sum()),collections.Counter(NM[V[m]].tolist()).most_common(8)); V[m]=AIR
        if not m.any(): break
    # 유리 장식: 반 넘게 남은 것은 되살림
    gA=NA.end('glass'); l,n=ND.label(gA,S26); N=Nm(V); wd=N.end(('_wood','_log','_planks')); z=np.bincount(l.ravel(),minlength=n+1); same=np.bincount(l[(A==V)],minlength=n+1); hit=np.bincount(l[wd&gA],minlength=n+1); same[0]=z[0]; part=np.nonzero((same<z)&(same>=.25*z))[0]; ob=ND.find_objects(l); res=mv=kp=0; rows=[]
    for i in part:
        s=ob[i-1]; m=l[s]==i; c=np.argwhere(m)+[q.start for q in s]; val=A[c[:,0],c[:,1],c[:,2]]
        if hit[i]==0: V[c[:,0],c[:,1],c[:,2]]=val; res+=1; continue
        cur=(V[c[:,0],c[:,1],c[:,2]]==val); d0=c[cur]; best=None
        cc=c.mean(0); out=np.array([0,cc[1]-(2862-O[2]),cc[2]-(1010-O[0])]); out/=max(np.linalg.norm(out),1)
        for t in range(1,40):
            for h in(0,3,-3,6):
                sh=np.rint(out*t).astype(int)+[h,0,0]; q=c+sh
                if (q<1).any() or (q>=np.array(V.shape)-1).any(): continue
                u=V[q[:,0],q[:,1],q[:,2]]; own=np.zeros(len(q),bool)
                free=(u==AIR)
                if free.mean()<.999:
                    set_={tuple(a) for a in d0}; own=np.array([tuple(a) in set_ for a in q]); 
                if (free|own).all():
                    # 둘레 1칸에 나무가 닿지 않게
                    best=q; break
            if best is not None: break
        if best is None: kp+=1; continue
        V[d0[:,0],d0[:,1],d0[:,2]]=AIR; V[best[:,0],best[:,1],best[:,2]]=val; mv+=1
    gone=np.nonzero((same<.25*z)&(z>20))[0]; T('유리 장식 되살림',res,'옮김',mv,'자리 없어 둠',kp,'거의 없어진 것(고목과 함께 줄어 옮겨 간 것)',len(gone))
    # 뿌리 밑 1~3칸 틈
    N=Nm(V); wd=N.end(('_wood','_log')); air=N.isin(['air','short_grass','fern','large_fern','tall_grass','leaf_litter','bush']); nw=wd&(V!=A); dk=I('dark_oak_wood'); f=0; sol=~N.isin(PLN+['water','air'])
    for dy in(1,2,3):
        c=nw[dy+1:].copy(); 
        for q in range(1,dy+1): c&=air[dy+1-q:H-q]
        c&=sol[:H-dy-1]&(np.arange(dy+1,H)[:,None,None]<48)
        for q in range(1,dy+1): V[dy+1-q:H-q][c]=dk
        f+=int(c.sum())*dy
    T('뿌리 밑 틈 메움',f)

    for x,y,z in [(1203,-7,2854)]: V[at(x,y,z)]=I('dirt')
    N=Nm(V); wa=N.isin(['water']); a_=V==AIR; n=0
    for ax,sg in((0,-1),(1,1),(1,-1),(2,1),(2,-1)):      # 물 밑·옆 새 빈칸
        m=np.roll(wa,sg,ax)&a_&(A!=V); 
        if ax==0: m[-1]=0
        V[m]=I('dirt'); n+=int(m.sum())
    T('물 밑·옆 빈칸 메움',n)
def orphan():
    N=Nm(V); fl=V==AIR; k=N.isin(['red_mushroom','brown_mushroom']); b=np.zeros(V.shape,bool); b[1:]=fl[:-1]|Nm(V).isin(PLN)[:-1]; m=k&b; vi=N.isin(['vine','glow_lichen']); 
    for y,z,x in np.argwhere(vi&(ND.binary_dilation(V!=A,iterations=2))):
        p=io.REG.props[V[y,z,x]]; ok=any(p.get(d)=='true' and full(int(V[y,z+a,x+b_])) or p.get(d)=='true' and io.REG.names[V[y,z+a,x+b_]].endswith('_leaves') for d,a,b_ in D4 if 0<=z+a<Z and 0<=x+b_<X) or p.get('up')=='true' and V[min(y+1,H-1),z,x]!=AIR or io.REG.names[V[min(y+1,H-1),z,x]]=='vine'
        if not ok: m[y,z,x]=1
    V[m]=AIR; return int(m.sum())
if w=='굴':
    ST=[(1104,72,1061)]; V[at(1104,72,1061)]=I('tuff'); PLK=I('spruce_planks'); N=Nm(V); d=N.end(('_door',))&N.prop('half','lower'); u=np.zeros_like(d); u[1:]=~solidmask(V)[:-1]; m=np.argwhere(d&u); 
    for y,z,x in m: V[y-1,z,x]=PLK
    T('문턱 메움',len(m)); 
    # 짝 없는 문: 위 반쪽을 되살리고 그 위층 판자는 비켜 감
    up=N.end(('_door',))&N.prop('half','upper'); f=0
    for y,z,x in np.argwhere(d):
        if not up[y+1,z,x]: p=dict(io.REG.props[V[y,z,x]]); p['half']='upper'; V[y+1,z,x]=io.REG.get(io.REG.names[V[y,z,x]],**p); f+=1; T('문 위 반쪽',(x+O[0],y+O[1],z+O[2]))
    # (1011 77 1041) 문 앞 디딤
    y,z,x=at(1011,77,1041); p=io.REG.props[V[y,z,x]]; dz,dx={'north':(1,0),'south':(-1,0),'west':(0,1),'east':(0,-1)}[p['facing']]
    for sg in(1,-1):
        for k in(1,2):
            for t in(-1,0,1):
                q=(y-1,z+dz*sg*k+dx*t,x+dx*sg*k+dz*t)
                if V[q]==AIR and (k==1 or t==0): V[q]=PLK
    # 온천: 턱 세 곳을 반블록으로 낮춤
    N=Nm(V); wa=np.zeros((Z,X),bool); k=74-O[1]; wa[1038-O[2]-3:1051-O[2]+3,1010-O[0]-3:1027-O[0]+3]=N.isin(['water'])[k,1038-O[2]-3:1051-O[2]+3,1010-O[0]-3:1027-O[0]+3]; rim=np.argwhere(ND.binary_dilation(wa)&~wa); got=[]
    for z,x in rim:
        if V[k+1,z,x]!=AIR and V[k+2,z,x]==AIR and V[k+3,z,x]==AIR and full(int(V[k,z,x])) and full(int(V[k+1,z,x])) and all(np.hypot(z-a,x-b)>8 for a,b in got):
            nb=[(z+a,x+b) for a,b in((0,1),(0,-1),(1,0),(-1,0)) if not wa[z+a,x+b]]
            if any(V[k+2,a,b]==AIR and V[k+1,a,b]!=AIR for a,b in nb): V[k+1,z,x]=AIR; got.append((z,x))
    T('온천 나오는 턱',[(int(x)+O[0],75,int(z)+O[2]) for z,x in got])
    # 밑 빈 자갈
    N=Nm(V); m=N.isin(['gravel','sand','red_sand'])&(V!=A); u=np.zeros_like(m); u[1:]=~solidmask(V)[:-1]; T('뜬 자갈',int((m&u).sum())); V[m&u]=I('tuff')
    # 뜬 조각
    s=solidmask(V); l,n=ND.label(s); z=np.bincount(l.ravel(),minlength=n+1); z[0]=0; q=(z>0)&(z<120); names=Nm(V).isin(['lantern','iron_chain','pointed_dripstone']); q&=np.bincount(l[names],minlength=n+1)<.9*np.maximum(z,1); m=q[l]; T('뜬 조각 걷음',int(m.sum()),collections.Counter(NM[V[m]].tolist()).most_common(9)); V[m]=AIR
if w=='새벽':
    c=np.zeros(V.shape,bool); [c.__setitem__(at(*p),True) for p in [(3154,91,3237),(3155,95,3206),(3155,95,3210),(3052,90,3227)]+[(3017,89,z) for z in range(3184,3191)]]; T('이음',connect(V,c))
else:
    T('고아 버섯·덩굴',orphan(),'받침',support(V,V!=V0 if (V!=V0).any() else V!=A))
    # 갇히는 자리: 검토자의 걷기 계산으로 찾아 메움
    sys.path.insert(0,'검토'); import 걷기 as K
    d0=np.load(f'검토/걷기_{w}_전.npz'); old=d0['F']&~d0['B']; b0=K.org(w); T('검토 상자',b0,old.shape,'내 상자',O,V.shape)
    for r_ in range(3):
        Gq,idx,st,h=K.graph(V); s=K.near(st,O,K.ST[w]); F,Bk=K.reach(Gq,idx,idx[s]); tr=F&~Bk; dy,dz,dx=[a-b for a,b in zip((O[1],O[2],O[0]),(b0[1],b0[2],b0[0]))]; o_=np.zeros_like(tr); 
        if (dy,dz,dx)==(0,0,0) and old.shape==tr.shape: o_=old
        new=tr&~o_&ND.binary_dilation(V!=A,iterations=2); T('선 자리',int(st.sum()),'닿음',int(F.sum()),'못 나옴 전',int(old.sum()),'지금',int(tr.sum()),'새로',int(new.sum()))
        if not new.any(): break
        l,n=ND.label(new,S26); lk=Bk&F; fil=0
        for i,sl in enumerate(ND.find_objects(l),1):
            b=tuple(slice(max(0,q.start-(1 if a else 0)),q.stop+(1 if a else 7)) for a,q in enumerate(sl)); m=l[b]==i; col=m.any(0); rd=ND.binary_dilation(col)&~col; k=np.argwhere(lk[b]&rd[None]); lo=np.argmax(m,0)
            if len(k)==0: continue
            ys=k[:,0]; base=lo[col].min(); ys=ys[ys>base]; 
            if len(ys)==0: continue
            R=int(ys.min())      # 가장 낮은 나갈 자리
            for a,c in np.argwhere(col):
                f0=lo[a,c]; bl=V[b][f0-1,a,c] if f0>0 else V[b][f0,a,c]; nmb=NM[bl]
                if nmb in('water','lava') or nmb.endswith('_door'): continue
                dist=min(abs(k[:,1]-a)+abs(k[:,2]-c)); tgt=max(f0,R-int(dist)+0) if w=='굴' else R
                if nmb in('magma_block','grass_block','lava') : bl=I('smooth_basalt') if w=='굴' else I('dirt')
                if not full(int(bl)): bl=I('tuff' if w=='굴' else 'dirt')
                for y in range(f0,tgt):
                    if V[b][y,a,c] in(AIR,) or NM[V[b][y,a,c]] in PLN: V[b][y,a,c]=bl; fil+=1
                if w=='고목' and tgt>f0 and NM[bl]=='dirt': V[b][tgt-1,a,c]=I('grass_block',snowy='false')
        T('구덩이 메움',fil)
    T('받침',support(V,V!=V0),'이음',connect(V,V!=V0))
if w=='고목':
    m=Nm(V).isin(['dirt','grass_block','podzol','rooted_dirt'])&(V!=A)&woodA&(yy>g[None]+3); V[m]=dk; T('뿌리 속 흙→나무',int(m.sum())); l,n=ND.label(new,S26); z=np.bincount(l.ravel())[1:]; T('남은 갇힘 덩이',n,[(int(c[2])+O[0],int(c[0])+O[1],int(c[1])+O[2],int(z[i])) for i in np.argsort(-z)[:6] for c in [np.argwhere(l==i+1)[0]]])
D=V!=V0; T('이번에 바뀐 칸',int(D.sum()))
if w=='굴':
    N=Nm(V); do=np.argwhere(N.end(('_door',))&N.prop('half','lower')); T('문',len(do),'닿음',sum(bool(F[y-1:y+2,z-1:z+2,x-1:x+2].any()) for y,z,x in do)); 
    for p in((1071,71,1075),(1049,73,1085),(1024,61,1127),(1092,60,1120)): T('투어 자리',p,'설 수 있음',bool(st[at(*p)]),'닿음',bool(F[at(*p)]))
if w=='고목':
    p=(993,-6,2918); T('투어 자리',p,bool(st[at(*p)]),bool(F[at(*p)])); N=Nm(V); so=N.isin(['dirt','grass_block','podzol','moss_block','rooted_dirt']); T('남은 흙기둥(>3)',int((((so&(V!=A)&(yy>g[None]+3)).any(0))&~big).sum()))
np.savez_compressed(f'고친_{w}.npz',v=np.unique(V,return_inverse=True)[1].reshape(V.shape).astype(np.uint16),keys=np.array([io.REG.keys[k] for k in np.unique(V)]),o=np.array(O)); B0=listing(f'28-0_고침_{w}',V,O); T('정본=넣은 판',bool((B0==V0).all()))
