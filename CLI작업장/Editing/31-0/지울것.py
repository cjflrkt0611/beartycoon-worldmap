"""잎새 숲에서 나무를 솎고 남은 것 고르기(읽기만) → 지울_숲.npz (x0..), 표"""
import sys,time,pickle,collections; sys.path.insert(0,'../26-0'); from 공통 import *; t0=time.time()
B=(600,1420,2500,3240,-30,170); S=np.ones((3,3,3),bool); A=C.load_box(Path('솎기전'),*B); V=C.load_box(Path(L.AR),*B); T=C.tables(); N=np.array(io.REG.names+['?']); n=len(N); g=lambda k:np.resize(T[k],n)
gl=np.array([a.endswith('stained_glass') for a in N]); li=np.isin(N,['glowstone','ochre_froglight','pearlescent_froglight','verdant_froglight','sea_lantern','shroomlight']); lf=np.array([a.endswith('_leaves') for a in N]); wd=np.array([a.endswith(('_log','_wood','_stem')) for a in N]); so=~(g('air')|g('fluid')|g('plant')); so[-1]=0; de=so&~gl&~li&~lf&~wd
E_=pickle.load(open('유리.pkl','rb')); D=(gl|li)[V]; lb,k=ndi.label(D,S); kill=np.zeros(V.shape,bool); cn=collections.Counter()
norm=collections.defaultdict(list)
for q in E_: norm[(q[9],q[0]//6 if q[0]>=20 else -1)].append(q[1])
kl=np.zeros(k+1,bool); part=[]
for q in E_:
    nr=max(q[1],float(np.median(norm[(q[9],q[0]//6 if q[0]>=20 else -1)])) if q[0]>=20 else q[1]); 
    hi=q[7][1]>60
    if q[2]==0 or (not hi and (q[2]<.5*nr or (q[0]>400 and q[4]<150))): kl[q[10]]=1; cn['유리 장식']+=1; cn['유리 칸']+=q[0]; q[2]>0 and q[0]>=20 and part.append(q[:10])
kill|=kl[lb]; print(dict(cn),'일부 닿은 채 지울 것',part)
kp=~kill
# 가지
W=wd[V]; l2,k2=ndi.label(W,S); z=np.bincount(l2.ravel()); De=de[V]; tc=np.zeros(k2+1,bool); tc[np.unique(l2[ndi.binary_dilation(De,S)&W])]=1; tc[0]=1; Lf=lf[V]
nb=np.bincount(l2[W],minlength=k2+1); lw=ndi.binary_dilation(~tc[l2]&W,S)&Lf; idx=np.argwhere(~tc[l2]&W); lc=collections.Counter()
pts=collections.defaultdict(list)
for y,zz,x in idx: pts[int(l2[y,zz,x])].append((y,zz,x))
stick=[]
for i,ps in pts.items():
    s_=0; 
    for y,zz,x in ps: s_+=Lf[max(y-1,0):y+2,zz-1:zz+2,x-1:x+2].sum()
    if s_/len(ps)<5 and all(3<p[1]<V.shape[1]-4 and 3<p[2]<V.shape[2]-4 and p[0]<90 for p in ps): stick.append((i,len(ps),round(s_/len(ps),1),(ps[0][2]+B[0],ps[0][0]+B[4],ps[0][1]+B[2])))
print('땅에 안 닿은 가지 덩이',len(pts),'그중 잎이 거의 없는 막대',len(stick),sum(q[1] for q in stick),sorted(stick,key=lambda q:-q[1])[:20])
LA=lf[A]; hit=[]
for q in stick:
    ps=pts[q[0]]; b_=sum(int(LA[max(y-1,0):y+2,zz-1:zz+2,x-1:x+2].sum()) for y,zz,x in ps)/len(ps)
    if q[2]<.6*b_ or q[2]<1: hit.append(q); kill|=l2==q[0]
print('그중 나무를 솎으며 드러난 막대',len(hit),sum(q[1] for q in hit),hit)
# 잎
def dist(V_,W_,ground,cap=16):
    r=W_.copy(); d=np.full(V_.shape,99,np.int8); L_=lf[V_]; 
    for i in range(1,cap+1):
        q=ndi.binary_dilation(r,S)&L_&(d==99); 
        if not q.any(): break
        d[q]=i; r=q
    return d
def gw(V_):
    W_=wd[V_]; l,k_=ndi.label(W_,S); t=np.zeros(k_+1,bool); t[np.unique(l[ndi.binary_dilation(de[V_],S)&W_])]=1; t[0]=0; return t[l]
dA=dist(A,gw(A),0); dV=dist(V,gw(V)&~kill,0); same=lf[A]&lf[V]; orp=same&(dV>dA+3)&(dV>5); orp[90:]=0; orp[:,:3]=0; orp[:,-3:]=0; orp[:,:,:3]=0; orp[:,:,-3:]=0; l3,k3=ndi.label(orp,S); z3=np.bincount(l3.ravel())[1:]; print('줄기 잃은 잎',int(orp.sum()),'덩이',k3,sorted(z3.tolist())[::-1][:20])
C_=ndi.center_of_mass(orp,l3,np.argsort(-z3)[:12]+1); print([(int(c[2])+B[0],int(c[0])+B[4],int(c[1])+B[2]) for c in C_])
lall=lf[V]&(dV==99); lall[90:]=0; l4,k4=ndi.label(lall,S); z4=np.bincount(l4.ravel())[1:]; print('줄기에서 16걸음 넘거나 안 이어진 잎 덩이',k4,sorted(z4.tolist())[::-1][:20],[(int(c[2])+B[0],int(c[0])+B[4],int(c[1])+B[2]) for c in ndi.center_of_mass(lall,l4,np.argsort(-z4)[:12]+1)])
np.savez_compressed('_숲.npz',kill=np.packbits(kill),orp=np.packbits(orp),lall=np.packbits(lall),v=V.astype(np.uint16),sh=np.array(V.shape)); 
# 지운 뒤: 남은 허공 덩이, 지운 칸 위 덮개
k_=kill|orp; V2=V.copy(); AIR=int(np.flatnonzero(N=='air')[0]); V2[k_]=AIR; pl=np.append(g('plant'),False)[V2]; up=np.zeros_like(k_); 
for _ in range(3): up[1:]|=(k_|up)[:-1]&pl[1:]&(V2[1:]!=AIR)
print('지운 칸 위 풀·덮개',int(up.sum())); k_|=up; V2[k_]=AIR; np.savez_compressed('_숲후.npz',k=np.packbits(k_),v=V2.astype(np.uint16),v0=V.astype(np.uint16),keys=np.array(io.REG.keys),o=np.array([B[0],B[4],B[2]])); print({str(a):int(b) for a,b in zip(*np.unique(N[V[k_]],return_counts=True))}); print(round(time.time()-t0),'초')
