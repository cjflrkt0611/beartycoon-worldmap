"""42-0 검사: 검사.py <자리> — 물샘·뜬 것·지은 것·사람·땅속·곧은 물가·올라서기·걷기·낚시"""
from 물 import *
k=sys.argv[1]; c=자리.S[k]; B=c['box']; O=(B[0],B[4],B[2]); K=json.load(open(f'_이름{k}.json')); M=np.array([io.REG.get(q.split('[')[0].split(':')[-1],**(dict(a.split('=') for a in q[:-1].split('[')[1].split(',')) if '[' in q else {})) for q in K])
V=M[np.load(f'_V{k}.npy')]; N=M[np.load(f'_N{k}.npy')]; F=np.load(f'_면{k}.npz'); nm=NM(); ky=np.array(list(io.REG.keys)+['?']).astype(str); pad=lambda a:np.append(a,False)[:len(nm)] if len(a)<len(nm) else a
airT,plT,trT,flT=[pad(TT[q]) for q in('air','plant','tree','fluid')]; wT=np.isin(nm,['water','seagrass','tall_seagrass']); srcT=np.array([q.endswith('water[level=0]') or 'seagrass' in q for q in ky]); fence=np.char.endswith(nm,'_fence'); tree=trT|fence; solT=~(airT|plT|trT|flT|fence)
ch=N!=V; c2=ch.any(0); near=ND.binary_dilation(ch); H,Z,X=N.shape; out=[f'== {k} {c["name"]} 바뀐 칸 {int(ch.sum())} 가장자리 닿음 {bool(c2[[0,-1]].any() or c2[:,[0,-1]].any() or ch[[0,-1]].any())}']; P_=lambda *a:out.append(' '.join(map(str,a)))
src=srcT[N]; pas=(airT|plT)[N]&~wT[N]; lk=np.zeros_like(src); lk[1:]|=src[1:]&pas[:-1]
for ax,s in((1,1),(1,-1),(2,1),(2,-1)): lk|=src&np.roll(pas,s,ax)
p=np.argwhere(lk&near); P_('옆·밑 빈 고인 물',len(p),[(int(x)+O[0],int(y)+O[1],int(z)+O[2]) for y,z,x in p[:4]])
g=np.isin(nm,['gravel','sand'])[N]; P_('밑 빈 자갈',int((g[1:]&~solT[N[:-1]]&near[1:]).sum()))
def floating(A): m=~(airT|plT|flT)[A]; l,n=ND.label(m,np.ones((3,3,3))); n=np.bincount(l.ravel(),minlength=n+1); e=np.unique(np.r_[l[0].ravel(),l[:,0].ravel(),l[:,-1].ravel(),l[:,:,0].ravel(),l[:,:,-1].ravel()]); n[e]=0; n[0]=0; return l,n
l1,n1=floating(N); l0,n0=floating(V); o=ND.find_objects(l1); new=[]
for a in np.nonzero(n1)[0]:
    s=o[a-1]; m=l1[s]==a
    if (ch[s]&m).any() or n0[np.unique(l0[s][m])].sum()==0: new.append((int(n1[a]),s[2].start+O[0],s[0].start+O[1],s[1].start+O[2],collections.Counter(nm[N[s][m]].tolist()).most_common(1)))
P_('새로 뜬 덩이',len(new),sorted(new,reverse=True)[:5],'원래',int((n0>0).sum()))
lgT=np.array([a.endswith(('_log','_wood')) for a in nm]); l,n=ND.label(tree[N],np.ones((3,3,3))); hl=np.zeros(n+1,bool); hl[np.unique(l[lgT[N]])]=1; l2,n2_=ND.label(tree[V],np.ones((3,3,3))); hl2=np.zeros(n2_+1,bool); hl2[np.unique(l2[lgT[V]])]=1; tc=np.unique(l[tree[N]&near]); P_('줄기 없는 잎 덩이',[(int((l==a).sum())) for a in tc if a and not hl[a] and not (tree[V]&(l==a)&~hl2[l2]).any()][:8])
dig=ch&(pas|wT[N]); gr=F['g']-O[1]; yy=np.arange(H)[:,None,None]; cave=(airT|flT)[V]&(yy<gr[None]-3); p=np.argwhere(ND.binary_dilation(dig)&cave&~ch); P_('뚫린 땅속 빈 곳',len(p),[(int(x)+O[0],int(y)+O[1],int(z)+O[2]) for y,z,x in p[:5]])
d=ND.distance_transform_edt(~c2); J=jpos(*B[:4]); P_('사람 등까지',sorted((round(float(d[int(z)-O[2],int(x)-O[0]]),1),float(x),float(z)) for x,z in J if O[0]<=x<O[0]+X and O[2]<=z<O[2]+Z)[:4])
wm=F['wat']; e=[]; LV=F['LV']-O[1]
for ax in(0,1):
    for s in(1,-1):
        a=wm&~np.roll(wm,s,ax); a=a if ax==0 else a.T
        for li in range(a.shape[0]):
            q=0
            for j,v in enumerate(a[li]):
                q=q+1 if v else 0
                if q: e.append((q,(j+O[0],li+O[2]) if ax==0 else (li+O[0],j+O[2])))
