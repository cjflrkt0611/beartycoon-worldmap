"""29-1 텁터비 사막 고리 고원에 오르는 길 셋(시안, 정본 쓰기 0). 고원길.py <골목|골짜기|비탈> → 길_<이름>.npz, 지금_<이름>.npz"""
import sys,time; from pathlib import Path; sys.path[:0]=[str(Path(__file__).resolve().parents[1]/'28-0'),str(Path(__file__).resolve().parents[1]/'26-0')]
from 짓기 import *; from 마무리도구 import Nm,full,lut,support,loose,connect,walk,light,PLN; from scipy.interpolate import CubicSpline; from scipy.spatial import cKDTree
RT_={ # 상자 x0,x1,z0,z1 / 가운데 줄 (x,z,y) / 반폭 / 벽 기울기
 '골목':((5180,5380,2940,3110),[(5214,3016,-11),(5238,3014,-6),(5260,3017,2),(5280,3027,9),(5300,3039,14),(5312,3040,17),(5306,3029,21),(5288,3018,27),(5270,3006,33),(5254,2996,38),(5242,2991,41),(5243,2982,44),(5256,2977,49),(5270,2972,54)],2.6,3.4),
 '골짜기':((4300,4500,3690,3890),[(4462,3778,-11),(4442,3776,-9),(4426,3766,-4),(4412,3753,3),(4396,3744,11),(4380,3750,20),(4369,3766,29),(4374,3787,38),(4368,3808,47),(4352,3824,55),(4344,3836,57)],3.2,2.6),
 '비탈':((4370,4590,2750,2930),[(4412,2862,-10),(4428,2843,-4),(4446,2826,3),(4468,2811,11),(4492,2802,19),(4512,2806,27),(4519,2821,34),(4512,2838,41),(4520,2854,49),(4538,2862,55),(4548,2866,56)],3.0,1.7)}
Y0,Y1=-40,110
def surf(V):
    a=Nm(V).isin([n for n in io.REG.names if n in PLN or n.endswith(('_carpet','cactus','dead_bush','_sapling'))]+['cactus','dead_bush','tall_dry_grass','water']); s=~a; return np.where(s.any(0),V.shape[0]-1-np.argmax(s[::-1],0),0),s
