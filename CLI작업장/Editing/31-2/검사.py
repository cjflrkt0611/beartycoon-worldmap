"""걷기(통나무 굴 → 마을 → 집 → 폭포 굴 → 고목 쪽), 뜬 것, 보존, 물, 턱, 밤빛"""
import sys,json; sys.path[:0]=['../28-0','../26-0']; from 짓기 import *; from 마무리도구 import *; LGT['cave_vines']=14
V,O=rd('안_숲마을.npz'); d=np.load('../31-1/_자리.npz'); o=d['o']; X0,Y0,Z0=O; A=ids(d['keys'])[d['v'][:V.shape[0],Z0-o[2]:Z0-o[2]+V.shape[1],X0-o[0]:X0-o[0]+V.shape[2]]]; Q=np.load('_길.npz'); LN,led,G,LT,CH=[Q[k] for k in('LN','led','G','LT','CH')]; ch=V!=A; NA,NV=Nm(A),Nm(V); LAB=np.load('_나무.npz')['lab']; cut=np.isin(LAB,np.load('_나무.npz')['cut'])
print('바뀐 물 칸(개울 빼고)',int((ch&NA.isin(['water'])&~CH[None]).sum()),'새 물(개울 빼고)',int((ch&NV.isin(['water'])&~ND.binary_dilation(CH,iterations=1)[None]).sum()),'바뀐 나무 줄기(비운 둘 빼고)',int((ch&NA.end(('_log','_wood'))&~cut).sum()),'비운 두 그루 줄기',int((ch&NA.end(('_log','_wood'))&cut).sum()),'없어진 잎',int((ch&NA.end('_leaves')&~cut).sum()),'유리·울타리 물건',int((ch&(NA.end(('_stained_glass','_fence'))|NA.isin(['glowstone','red_mushroom_block']))).sum()))
i,j=2747-Z0,1368-X0; s0=(int(G[i,j])+1-Y0,i,j)
while NM[V[s0]]!='air': s0=(s0[0]+1,i,j)
D,st=walk(V,s0); at=lambda x,z,ys: [y for y in ys if D[y-Y0,z-Z0,x-X0]>=0]
print('통나무 굴 북쪽',[(x,z,at(x,z,range(-10,0))) for x,z in((1368,2740),(1368,2725),(1368,2714),(1367,2706))])
bad=[]
for k,x,z,y,f,fl,R in json.load(open('_집.json')):
    F_=Fr(type('E',(),{}),x,y,z,f); r_=[]
    for q in range(fl): r_.append(any(D[int(y)+4*q+1-Y0:int(y)+4*q+3-Y0,F_.w(a,b)[1]-Z0,F_.w(a,b)[0]-X0].max()>=0 for a in(-1,0,1) for b in(-1,0,1)))
    if k=='나무집': r_.append(bool((D[int(y)+9-Y0]>=0)[np.hypot(*np.mgrid[Z0-z:Z0-z+V.shape[1],X0-x:X0-x+V.shape[2]])<R+2.4].sum()>25))
    if not all(r_): print('  ',k,x,z,f,[(h,NM[V[int(y)+h-Y0,F_.w(a,0)[1]-Z0,F_.w(a,0)[0]-X0]]) for a in(-int(R-1.05+.35),-int(R-1.05+.35)+1) for h in range(1,7)])
    if not all(r_): bad.append((k,x,z,f,r_))
print('집·층 못 감',bad)
i,j=np.nonzero(LN); y=G[i,j]+1-Y0; n=(np.maximum(D[y,i,j],np.maximum(D[y-1,i,j],D[np.minimum(y+1,113),i,j]))<0); print('마을 길 칸',len(i),'못 가는 칸',int(n.sum()),[(int(b)+X0,int(a)+Z0,NM[V[c,a,b]]) for a,b,c in zip(i[n],j[n],y[n])][::7][:8])
i2,j2=np.nonzero(led); y2=LT[i2,j2]+1-Y0; dd=np.maximum(D[y2,i2,j2],D[y2-1,i2,j2]); xs=j2+X0; print('바위 턱 길 x별 걸을 수 있는 칸',{int(x):int(((xs//8*8==x)&(dd>=0)).sum()) for x in sorted(set(xs//8*8))}); print('굴 안쪽 끝(1240,2804)',at(1240,2804,range(-9,2)),'고목 쪽 뭍(1212,2782)',at(1212,2782,range(-9,2)),'걸음',int(D[:, 2782-Z0, 1212-X0].max()))
S=np.ones((3,3,3),bool); so=solidmask(V)&~(NV.isin(STAND+['vine','snow','lily_pad','pink_petals'])); l,n=ND.label(so,S); an=np.zeros(n+1,bool); an[0]=1
for e in(l[0],l[:,0],l[:,-1],l[:,:,0],l[:,:,-1]): an[np.unique(e)]=1
f=~an[l]; print('뜬 칸',int(f.sum()),collections.Counter(NM[V[f]].tolist()).most_common(6),[(int(x+X0),int(y+Y0),int(z+Z0)) for y,z,x in np.argwhere(f)[:6]])
l6,n6=ND.label(so); a6=np.zeros(n6+1,bool); a6[0]=1
for e in(l6[0],l6[:,0],l6[:,-1],l6[:,:,0],l6[:,:,-1]): a6[np.unique(e)]=1
f6=~a6[l6]&ch; print('면으로 안 닿은 새 칸',int(f6.sum()),collections.Counter(NM[V[f6]].tolist()).most_common(6),[(int(x+X0),int(y+Y0),int(z+Z0),NM[V[y,z,x]]) for y,z,x in np.argwhere(f6)[::max(1,int(f6.sum())//6)][:7]])
g=np.where(LN,G,-99); t=np.concatenate([abs(g[1:]-g[:-1])[(g[1:]>-99)&(g[:-1]>-99)],abs(g[:,1:]-g[:,:-1])[(g[:,1:]>-99)&(g[:,:-1]>-99)]]); print('길 턱 2칸↑',int((t>1).sum()),'/',len(t))
L=light(V); q=np.r_[L[y,i,j],L[y2,i2,j2]]; print('밤빛 0인 칸',int((q==0).sum()),'/',len(q),'평균',q.mean().round(1)); print('받침 없는 것',support(V.copy(),ch))

sl=NV.isin(['shroomlight'])&ch; up=np.zeros_like(sl); up[1:]=sl[:-1]; print('발광 블록',int(sl.sum()),'위',collections.Counter(NM[V[up]].tolist()))
