"""검토A 공용: 목록 얹기, 자동 검사 (읽기만)"""
import os,sys
W=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(W); sys.path.insert(0,W)
from 도구 import *; import 그림도구; 그림도구.CAVE=True
def load(tag):
    d=np.load(tag+'.npz'); return d['c'],d['b'],d['a'],d['keys']
def box(tags,pad=12,ypad=12):
    C=np.concatenate([load(t)[0] for t in tags]); lo=C.min(0); hi=C.max(0)+1
    return (int(lo[0]-pad),int(hi[0]+pad),int(lo[2]-pad),int(hi[2]+pad),max(-64,int(lo[1]-ypad)),min(320,int(hi[1]+ypad)))
def put(V,O,tags,chk=True):
    N=V.copy()
    for t in tags:
        c,b,a,k=load(t); I=ids(k); x,y,z=c[:,0]-O[0],c[:,1]-O[1],c[:,2]-O[2]
        m=(x>=0)&(y>=0)&(z>=0)&(x<V.shape[2])&(y<V.shape[0])&(z<V.shape[1])
        cur=V[y[m],z[m],x[m]]; w=int((cur==I[a[m]]).sum()); d=int(((cur!=I[b[m]])&(cur!=I[a[m]])).sum()); print(t,'칸',len(c),'상자 안',int(m.sum()),'이미 쓰임',w,'둘 다 아님',d)
        V[y[m],z[m],x[m]]=I[b[m]]   # 이미 세계에 쓰였어도 '전' 모습으로 되돌려 비교
        N[y[m],z[m],x[m]]=I[a[m]]
    return N
def get(tags,pad=12,ypad=12,b=None):
    b=b or box(tags,pad,ypad); V=rdw(*b); O=(b[0],b[4],b[2]); N=put(V,O,tags); return V,N,O,b
def cnt(V,N,n=25):
    ch=V!=N; import collections as c
    print('  없앤 것',c.Counter(names(V)[ch]).most_common(n)); print('  놓은 것',c.Counter(names(N)[ch]).most_common(n))
