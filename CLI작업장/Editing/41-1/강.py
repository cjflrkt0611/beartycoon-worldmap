"""41-1 큰 강과 남쪽 못(상자 가), 동쪽 못(상자 나)을 블록으로. 정본은 읽기만. 쓰기 목록 합_강과못.npz"""
from 공 import *
F=np.load('_평면.npz'); X0,Z0=2400,2500; BOX={'가':(2600,3270,2880,3830,-34,142),'나':(3596,3716,3180,3280,60,142)}
def S(n,**p): return io.REG.get(n,**p)
def nz(sh,s,seed): a=ND.gaussian_filter(np.random.default_rng(seed).standard_normal(sh),s); return a/a.std()
def load(t):
    f=f'_V{t}.npy'; B=BOX[t]
    if not os.path.exists(f): V=rdw(*B); assert V.min()>=0 and V.max()<65535; np.save(f,V.astype(np.uint16)); json.dump(io.REG.keys,open(f'_V{t}_이름.json','w')); return V.astype(np.uint16)
    for k in json.load(open(f'_V{t}_이름.json')): io.REG.get(k.split('[')[0].split(':')[-1],**(dict(q.split('=') for q in k[:-1].split('[')[1].split(',')) if '[' in k else {}))
    return np.load(f)
def reg(t):   # 저장한 번호와 지금 번호가 같은지
    k=json.load(open(f'_V{t}_이름.json')); return [io.REG.get(q.split('[')[0].split(':')[-1],**(dict(a.split('=') for a in q[:-1].split('[')[1].split(',')) if '[' in q else {})) for q in k]
