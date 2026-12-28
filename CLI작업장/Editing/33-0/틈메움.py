"""32-0이 바람 고원 벽에 새로 만든 폭 1~2칸 세로 틈을 전 돌로 되메움. 인자 조각번호 → 합_틈메움_<n>.npz"""
from 도구 import *; k=int(sys.argv[1]); XS=[4275,4500,4725,4950,5175,5400,5634]; ZS=[1293,1670,2040,2420]; ix,iz=k%6,k//6; b=(XS[ix]-6,XS[ix+1]+6,ZS[iz]-6,ZS[iz+1]+6,-12,172)
D=np.load('../32-0/합_바람벽.npz',allow_pickle=True); C=D['c']; q=(C[:,0]>=XS[ix])&(C[:,0]<XS[ix+1])&(C[:,2]>=ZS[iz])&(C[:,2]<ZS[iz+1])&(C[:,1]>-11)&(C[:,1]<170)
if q.sum()<50: print(k,'바뀐 칸 적음',int(q.sum())); sys.exit()
A=rdw(*b); O=(b[0],b[4],b[2]); K=np.asarray(ids(D['keys'])); c=C[q]; bf,af=K[D['b'][q]],K[D['a'][q]]; i=(c[:,1]-O[1],c[:,2]-O[2],c[:,0]-O[0]); T=TT; solid=lambda W:~(T['air']|T['plant']|T['fluid']|T['tree'])[W]
back=np.full(A.shape,-1,np.int32); ok=(A[i]==af)&solid(bf)&T['air'][af]; back[tuple(a[ok] for a in i)]=bf[ok]
for x,z in((4316,1974),(5346,2252),(4338,1958),(5438,2260)):       # 폭포 굴 입구·출구 둘레는 두기
    zz,xx=np.ogrid[b[2]:b[3],b[0]:b[1]]; back[:,np.hypot(xx-x,zz-z)<34]=-1
wet=ND.binary_dilation(T['fluid'][A].any(0),iterations=3); back[:,wet]=-1; art=ND.binary_dilation(T['art'][A].any(0),iterations=1); V=A.copy()
def slits(S):
    E=~S; s=np.zeros_like(S)
    for ax in(1,2):
        R=lambda k:np.roll(S,k,ax); s|=E&R(1)&R(-1); a1=E&np.roll(E,-1,ax)&R(1)&np.roll(S,-2,ax); s|=a1|np.roll(a1,1,ax)
    s[:,:1]=s[:,-1:]=False; s[:,:,:1]=s[:,:,-1:]=False; run=np.zeros(S.shape[1:],np.int16); up=np.zeros(S.shape,np.int16)
    for y in range(S.shape[0]): run=np.where(s[y],run+1,0); up[y]=run
    for y in range(S.shape[0]-2,-1,-1): up[y]=np.where(s[y]&(up[y+1]>0),up[y+1],up[y])
    return up>=5
n=lambda s:int(s[:,6:-6,6:-6].any(0).sum()); s0=slits(solid(A)); t0=n(s0)
for r in range(4):
    s=slits(solid(V)); f=s&(back>=0)&~art[None]; 
    if not f.any(): break
    V[f]=back[f]
s1=slits(solid(V)); V[:]=orphan(V,A); ch=V!=A; g=hmap(V,O)
# 메운 꼭대기: 바깥에 드러난 흙은 잔디로
top=np.zeros_like(ch); jj=np.argwhere(ch.any(0)); B=Bd(V,O)
for a,e in jj:
    y=int(g[a,e])-O[1]
    if ch[y,a,e] and nx(V[y,a,e])=='dirt' and V[y+1,a,e]==AIR: V[y,a,e]=B.id('grass_block')
s26=~(T['air']|T['plant']|T['fluid'])[V]; lb,m=ND.label(s26,np.ones((3,3,3))); sz=np.bincount(lb.ravel()); sz[0]=0; ed=np.unique(np.concatenate([lb[0].ravel(),lb[:,0].ravel(),lb[:,-1].ravel(),lb[:,:,0].ravel(),lb[:,:,-1].ravel()])); fl=s26&(V!=A)&~np.isin(lb,ed); V[fl]=AIR
print(k,'틈 열',t0,'→',n(s1),'메운 칸',int((V!=A).sum()),'뜬 칸 지움',int(fl.sum()),'물·인공 바뀜',int(((T['fluid']|T['art'])[A]&(V!=A)).sum())); lst(f'합_틈메움_{k}',A,V,O)
