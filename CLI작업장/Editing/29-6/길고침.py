"""29-6 고침2 ③: 진입로 셋 손질(지금 정본 기준). 길고침.py <골목|골짜기|비탈> → 고침2_길_<이름>.npz"""
from 공용 import *; from scipy.spatial import cKDTree; n=sys.argv[1]
z_=np.load(f'../29-1/길_{n}.npz'); o=z_['o']; L_=np.load(f'../29-1/_줄_{n}.npz'); cs,y,path=L_['cs'].astype(float),L_['y'].astype(float),L_['path']>0; Z,X=path.shape; b=(int(o[0]),int(o[0])+X,int(o[2]),int(o[2])+Z,-30,92); V=C.load_box(AR,*b); A=V.copy(); O=(b[0],b[4],b[2]); B=Bd(V[:1,:1,:1],O); B.V=V; I=B.id; H=V.shape[0]; r=np.random.default_rng(2965); NN=lambda v:io.REG.names[v]
pas=lambda v:bool(K.tabs()['pas'][v]); solid=lambda k,i,j:not pas(V[k,i,j]); TT=['terracotta','orange_terracotta','brown_terracotta','red_terracotta']
def gtop(i,j,k0,up=2,dn=8):      # 걷는 바닥(통짜) 높이
    for k in range(k0+up,k0-dn,-1):
        if solid(k,i,j) and not solid(k+1,i,j) and not solid(k+2,i,j): return k
    return None
MAT={'골목':['smooth_sandstone','cut_sandstone','sandstone','mud_bricks'],'골짜기':['terracotta','packed_mud','terracotta','red_sand'],'비탈':['terracotta','packed_mud','terracotta','red_sand']}[n]; SL=['smooth_sandstone_slab','mud_brick_slab'] if n=='골목' else ['mud_brick_slab']*2
def relevel(s0,s1,w,cap=.42):
    """가운데 줄을 따라 높이를 고르게(한 칸에 0.42까지) 하고 폭 w로 다시 깖"""
    i0,i1=max(0,s0),min(len(cs),s1); yy=y[i0:i1].copy(); st=np.r_[0,np.hypot(*np.diff(cs[i0:i1],axis=0).T)]; t=np.cumsum(st)
    lin=np.interp(t,[0,t[-1]],[yy[0],yy[-1]]); 
    for _ in range(4000):
        g=np.diff(yy)/np.maximum(st[1:],1e-6); e=np.abs(g)>cap
        if not e.any(): break
        yy[1:-1]=yy[1:-1]*.5+.25*(yy[:-2]+yy[2:])
    q=cs[i0:i1]-[O[0],O[2]]; zz,xx=np.mgrid[0:Z,0:X]; D,ix=cKDTree(q).query(np.stack([xx,zz],-1).reshape(-1,2)); D=D.reshape(Z,X); yv=yy[ix].reshape(Z,X); end=(ix.reshape(Z,X)==0)|(ix.reshape(Z,X)==len(q)-1); m=(D<w)&~end; c=0; n5=ND.gaussian_filter(r.standard_normal((Z,X)),2.2); n5/=n5.std()
    for i,j in np.argwhere(m):
        v=np.floor(yv[i,j]*2)/2; k=int(np.floor(v))-O[1]; 
        for q_ in range(k+1,k+5): V[q_,i,j]=AIR
        V[k,i,j]=I(MAT[int(np.clip(n5[i,j]*.8+1.4,0,3))]); 
        if v-np.floor(v)>=.5: V[k+1,i,j]=I(SL[0] if n5[i,j]<.6 else SL[1]); 
        q_=k-1
        while q_>0 and (V[q_,i,j]==AIR or pas(V[q_,i,j])): V[q_,i,j]=I(TT[int(r.integers(2))]); q_-=1; c+=1
    # 새 벽에서 길 위로 튀어나온 것·한 칸 벽 정리
    return m,yv,float(np.abs(np.diff(yy)/np.maximum(st[1:],1e-6)).max()),c