P_('가장 긴 곧은 물가',sorted(e,reverse=True)[:3])
# 걷기: 41-1 검토의 걷기 계산을 그대로 씀
import importlib.util; A=sys.argv; sys.argv=['x']; sys.path.insert(0,'../41-1/검토')
half=np.array(['_slab' in q and 'type=bottom' in q for q in ky]); lan=nm=='lantern'; emp=(airT|plT|wT|np.isin(nm,['snow','ladder','vine'])|np.char.endswith(nm,'carpet'))&~fence; full=~emp&~half&~fence
def walk(A,start):
    n=emp[A]; h=half[A]; up=np.zeros_like(n); up[:-1]=n[1:]; bl=np.zeros_like(n); bl[1:]=full[A][:-1]; st=((n&bl)|h)&up; sw=wT[A]&up; ok=st|sw; seen=np.zeros_like(ok); fr=np.zeros_like(ok); fr[start]=1; seen|=fr
    for _ in range(4000):
        b=np.zeros_like(fr)
        for a_,s in((1,1),(1,-1),(2,1),(2,-1)):
            r=np.roll(fr,s,a_); b|=r; b[1:]|=r[:-1]; b[:-1]|=r[1:]; b[:-2]|=r[2:]; b[:-3]|=r[3:]
        b[1:]|=fr[:-1]; b[:-1]|=fr[1:]; fr=b&ok&~seen
        if not fr.any(): break
        seen|=fr
    return seen,st,sw
g1=np.where(F['allw'],-1,F['G']-O[1]); zc,xc=np.nonzero(c2&(g1>0)); i=len(zc)//2
n=emp[N]; up=np.zeros_like(n); up[:-1]=n[1:]; bl=np.zeros_like(n); bl[1:]=full[N][:-1]; st0=n&bl&up; cs=[(int(g1[z,x])+1,z,x) for z,x in zip(zc,xc) if st0[int(g1[z,x])+1,z,x]]; Bs=ND.find_objects(ND.binary_dilation(c2,iterations=12).astype(int))[0]; w=np.s_[:,Bs[0].start:Bs[0].stop,Bs[1].start:Bs[1].stop]; s0=cs[len(cs)//2]; seen,st,sw=walk(N[w],(s0[0],s0[1]-Bs[0].start,s0[2]-Bs[1].start))
tr=sw&~seen; P_('닿지 못한 물 칸',int(tr.sum())); bad=st&near[w]&~seen&(np.arange(H)[:,None,None]>=F['G'][w[1:]][None]-O[1]-1); bad&=~ND.binary_dilation(tree[N[w]],iterations=1); l,n=ND.label(bad,np.ones((3,3,3))); P_('걸어 닿지 못한 땅',sorted([(int((l[s]==i+1).sum()),s[2].start+Bs[1].start+O[0],s[0].start+O[1],s[1].start+Bs[0].start+O[2]) for i,s in enumerate(ND.find_objects(l))],reverse=True)[:5])
top=F['LV']-O[1]; tp=N[np.clip(top,0,H-1),np.arange(Z)[:,None],np.arange(X)]; tw=wm&srcT[tp]; a=np.zeros((Z,X),bool)
for L_ in np.unique(top[wm]): a|=tw&(top==L_)&srcT[N[L_-1]]&airT[N[L_+1]]&airT[N[L_+2]]
f=ND.minimum_filter(a.astype(np.uint8),5)>0; zz,xx=np.mgrid[:Z,:X]
for x,y,z in F['PI']:
    if x==0: continue
    q=(int(y)-O[1],int(z)-O[2],int(x)-O[0]); r=(slice(max(0,q[0]-2),q[0]+2),q[1]-Bs[0].start,q[2]-Bs[1].start); P_('낚시 자리',(int(x),int(y),int(z)),'설 수 있음·걸어 닿음',bool((st[r]&seen[r]).any()),'트인 물 5×5까지',round(float(np.hypot(zz-q[1],xx-q[2])[f].min()),1),'12칸 안',int((f&(np.hypot(zz-q[1],xx-q[2])<12)).sum()))
P_('트인 물',int(f.sum()),'물 표면',int(wm.sum())); b=(ch&~natural()[V])&~np.char.endswith(nm,'_fence')[V]; P_('지은 재질이 바뀐 칸',int(b.sum()),collections.Counter(nm[V[b]].tolist()).most_common(4),sorted({(int(x)+O[0],int(z)+O[2]) for y,z,x in np.argwhere(b)})[:8]); print('\n'.join(out))
