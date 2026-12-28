"""32-0 숲마을을 숲과 나눔: 마을 안 숲나무 걷어 냄(집·큰 나무 몇은 둠), 둘레 풀밭 띠, 돌담·산울타리와 문 셋, 돌길·광장, 새 집, 밭·우리·우물·장터. → 안_숲나눔.npz"""
from 도구 import *; t0=time.time()
X0,X1,Z0,Z1,Y0,Y1=1306,1474,2676,2820,-40,76; A=rdw(X0,X1,Z0,Z1,Y0,Y1); O=(X0,Y0,Z0); V=A.copy(); H,Zn,Xn=V.shape; r=np.random.default_rng(3204); pick=lambda l:l[int(r.integers(len(l)))]
zz,xx=np.mgrid[Z0:Z1,X0:X1]
def inbox(f):
    d=np.load(f); c=d['c']; k=ids(d['keys']); m=((c>=[X0,Y0,Z0])&(c<[X1,Y1,Z1])).all(1); c=c[m]; I=(c[:,1]-Y0,c[:,2]-Z0,c[:,0]-X0); return I,k[d['b'][m]],k[d['a'][m]]
I,b_,a_=inbox('../31-2/합_숲마을.npz'); BLT=np.zeros(V.shape,bool); q=(a_==V[I])&(a_!=AIR); BLT[I[0][q],I[1][q],I[2][q]]=1
# 마을 테두리(부드러운 닫힌 선)
PG=[(1343,2735),(1354,2729),(1364,2734),(1376,2728),(1382,2712),(1385,2699),(1400,2692),(1420,2693),(1430,2706),(1431,2722),(1434,2733),(1441,2745),(1454,2758),(1467,2768),(1465,2778),(1455,2790),(1444,2803),(1432,2812),(1418,2806),(1404,2797),(1390,2795),(1376,2793),(1362,2790),(1350,2792),(1341,2786),(1340,2770),(1338,2752)]
from scipy.interpolate import splprep,splev
p=np.array(PG+[PG[0]],float); tck,_=splprep([p[:,0],p[:,1]],s=30,per=1); C=np.array(splev(np.linspace(0,1,1600),tck)).T; im_=Image.new('1',(Xn,Zn)); ImageDraw.Draw(im_).polygon([(float(a-X0),float(b-Z0)) for a,b in C],fill=1); RG=np.array(im_).astype(bool); dO=ND.distance_transform_edt(~RG); dI=ND.distance_transform_edt(RG)
N=Nm(V); logs=N.end(('_log','_wood')); lv=N.end('_leaves'); so=~(TT['air']|TT['plant']|TT['fluid']|TT['tree'])[V]
TUN=(xx>=1361)&(xx<=1376)&(zz>=2700)&(zz<=2746)      # 통나무 굴은 그대로
nat=(logs|lv)&~BLT; nl=nat&logs&~(TUN[None]&(np.arange(H)[:,None,None]+Y0<8))
# 밑동 → 나무 가르기
bs=np.zeros_like(nl); bs[1:]=nl[1:]&so[:-1]; b2=ND.binary_dilation(bs.any(0),iterations=1); lb,nb=ND.label(b2,np.ones((3,3))); cb=np.array(ND.center_of_mass(b2,lb,range(1,nb+1))); L3,n3=ND.label(nl,np.ones((3,3,3))); own=np.full(V.shape,-1,np.int32)
iy,iz,ix=np.nonzero(nl); from scipy.spatial import cKDTree
comp=L3[iy,iz,ix]; byc=collections.defaultdict(set); 
for y,z,x in np.argwhere(bs): byc[L3[y,z,x]].add(lb[z,x])
for c in np.unique(comp):
    m=comp==c; s=sorted(byc.get(c,())); 
    if not s: continue
    t=cKDTree(cb[[k-1 for k in s]]); _,j=t.query(np.c_[iz[m],ix[m]]); own[iy[m],iz[m],ix[m]]=np.array(s)[j]
dl,ii=ND.distance_transform_edt(own<0,return_indices=True); near=own[tuple(ii)]
OCC=(BLT&so)[25:60].any(0)|(BLT&(logs|N.end(('_planks','_door','_stairs','_slab','_wool','glass'))))[25:60].any(0); dH=ND.distance_transform_edt(~OCC)
bi=np.array([[int(round(q)) for q in c] for c in cb]); size=np.bincount(near[lv&nat].ravel().clip(0),minlength=nb+1)
inR=np.array([RG[z,x] or dO[z,x]<9 for z,x in bi]); print('숲나무',nb,'마을 안·띠',int(inR.sum()))
# 남길 큰 나무
KEEP=[]
for k in sorted(np.nonzero(inR)[0],key=lambda k:-size[k+1]):
    z,x=bi[k]
    if dH[z,x]>5.5 and dI[z,x]>3 and size[k+1]>120 and all(np.hypot(z-a,x-b)>24 for a,b,_ in KEEP) and len(KEEP)<5: KEEP.append((z,x,k+1))
print('남긴 나무',[(int(x+X0),int(z+Z0),int(size[k])) for z,x,k in KEEP]); kp={k for *_,k in KEEP}
rmv=np.zeros(nb+2,bool)
for k in np.nonzero(inR)[0]: rmv[k+1]=(k+1) not in kp
cut=nat&(near>0)&rmv[np.clip(near,0,nb+1)]&(dl<12)&~(TUN[None]&(np.arange(H)[:,None,None]+Y0<8)); cut|=nat&lv&(RG|(dO<5))[None]&~np.isin(near,list(kp)); V[cut]=AIR; print('걷은 나무 칸',int(cut.sum()))
# 덩굴·늘어진 것
Nq=Nm(V); hang=Nq.isin(['vine','cave_vines','cave_vines_plant','hanging_roots','cobweb'])&(RG|(dO<9))[None]&ND.binary_dilation(cut,iterations=2); V[hang]=AIR
G=hmap(V,O); np.savez_compressed('_숲나눔1.npz',v=V.astype(np.int32),keys=np.array(io.REG.keys),o=np.array(O),RG=RG,OCC=OCC,C=C,BLT=BLT,dO=dO,dI=dI); 
topmap(V,O,'_숲나눔1.png',5,20); h=G
def e(x,z,u): return (x,int(h[z-Z0,x-X0])+u,z)
eyes(V,O,[('하늘에서',(1450,55,2830),(1395,-8,2755),60),('서쪽 길',e(1356,2783,3),e(1395,2773,3),85)],'_숲나눔1눈.png'); print(round(time.time()-t0,1))