def lampcells(num,seed):
    """길가 등: 길 밖 1~2칸, 길과 높이가 비슷한 단단한 자리, 굽이 쪽 먼저, 간격은 고르지 않게"""
    q=np.random.default_rng(seed); nn=0; at=[]; S=np.r_[0,np.cumsum(np.hypot(*np.diff(cs,axis=0).T))]; want=np.linspace(6,S[-1]-8,num)+q.uniform(-9,9,num); pt=path if n!='비탈' else path|PM
    for s in want:
        ok=False
        for ds in(0,2,-2,4,-4,6,-6,9,-9,12,-12):
            i=int(np.searchsorted(S,s+ds)); 
            if not(4<i<len(cs)-5): continue
            d=cs[i+3]-cs[i-3]; d/=np.linalg.norm(d)+1e-9
            for sd in q.permutation([1,-1]):
                for e in(2.6,3.2,3.8,4.6,5.4):
                    x,z=cs[i]+np.array([-d[1],d[0]])*sd*e; a,c=int(z)-O[2],int(x)-O[0]
                    if not(2<a<Z-3 and 2<c<X-3) or pt[a,c]: continue
                    k=gtop(a,c,int(np.floor(y[i]))-O[1],2,3)
                    if k is None or any(solid(k+t,a,c) for t in(1,2,3,4)) or any(np.hypot(a-u,c-v)<13 for u,v in at): continue
                    if NN(V[k,a,c]) in('red_sand','sand'): V[k,a,c]=I('terracotta')
                    V[k+1,a,c]=I('red_sandstone'); V[k+2,a,c]=I('red_sandstone_wall',up='true'); V[k+3,a,c]=I('lantern',hanging='false'); at.append((a,c)); ok=True; break
                if ok: break
            if ok: break
    return [(c+O[0],a+O[2]) for a,c in at]
PM=np.zeros((Z,X),bool)
if n=='비탈':
    PM,yv,sl,f=relevel(0,len(cs),2.15); print('다시 깐 칸',int(PM.sum()),'가장 가파름',round(sl,2),'메움',f)
    # 들머리: 서쪽 바깥(x4400쯤 발 -7)에서 길 첫머리(-9)까지 3칸 폭으로 낮춰 이음
    X0,X1=4400,4413; ys,ye=None,None; k0=gtop(2863-O[2],X0-O[0],-9-O[1],4,6); y0_=k0+O[1]; i=int(np.argmin(np.hypot(cs[:,0]-4413.5,cs[:,1]-2861.5))); y1_=float(y[i]); print('바깥 바닥',y0_,'길 바닥',y1_)
    for x in range(X0,X1+2):
        t=(x-X0)/(X1-X0); v=np.floor((y0_+(y1_-y0_)*min(t,1))*2)/2; k=int(np.floor(v))-O[1]; w=1.9+.5*np.sin(x*1.3); zc=2863.2+.8*np.sin(x*.45)
        for z in range(2858,2869):
            e=abs(z+.5-zc-.5); i_,j_=z-O[2],x-O[0]
            if e<w:
                V[k+1:k+6,i_,j_]=AIR; V[k,i_,j_]=I(MAT[int(r.integers(3))]); 
                if v%1>=.5: V[k+1,i_,j_]=I('mud_brick_slab')
                q=k-1
                while pas(V[q,i_,j_]): V[q,i_,j_]=I('terracotta'); q-=1
            elif e<w+4:      # 옆은 한 칸씩 비스듬히
                lim=k+1+int((e-w)*1.3+r.random()*.8); 
                for q in range(lim+1,k+9):
                    if V[q,i_,j_]!=AIR: V[q,i_,j_]=AIR
                if solid(lim,i_,j_) and NN(V[lim,i_,j_]) in('sand','red_sand'): V[lim,i_,j_]=I('terracotta')
    print('등',lampcells(7,5))
