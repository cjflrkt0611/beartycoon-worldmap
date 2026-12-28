"""옛 진입로를 메운 곰보 절벽을 세로결로 폄. 인자 가|다|라 → 합_절벽_<k>.npz"""
from 공 import *
R={'가':(4900,4965,2262,2325,-8,150),'다':(5290,5445,2215,2285,-8,150),'라':(5515,5600,2190,2245,-8,150),'나':(4955,5004,2302,2342,-8,140),'마':(5528,5560,2206,2246,-8,140),'바':(5128,5164,1562,1592,-8,150)}
k=sys.argv[1]; p=24; q=R[k]; b=(q[0]-p,q[1]+p,q[2]-p,q[3]+p,-20,165); A=rdw(*b); O=(b[0],b[4],b[2]); V=A.copy(); H,Z,X=V.shape; n=names(A); T=TT
E=(T['air']|T['plant'])[A]; wet=T['fluid'][A]; tree=T['tree'][A]; rock=np.isin(n,['stone','andesite','tuff','cobblestone','mossy_cobblestone','dirt','grass_block','coarse_dirt','gravel','diorite','calcite','deepslate','moss_block']); s=rock.copy(); art=~(E|wet|tree|rock)
tr=(s[1:]!=s[:-1]).sum(0); hot=tr>=(3 if k in '라나마바' else 4); d=ND.gaussian_filter(hot.astype(float),3.0); T0=np.load('_곰보.npy'); w=np.clip((d-.07)/.10,0,1); zz,xx=np.mgrid[b[2]:b[3],b[0]:b[1]]; inb=(xx>=q[0])&(xx<q[1])&(zz>=q[2])&(zz<q[3]); w*=inb; w=ND.maximum_filter(w,3)
if k=='나': w[(xx>=4964)&(xx<=4997)&(zz>=2311)&(zz<=2334)]=1
# 굴(위가 막힌 큰 빈 공간)·물·건물 둘레는 두기
cv=E&sky if False else E&(np.cumsum(s[::-1],0)[::-1]>0); core=ND.binary_erosion(cv,np.ones((3,3,3)),iterations=2); lb,m=ND.label(core); sz=np.bincount(lb.ravel()); sz[0]=0; room=np.isin(lb,np.nonzero(sz>250)[0]); room=ND.binary_dilation(room,np.ones((3,3,3)),iterations=2)&cv; print('굴 방 칸',int(room.sum())); ex=ND.binary_dilation(room|wet|art,np.ones((3,3,3)),iterations=3)
for x_,z_ in((5346,2252),(5438,2260)): ex|=((np.hypot(xx-x_,zz-z_)<16)[None]&((np.arange(H)+O[1]<30) if x_==5346 else (np.arange(H)+O[1]>18))[:,None,None])
f=s.astype(np.float32); g=ND.gaussian_filter1d(f,20 if k=='나' else 11,axis=0,mode='nearest'); g=ND.gaussian_filter(g,(0,1.0,1.0)); rib=ND.gaussian_filter(np.random.default_rng(7).normal(0,1,(Z,X)),1.7); rib/=rib.std(); rib2=ND.gaussian_filter(np.random.default_rng(9).normal(0,1,(H,Z,X)).astype(np.float32),(14,2.2,2.2)); rib2/=rib2.std()
new=g+.06*rib[None]+.05*rib2>.5; W=(w[None]>.5)&~ex; new=np.where(W,new,s)
for _ in range(2): c=ND.uniform_filter(new.astype(np.float32),(3,3,3)); new=np.where(W&(c>.68),True,np.where(W&(c<.32),False,new))
add=new&~s&(E)&W; cut=s&~new&W; rk=np.full(V.shape,ids(['minecraft:stone'])[0]); r1=ND.gaussian_filter(np.random.default_rng(3).normal(0,1,(H,Z,X)).astype(np.float32),(3,5,5)); r1/=r1.std(); rk[r1>1.0]=ids(['minecraft:andesite'])[0]; rk[r1<-1.5]=ids(['minecraft:tuff'])[0]
V[add]=rk[add]; V[cut]=AIR; W2=ND.binary_dilation(add|cut,iterations=1)&W
ns=~(T['air']|T['plant'])[V]; up=np.zeros_like(ns); up[:-1]=~ns[1:]; sd=np.zeros_like(ns); sd[:,1:-1,1:-1]=~(ns[:,2:,1:-1]&ns[:,:-2,1:-1]&ns[:,1:-1,2:]&ns[:,1:-1,:-2]); sm=np.isin(names(V),['dirt','coarse_dirt','grass_block'])&W&(sd|up)&(np.arange(H)+O[1]<126)[:,None,None]; V[sm]=rk[sm]
fl=np.zeros_like(ns); m=up&W&ns; cc=ND.uniform_filter(m.astype(np.float32),(1,3,3)); fl=m&(cc>.55)&(rib[None]>-.3)&(k!='나'); V[fl&~art]=ids(['minecraft:grass_block[snowy=false]'])[0]
s26=~(T['air']|T['plant']|T['fluid'])[V]; lb,mm=ND.label(s26,np.ones((3,3,3))); ed=np.unique(np.concatenate([lb[0].ravel(),lb[:,0].ravel(),lb[:,-1].ravel(),lb[:,:,0].ravel(),lb[:,:,-1].ravel()])); f_=s26&~np.isin(lb,ed)&(ND.binary_dilation(V!=A,iterations=2)); V[f_&rock|f_&(V!=A)]=AIR; V=orphan(V,A)
s2=np.isin(names(V),['stone','andesite','tuff','cobblestone','mossy_cobblestone','dirt','grass_block','coarse_dirt','gravel','diorite','calcite','deepslate','moss_block']); t2=(s2[1:]!=s2[:-1]).sum(0); ar=w>.5
print(k,'고칠 열',int(ar.sum()),'세로 끊김 평균',round(float(tr[ar].mean()),2),'→',round(float(t2[ar].mean()),2),'메움',int(add.sum()),'깎음',int(cut.sum()),'물·인공·나무 바뀜',int(((wet|art|tree)&(V!=A)).sum()),'뜬 것',int(f_.sum()),'물 옆 새 빈칸',int(((T['air'])[V]&~E&ND.binary_dilation(wet,iterations=1)).sum())); lst(f'합_절벽_{k}',A,V,O)

if k=='나':
    q=(slice(36-O[1],112-O[1]),slice(2311-O[2],2335-O[2]),slice(4964-O[0],4998-O[0])); f_t=lambda W:(lambda S_:int((S_[:-1]&~S_[1:])[q].sum()))(~(T['air']|T['plant'])[W]); print('턱(윗면) 수',f_t(A),'→',f_t(V),'흙·잔디',int(np.isin(names(A)[q],['dirt','grass_block','coarse_dirt']).sum()),'→',int(np.isin(names(V)[q],['dirt','grass_block','coarse_dirt']).sum()))