def build(n):
    bx,pt,w0,k0=RT_[n]; x0,x1,z0,z1=bx; import 공통 as C; f=Path(f'지금_{n}.npz')
    if not f.exists(): V=C.C.load_box(Path(C.L.AR),x0,x1,z0,z1,Y0,Y1); u,i=np.unique(V,return_inverse=True); np.savez_compressed(f,v=i.reshape(V.shape).astype(np.uint16),keys=np.array([io.REG.keys[q] for q in u]),o=np.array((x0,Y0,z0)))
    d=np.load(f); A=ids(d['keys'])[d['v']]; O=(x0,Y0,z0); B=Bd(A,O); V=B.V; H,Z,X=V.shape; r=np.random.default_rng(29+len(n)); g,s0=surf(A)
    ns=lambda s,sh: (lambda q:q/q.std())(ND.gaussian_filter(r.standard_normal(sh).astype(np.float32),s,mode='wrap'))
    p=np.array(pt,float); t=np.r_[0,np.cumsum(np.hypot(*np.diff(p[:,:2],axis=0).T))]; S=np.linspace(0,t[-1],int(t[-1]*2)); cs=CubicSpline(t,p[:,:2])(S); y=np.interp(S,t,p[:,2]); y=ND.gaussian_filter1d(y,8,mode='nearest'); wob=ND.gaussian_filter1d(r.standard_normal(len(S)),16); cs+=np.c_[wob,np.roll(wob,40)]/wob.std()*(.5 if n=='골목' else 1.3)
    print(n,'길이',round(t[-1]),'오르는 높이',round(y[-1]-y[0]),'가장 가파름',round(float(np.abs(np.gradient(y,S)).max()),2))
    zz,xx=np.mgrid[0:Z,0:X]; tr=cKDTree(cs-[x0,z0]); leg=len(S); n3=ns((1.6,5,5),V.shape); n2=ns(6,(Z,X)); band=ND.gaussian_filter1d(r.standard_normal(H),1.6); band/=band.std(); yy=np.arange(H)+Y0
    # 깎기: 길 위를 바위 층을 따라 벌림. 굽이마다 따로
    segs=np.array_split(np.arange(len(S)),max(1,len(S)//24)); cut=np.zeros(V.shape,bool); PB=np.full((Z,X),-999.); DM=np.full((Z,X),99.)
    for sg in segs:
        q=cs[max(0,sg[0]-3):sg[-1]+4]-[x0,z0]; yq=y[max(0,sg[0]-3):sg[-1]+4]; lo=np.maximum(np.floor(q.min(0)-26),0).astype(int); hi=np.ceil(q.max(0)+27).astype(int); sl=np.s_[lo[1]:min(hi[1],Z),lo[0]:min(hi[0],X)]; D,ix=cKDTree(q).query(np.stack([xx[sl],zz[sl]],-1).reshape(-1,2)); D=D.reshape(xx[sl].shape); P=yq[ix].reshape(D.shape); w=w0+.7*n2[sl]*(1.5 if n!='골목' else .35)
        up=yy[:,None,None]-np.floor(P)[None]; e=(D-w)[None]; lim=np.clip(up-3,0,None)/k0+(up>0)*(1.0*band[:,None,None]+.75*n3[(slice(None),)+sl])*np.clip(up/7,0,1)*(1.2 if n!='골목' else .5); c=(up>0)&(e<np.maximum(lim,0)); cut[(slice(None),)+sl]|=c
        m=(D<w)&(D<DM[sl]); PB[sl][m]=P[m]; DM[sl]=np.minimum(DM[sl],D)
    path=PB>-900; PB=np.where(path,ND.gaussian_filter(np.where(path,PB,0),1.)/np.maximum(ND.gaussian_filter(path.astype(float),1.),1e-6),PB)
    V[cut&s0]=AIR; V[cut&~s0]=AIR
    # 길 바탕: 아래로 처지며 메움(바깥쪽 비탈은 벽 기울기로)
    pj=np.argwhere(path); T=cKDTree(pj); D,ix=T.query(np.stack([zz,xx],-1).reshape(-1,2)); D=D.reshape(Z,X); pb=PB[pj[:,0],pj[:,1]][ix].reshape(Z,X); fb=np.floor(np.where(path,PB,pb-D*(3.2 if n=='골목' else 1.9)-1.2*np.clip(n2,-1,1))).astype(int); TER=B.id('orange_terracotta'); newf=np.zeros(V.shape,bool)
    for i,j in np.argwhere(D<16):
        t_=fb[i,j]-Y0
        if t_<1: continue
        c=V[:t_+1,i,j]; e=np.nonzero(c==AIR)[0]; e=e[e>g[i,j]-1] if len(e) else e; e=np.nonzero(V[:t_+1,i,j]==AIR)[0]
        if len(e): 
            k=e[(e>=min(g[i,j],t_))|(path[i,j])]; V[k,i,j]=TER; newf[k,i,j]=1
    # 새로 드러난 면: 가장 가까운 옛 절벽 면의 같은 높이 블록을 씀(층 무늬 이어짐)
    a0=~s0; face=s0&ND.binary_dilation(a0,ND.generate_binary_structure(3,1)); ban=~Nm(A).isin(['sand','red_sand','dirt','grass_block','coarse_dirt','sandstone','smooth_sandstone','red_sandstone']); face&=ban; sol=~Nm(V).isin(['air']); nf=sol&ND.binary_dilation(~sol,iterations=2)&(ND.binary_dilation(cut,iterations=2)|newf); warp=np.rint(1.1*n2).astype(int)
    for k in range(H):
        q=np.argwhere(nf[k]); 
        if not len(q): continue
        kk=k; f_=np.argwhere(face[kk]); 
        if len(f_)<8: f_=np.argwhere(face[max(0,k-2):k+3].any(0)); 
        if len(f_)<8: V[k][nf[k]]=TER; continue
        d_,i_=cKDTree(f_).query(q+np.stack([warp[q[:,0],q[:,1]],warp[q[:,1]%Z,q[:,0]%X]],1)*2); src=f_[i_]; b_=A[k,src[:,0],src[:,1]]; bad=~face[k,src[:,0],src[:,1]]; b_=np.where(bad,TER,b_); V[k,q[:,0],q[:,1]]=b_
    # 윗면 바닥 무늬는 그대로, 길 바닥
    n5=ns(2.2,(Z,X)); G,_=surf(V)
    for i,j in np.argwhere(path):
        v=PB[i,j]; b=int(np.floor(v)); k=b-Y0; V[k+1:k+6,i,j]=np.where(cut[k+1:k+6,i,j]|(V[k+1:k+6,i,j]==AIR),AIR,V[k+1:k+6,i,j]); V[k+1:k+5,i,j]=AIR
        if n=='골목': V[k,i,j]=B.id(['smooth_sandstone','cut_sandstone','sandstone','mud_bricks'][int(np.clip(n5[i,j]*.8+1.4,0,3))]); (v-b>=.5) and V.__setitem__((k+1,i,j),B.id('smooth_sandstone_slab' if n5[i,j]<.6 else 'mud_brick_slab'))
        else: V[k,i,j]=B.id('red_sand' if n5[i,j]>1.5 and V[k-1,i,j]!=AIR else 'terracotta' if n5[i,j]>-.7 else 'packed_mud'); (v-b>=.5) and n5[i,j]<1.5 and V.__setitem__((k+1,i,j),B.id('mud_brick_slab'))
    return B,A,path,PB,cs,y,S,r,D,n5
def deco(n,B,A,path,PB,cs,y,S,r,D,n5):
    V=B.V; O=B.O; Z,X=path.shape; W_=lambda i,j:(j+O[0],i+O[2])
    if n=='골목':     # 바깥 난간: 낮은 흙담(군데군데 끊김), 등
        G,_=surf(V); ed=ND.binary_dilation(path)&~path
        for i,j in np.argwhere(path&ND.binary_dilation(~path)):
            low=min(G[max(0,min(Z-1,i+a)),max(0,min(X-1,j+b))] for a,b in((2,0),(-2,0),(0,2),(0,-2),(3,0),(-3,0),(0,3),(0,-3))); k=int(np.floor(PB[i,j]))-O[1]
            if G[i,j]-low>4 and n5[i,j]<1.1: V[k,i,j]=B.id('mud_bricks'); V[k+1,i,j]=B.id('mud_bricks'); V[k+2,i,j]=B.id('mud_brick_slab') if (i+j)%5 else B.id('lantern') if (i*3+j)%25==0 else B.id('mud_brick_slab')
    else:
        for q in range(30,len(S)-20,46):      # 길의 흔적: 돌무더기, 마른 덤불
            for sd in(1,-1):
                d=cs[min(q+3,len(cs)-1)]-cs[q-3]; d/=np.linalg.norm(d); x,z=cs[q]+np.array([-d[1],d[0]])*sd*(2.4+r.random()); i,j=int(z)-O[2],int(x)-O[0]; G,_=surf(V[:, i-1:i+2,j-1:j+2]); k=int(G[1,1])
                if abs(k+O[1]-y[q])<2:
                    if sd==1 and q%92<46: V[k+1,i,j]=B.id('red_sandstone'); V[k+2,i,j]=B.id('red_sandstone_wall'); V[k+3,i,j]=B.id('lantern'); break
                    elif V[k,i,j]!=AIR: V[k,i,j]=B.id('red_sand') if V[k-1,i,j]!=AIR else V[k,i,j]; V[k+1,i,j]=B.id('dead_bush'); break
    # 꼭대기 전망 자리
    x,z=cs[-1]; i0,j0=int(z)-O[2],int(x)-O[0]; G,_=surf(V)
    if n=='골목':
        c={'south':0}; q=Fr(B,int(x)+7,int(G[min(Z-1,i0),min(X-1,j0+7)])+O[1],int(z)+4,'south')
        for u in range(-4,5):
            for v in range(-1,6):
                a,b=q.w(u,v); k=int(G[b-O[2],a-O[0]]); yb=q.y-O[1]
                V[min(k,yb):yb+1,b-O[2],a-O[0]]=B.id('packed_mud'); V[yb+1:yb+7,b-O[2],a-O[0]]=AIR
        for u in(-3,3):
            for v in(0,4): [q.p(u,v,h,'stripped_acacia_log') for h in(1,2,3)]
        for u in range(-4,5):
            for v in range(-1,6): q.p(u,v,4,('orange_wool' if u%2 else 'white_wool'))
        for u in(-1,0,1): q.p(u,3,1,'smooth_sandstone_slab'); 
        q.p(2,3,1,'decorated_pot'); q.p(0,2,3,'lantern',hanging='true')
def finish(n,B,A,path):
    V=B.V; ch=V!=A; e=support(V,ch); l=loose(V,V!=A,most=60); c=connect(V,V!=A); 
    # 모래가 허공에 뜨면 테라코타로
    sd=Nm(V).isin(['red_sand','sand','gravel']); u=np.zeros_like(sd); u[1:]=V[:-1]==AIR; q=sd&u&(V!=A); V[q]=B.id('orange_terracotta'); return e,l,c,int(q.sum())
def check(n,V,O,cs,y,A):
    s=(int(np.ceil(y[0]))+1-O[1],int(cs[0,1])-O[2],int(cs[0,0])-O[0]); D,st=walk(V,s); k=[]
    for i in range(0,len(cs),4):
        a,b=int(cs[i,1])-O[2],int(cs[i,0])-O[0]; c=int(np.floor(y[i]))-O[1]; k.append((D[c-1:c+4,a-1:a+2,b-1:b+2]>=0).any())
    d=D[:,int(cs[-1,1])-O[2]-2:int(cs[-1,1])-O[2]+3,int(cs[-1,0])-O[0]-2:int(cs[-1,0])-O[0]+3]; t=int(d[d>=0].min()) if (d>=0).any() else -1; print('길 가운데 줄 닿음',f'{np.mean(k):.0%}','꼭대기까지 걸음',t,'바뀐 칸',int((V!=A).sum()),'상자 끝',int((V!=A)[:,0].sum()+(V!=A)[:,-1].sum()+(V!=A)[:,:,0].sum()+(V!=A)[:,:,-1].sum()))
if __name__=='__main__':
    n=sys.argv[1]; t0=time.time(); R=build(n); deco(n,*R); B,A=R[0],R[1]; print(finish(n,B,A,R[2])); check(n,B.V,B.O,R[4],R[5],A); save(f'길_{n}.npz',B); np.savez(f'_줄_{n}.npz',cs=R[4],y=R[5],path=R[2]); print(round(time.time()-t0,1),'초')