if n=='골짜기':
    print('등',lampcells(8,6)); N=np.array(io.REG.names+['?']).astype(str)
    # 꼭대기 흰·붉은 단을 덮고, 들머리 끝은 모래와 섞음
    tx,tz=4347-O[0],3833-O[2]; w1=ND.gaussian_filter(r.standard_normal((Z,X)),2.5); w1/=w1.std(); c=0
    for i in range(tz-16,tz+17):
        for j in range(tx-16,tx+17):
            if not(0<=i<Z and 0<=j<X) or np.hypot(i-tz,j-tx)>13+2*w1[i,j]: continue
            for k in range(54-O[1],64-O[1]):
                if NN(V[k,i,j]) in('white_terracotta','red_terracotta','light_gray_terracotta','pink_terracotta') : V[k,i,j]=I('orange_terracotta' if pas(V[k+1,i,j])==False or w1[i,j]>-.2 else 'red_sand'); c+=1
    e=0
    for i in range(3778-14-O[2],3778+14-O[2]):
        for j in range(4462-20-O[0],4462+16-O[0]):
            if not(0<=i<Z and 0<=j<X): continue
            k=gtop(i,j,-11-O[1],2,3); 
            if k is None: continue
            x=j+O[0]; pr=np.clip((x-4446+3*w1[i,j])/14,0,1); nm=NN(V[k,i,j])
            if nm in('terracotta','packed_mud','orange_terracotta','brown_terracotta','coarse_dirt','red_sand') and path[max(0,i-1):i+2,max(0,j-1):j+2].any() and r.random()<pr**.7: V[k,i,j]=I('sand' if solid(k-1,i,j) else 'sandstone'); e+=1
    for i in range(Z):
        for j in range(4456-O[0],X):
            for k in range(-13-O[1],-7-O[1]):
                if NN(V[k,i,j]).endswith('mud_brick_slab') and path[i,j] and r.random()<np.clip((j+O[0]-4455)/5,0,1): V[k,i,j]=AIR; V[k-1,i,j]=I('sand') if solid(k-2,i,j) else V[k-1,i,j]
    print('꼭대기 덮음',c,'들머리 섞음',e)