FALL=('sand','red_sand','gravel','suspicious_sand','suspicious_gravel','anvil','dragon_egg')
def fall(n): return n in FALL or n.endswith('_concrete_powder')
def P(O,p): return (int(p[2]+O[0]),int(p[0]+O[1]),int(p[1]+O[2]))
def check(V,N,O,show=12):
    """뜬 덩이(26이웃), 물·용암 샘, 떨어질 모래, 받침 없는 식물"""
    ch=V!=N; nn=names(N); nv=names(V); air=TT['air'][N]; H,Z,X=N.shape
    def flo(A):
        s=~TT['air'][A]&~TT['fluid'][A]; l,k=ND.label(s,np.ones((3,3,3))); on=np.zeros(k+1,bool)
        for f in (l[0],l[:,0],l[:,-1],l[:,:,0],l[:,:,-1]): on[np.unique(f)]=1
        on[0]=1; return ~on[l]&s,l
    f1,l1=flo(N); f0,_=flo(V); new=f1&(ch|ND.binary_dilation(ch,iterations=2)); 
    ii=np.unique(l1[new]); print(' 뜬 덩이(목록 둘레)',len(ii),'이전 뜬 칸',int(f0.sum()),'이후',int(f1.sum()))
    r=[]
    for i in ii:
        q=np.argwhere(l1==i); r.append((len(q),int(ch[tuple(q.T)].sum()),int(f0[tuple(q.T)].sum()),P(O,q[0]),sorted(set(nn[tuple(q.T)]))[:4]))
    r.sort(reverse=True); [print('   크기%d 새칸%d 전에도뜸%d %s %s'%t) for t in r[:show]]
    fl=TT['fluid'][N]; wl=np.isin(nn,['water','lava']); 
    src=wl; newf=src&(ch|ND.binary_dilation(ch,np.ones((3,3,3))))
    leak=np.zeros_like(ch); lv=np.array(['level=' in k and 'level=0' not in k for k in io.REG.keys]+[False])[N]
    pl=TT['plant'][N]&~fl
    op=air|pl
    for a,b in((np.s_[1:],np.s_[:-1]),):
        q=np.zeros_like(ch); q[1:]=op[:-1]; leak|=q&newf
        q[:]=0; q[:,1:]=op[:,:-1]; leak|=q&newf; q[:]=0; q[:,:-1]=op[:,1:]; leak|=q&newf
        q[:]=0; q[:,:,1:]=op[:,:,:-1]; leak|=q&newf; q[:]=0; q[:,:,:-1]=op[:,:,1:]; leak|=q&newf
    old=np.zeros_like(ch); o0=TT['air'][V]|(TT['plant'][V]&~TT['fluid'][V]); w0=np.isin(nv,['water','lava'])
    for ax,s in((0,1),(1,1),(1,-1),(2,1),(2,-1)): old|=np.roll(o0,s,ax)&w0
    L=leak&~old; g=np.argwhere(L); print(' 새로 샐 물·용암 칸',len(g),'(흐름칸 제외 원천만',int((L&~lv).sum()),') 전부터 새던',int((leak&old).sum()))
    if len(g):
        l,k=ND.label(ND.binary_dilation(L,iterations=2)); 
        for i,s in enumerate(ND.find_objects(l)[:show*2]):
            q=np.argwhere((l[s]==i+1)&L[s])
            if len(q): p=q[0]+[t.start for t in s]; print('    샘',len(q),nn[tuple(p)],io.REG.keys[N[tuple(p)]][-30:],P(O,p))
    F=np.array([fall(n) for n in io.REG.names]+[False])[N]; q=F.copy(); q[1:]&=(air|pl|fl)[:-1]; q[0]=0; F0=np.array([fall(n) for n in io.REG.names]+[False])[V]; q0=F0.copy(); q0[1:]&=(TT['air'][V]|TT['plant'][V]|TT['fluid'][V])[:-1]
    q&=~q0; g=np.argwhere(q); print(' 떨어질 모래·자갈 새로',len(g),[(P(O,p),nn[tuple(p)]) for p in g[:show]])
    p_=TT['plant'][N]&~fl&~air; q=p_.copy(); q[1:]&=(air|fl)[:-1]; hang=np.array([('vine' in n or n in('glow_lichen','hanging_roots','spore_blossom','pale_hanging_moss','sculk_vein','cave_vines','cave_vines_plant','mangrove_propagule')) for n in io.REG.names]+[False])[N]; q&=~hang
    p0=TT['plant'][V]&~TT['fluid'][V]&~TT['air'][V]; q0=p0.copy(); q0[1:]&=(TT['air'][V]|TT['fluid'][V])[:-1]; q&=~q0; g=np.argwhere(q); print(' 받침 없는 식물 새로',len(g),[(P(O,p),nn[tuple(p)]) for p in g[:show]])
    # 덩굴: 매달릴 이웃 없음
    vi=np.array([n in('vine','glow_lichen') for n in io.REG.names]+[False])[N]; sol=~air&~fl&~pl; bad=[]
    for p in np.argwhere(vi&(ch|ND.binary_dilation(ch,np.ones((3,3,3))))):
        y,z,x=p
        if 0<y<H-1 and 0<z<Z-1 and 0<x<X-1:
            pr=io.REG.props[int(N[y,z,x])]; ok=False
            for d,(dy,dz,dx) in dict(north=(0,-1,0),south=(0,1,0),west=(0,0,-1),east=(0,0,1),up=(1,0,0),down=(-1,0,0)).items():
                if pr.get(d)=='true' and (sol[y+dy,z+dz,x+dx]): ok=True
            if not ok and nn[y+1,z,x]=='vine': ok=True
            if not ok: bad.append((P(O,p),nn[y,z,x]))
    print(' 붙을 곳 없는 덩굴',len(bad),bad[:show])
    birch=np.array(['birch' in n for n in io.REG.names]+[False])[N]&ch; print(' 자작 쓰임',int(birch.sum()))
    return ch