def build(t):
    B=BOX[t]; V=load(t); m=np.array(reg(t)); V=m[V].astype(np.uint16) if not (m==np.arange(len(m))).all() else V; O=(B[0],B[4],B[2]); H,Z,X=V.shape; w=np.s_[B[2]-Z0:B[3]-Z0,B[0]-X0:B[1]-X0]; q={k:F[k][w] for k in('g','G','wat','LV','dep','ch','ford','inn','Do','Din','lip','isl','upz','lipr')}
    N=V.copy(); y=np.arange(H); z,x=np.nonzero(q['ch']); A=V[:,z,x]; R=A.copy(); g,G,wt,LV,dep=[q[k][z,x]-(O[1] if k in('g','G','LV') else 0) for k in('g','G','wat','LV','dep')]; wt=q['wat'][z,x]; sh=(Z,X)
    lower=np.where(q['wat'],q['LV'],9999); mn=ND.minimum_filter(lower,3); stp=q['wat']&(mn<q['LV']); dep=np.where(stp[z,x],1,dep)
    T={k:TT[k][A] for k in('air','plant','tree','fluid')}; fen=np.char.endswith(np.array(io.REG.names+['?']).astype(str),'_fence')[A]; T['tree']|=fen&(y[:,None]>g); sol=~(T['air']|T['plant']|T['tree']|T['fluid']); Y=y[:,None]
    top=np.where(wt,LV,G); bed=LV-dep; STONE,AND,TUF,DIRT,GRASS,GRAV,CLAY,SAND,WATER=[S(n) for n in('stone','andesite','tuff','dirt')]+[S('grass_block',snowy='false')]+[S('gravel'),S('clay'),S('sand'),S('water',level='0')]
    R[(Y>top)&~T['tree']&(Y<=np.maximum(g,top)+4)]=AIR; R[wt&(Y<=LV)&(Y>bed)]=WATER
    rk=nz(sh,3.5,31)[z,x]+.5*np.sin((Y+nz(sh,9,32)[z,x]*3)/3.1); rock=np.where(rk>1.25,AND,np.where(rk<-1.45,TUF,STONE)).astype(np.uint16)
    k1=nz(sh,6,33)[z,x]; bm=np.where((k1>1.35)&(dep>=3),CLAY,GRAV); e=wt&(Y==bed); R[e]=np.broadcast_to(bm,R.shape)[e]; e=wt&(Y<bed)&(Y>=np.minimum(bed-4,g-1))&~sol; R[e]=rock[e]; e=wt&(Y==bed-1); R[e]=np.where(sol,np.where(np.isin(A,[GRAV,SAND]),STONE,A),rock)[e]
    GF=np.where(q['ch']&~q['wat'],q['G'],q['g']).astype(float); GF=np.where(q['wat'],q['LV'],GF); gy,gx=np.gradient(ND.gaussian_filter(GF,.8)); sp=np.hypot(gx,gy); LR=q['lipr'][z,x]; steep=((sp+.15*nz(sh,2,34))>1.05)[z,x]&~wt|LR
    bar=((q['inn']>.38)&(q['Do']<1.5+4.5*q['inn']+1.2*nz(sh,3,35))&(nz(sh,9,36)>-.5)&(GF<=q['LV']+1))[z,x]&~wt
    chg=~wt; e=chg&(Y<=G)&(Y>G-4); cov=np.where(Y==G,GRASS,DIRT); cov=np.where(steep,rock,np.where(bar&(Y>=G-1),GRAV,cov)); R[e]=cov[e]; e=chg&(Y<=G-4)&(Y>np.minimum(g,G)-6)&~sol; R[e]=rock[e]; e=chg&(Y<=G-4)&(Y>g-1); R[e]=STONE
    lp=q['lip'][z,x]; fz=(z+O[2]>=3562)&(x+O[0]<2800)&q['upz'][z,x]&(wt|LR); bed=np.where(LR,G,bed); e=fz&(Y<bed)&(Y>4-O[1])&~sol; R[e]=rock[e]; e=fz&(Y<=bed)&(Y>4-O[1]); R[e]=rock[e]
    N[:,z,x]=R
    # 나무 손질은 칸을 나눠
    c=(N!=V).any(0); yl=max(0,(55 if t=='나' else -34)-O[1])
    lo=np.zeros_like(c)
    for a in range(0,Z,128):
        for b in range(0,X,128):
            if not c[a:a+128,b:b+128].any(): continue
            s=np.s_[yl:,max(0,a-24):a+152,max(0,b-24):b+152]; n=treefix(N[s].astype(np.int32),V[s].astype(np.int32),c[s[1:]],O); N[s]=n
    nmA=np.array(io.REG.names+['?']).astype(str); fe=np.char.endswith(nmA,'_fence'); near=ND.binary_dilation(c,iterations=8)
    fc=np.argwhere(fe[N]&near[None]&fe[V]); tr=TT['tree']; k=0
    for _ in range(4):
        d=[p for p in fc if fe[N[tuple(p)]] and not tr[N[p[0]-1:p[0]+2,p[1]-1:p[1]+2,p[2]-1:p[2]+2]].any() and not (~(TT['air']|TT['plant']|TT['fluid'])[N[p[0]-1,p[1],p[2]]] and not fe[N[p[0]-1,p[1],p[2]]])]
        for p in d: N[tuple(p)]=AIR; k+=1
        if not d: break
    print(t,'뜬 나무 울타리 걷음',k)
    def fl(A): l,k=ND.label(~(TT['air']|TT['plant']|TT['fluid'])[A],np.ones((3,3,3))); n=np.bincount(l.ravel(),minlength=k+1); e=np.unique(np.r_[l[0].ravel(),l[:,0].ravel(),l[:,-1].ravel(),l[:,:,0].ravel(),l[:,:,-1].ravel()]); n[e]=0; n[0]=0; return n[l]>0
    a=fl(N)&~fl(V); print(t,'뜬 잎 걷음',int(a.sum()),collections.Counter(nmA[N[a]].tolist()).most_common(3)); assert (TT['tree']|fe)[N[a]].all(); N[a]=AIR; del a
    return V,N,O,q,GF
def gone(V,N):   # 없어진 나무 수(땅에 닿은 줄기 밑동 덩이)
    nm=np.array(io.REG.names+['?']).astype(str); lg=np.array([k.endswith(('_log','_wood')) for k in nm]); r=[]
    for A in(V,N): L=lg[A]; so=~(TT['air']|TT['plant']|TT['fluid']|TT['tree'])[A]; on=np.zeros_like(L); on[1:]=L[1:]&so[:-1]; r.append(ND.label(on.any(0),np.ones((3,3)))[1])
    return r
if __name__=='__main__':
    t0=time.time(); V,N,O,q,GF=build('가'); print('가',V.shape,'바뀐 칸',int((N!=V).sum()),'나무',gone(V,N),round(time.time()-t0)); np.save('_N0가.npy',N); json.dump(io.REG.keys,open('_N0가_이름.json','w'))
    topmap(N[:,40:950:1,0:650],(O[0],O[1],O[2]+40),'블록_강.png',2,100)