if n=='골목':
    LP=[(5244,-2,3015),(5252,1,3016),(5261,4,3018),(5270,34,3010),(5281,11,3029)]; 
    for x,yy,z in LP:
        for k in range(yy-1-O[1],yy+3-O[1]):
            if NN(V[k,z-O[2],x-O[0]]) in('lantern','mud_brick_wall'): V[k,z-O[2],x-O[0]]=AIR
    G=np.full((Z,X),-99)
    for i,j in np.argwhere(ND.binary_dilation(path,iterations=4)):
        e=np.hypot(cs[:,0]-O[0]-j,cs[:,1]-O[2]-i); k=gtop(i,j,int(y[int(e.argmin())])-O[1],3,14); G[i,j]=-99 if k is None else k
    pts=[(5240,-2,3016),(5281,12,3030),(5300,17,3042),(5308,18,3044),(5269,35,3009),(5263,37,3004)]; w=0; new=[]
    for x,yy,z in pts:
        for i in range(z-O[2]-6,z-O[2]+7):
            for j in range(x-O[0]-6,x-O[0]+7):
                if not path[i,j] or G[i,j]<0 or abs(G[i,j]+O[1]+1-yy)>5: continue
                for a,c in((0,1),(0,-1),(1,0),(-1,0)):
                    p,q=i+a,j+c
                    if path[p,q]: continue
                    if any(solid(k,p,q) for k in range(G[i,j]+1,G[i,j]+3)): continue
                    dn=0
                    while dn<9 and not solid(G[i,j]-dn,p,q): dn+=1
                    if dn>=3: new.append((p,q,G[i,j]))
    D={}; [D.__setitem__((p,q),max(k,D.get((p,q),-9))) for p,q,k in new]
    for (p,q),k in D.items():
        u=(p*7+q*3)%11
        V[k,p,q]=I('mud_bricks'); V[k-1,p,q]=I('packed_mud') if not solid(k-1,p,q) else V[k-1,p,q]; V[k-2,p,q]=I('mud_brick_slab',type='top') if not solid(k-2,p,q) and u%2 else V[k-2,p,q]
        V[k+1,p,q]=I('mud_bricks') if u not in(4,5) else I('mud_brick_slab'); 
        if u in(1,2,7): V[k+2,p,q]=I('mud_brick_slab')
        w+=1
    # 난간 때문에 못 돌아오게 된 턱은 난간을 두 칸 틔움
    def home(U):
        G_,idx,st,h=K.graph(U); import scipy.sparse.csgraph as CG; _,lb=CG.connected_components(G_,directed=True,connection='strong'); mn=int(np.bincount(lb).argmax()); return K.reach(G_,idx,int(np.nonzero(lb==mn)[0][0]))
    F0,B0=home(A); base=F0&B0; op=0
    for _ in range(8):
        F1,B1=home(V); lost=base&~(F1&B1); [lost.__setitem__((slice(None),p,q),False) for p,q in D]; l,k=ND.label(lost,np.ones((3,3,3))); fix=0
        for t in range(1,k+1):
            co=np.argwhere(l==t); c=sorted((min(abs(co[:,1]-p)+abs(co[:,2]-q)+2*abs(co[:,0]-kk-1)),p,q) for (p,q),kk in D.items())[:3]
            for e,p,q in c:
                if e<=5: V[:,p,q]=A[:,p,q]; D.pop((p,q)); fix+=1; op+=1
        if not fix: break
    print('틔운 난간',op,'남은 못 돌아옴',int(lost.sum()))
    # 등: 새 난간 위 가장 가까운 곳에
    put_=[]
    for x,yy,z in LP:
        s=sorted(D,key=lambda t:np.hypot(t[0]+O[2]-z,t[1]+O[0]-x)); s=[t for t in s if (t not in put_) and np.hypot(t[0]+O[2]-z,t[1]+O[0]-x)<14 and abs(D[t]+O[1]+1-yy)<6]
        if s: p,q=s[0]; k=D[s[0]]; V[k+1,p,q]=I('mud_bricks'); V[k+2,p,q]=I('lantern',hanging='false'); put_.append(s[0]); continue
        # 난간이 없으면 길 밖 가장자리
        c=[(np.hypot(i+O[2]-z,j+O[0]-x),i,j) for i in range(z-O[2]-5,z-O[2]+6) for j in range(x-O[0]-5,x-O[0]+6) if not path[i,j] and G[i,j]>0 and abs(G[i,j]+O[1]+1-yy)<4 and ND.binary_dilation(path)[i,j]]
        if c: _,p,q=min(c); k=G[p,q]; V[k+1,p,q]=I('mud_brick_wall',up='true'); V[k+2,p,q]=I('lantern',hanging='false'); put_.append((p,q))
    print('난간',w,'옮긴 등',[(q+O[0],p+O[2]) for p,q in put_])
    # 턱 셋: 뛰어내리는 자리 밑에 디딤
    G_,idx,st,h=K.graph(V)
    import scipy.sparse.csgraph as CG; ncc,lb=CG.connected_components(G_,directed=True,connection='strong'); mn=int(np.bincount(lb).argmax()); F,Bk=K.reach(G_,idx,int(np.nonzero(lb==mn)[0][0]))
    good=F&Bk; q=[(p) for p in np.argwhere(st&~good) if any(np.hypot(p[2]+O[0]-a,p[1]+O[2]-c)<9 and abs(p[0]+O[1]-e)<4 for a,e,c in((5311,28,3028),(5315,15,3041),(5256,53,2980)))]; done=[]; 
    for k,i,j in sorted(map(tuple,q)):
        if any(np.hypot(i-a,j-c)<5 and abs(k-e)<4 for e,a,c in done): continue
        for a,c in((0,1),(0,-1),(1,0),(-1,0)):
            p,t=i+a,j+c
            if not(0<=p<Z and 0<=t<X) or solid(k,p,t) or solid(k+1,p,t): continue
            f=k
            while f>0 and not solid(f-1,p,t): f-=1
            if 4<=k-f<=7 and good[f,p,t]:
                hgt=k-f-2; V[f:f+max(1,min(hgt,2)),p,t]=I('terracotta'); p2,t2=p+a,t+c; done.append((k,i,j)); 
                if k-f>4 and 0<=p2<Z and 0<=t2<X: g=f; V[g,p2,t2]=I('terracotta') if not solid(g,p2,t2) and solid(g-1,p2,t2) else V[g,p2,t2]
                break
    print('턱 디딤',[(j+O[0],k+O[1],i+O[2]) for k,i,j in done])
connect(V,V!=A); 
sd=np.isin(np.array(io.REG.names+['?']).astype(str),['sand','red_sand','gravel'])[V]; u=np.zeros_like(sd); u[1:]=K.tabs()['pas'][V[:-1]]; m=sd&u&(V!=A); V[m]=I('orange_terracotta')
support(V,V!=A); d=diff(A,V,O); wrl(f'고침2_길_{n}.npz',*d); print(n,'바뀐 칸',len(d[0]),'모래 바꿈',int(m.sum()))
