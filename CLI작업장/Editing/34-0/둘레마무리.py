"""학원 둘레 풀 언덕의 갈색 턱 줄무늬 끊기(높이는 그대로): 턱 가장자리 잔디 → 이끼·바위 무리, 턱 밑 → 풀·고사리·덤불. 바위 위 풀 걷기 → 합_둘레_마무리.npz"""
from 공 import *
b=(1640,1932,4430,4806,-32,64); A=rdw(*b); O=(b[0],b[4],b[2]); X0,Y0,Z0=O; B=Bd(A,O); V=B.V; I=B.id; put(V,O,['별채언덕','둘레_북둑','둘레_동물가','둘레_서언덕']); S=V.copy(); H,Z,X=V.shape; ii,jj=np.mgrid[:Z,:X]; T=TT
def nz(s,seed): a=ND.gaussian_filter(np.random.default_rng(seed).normal(0,1,(Z,X)).astype(np.float32),s); return a/a.std()
E=lambda W:(T['air']|T['plant'])[W]
s=~(E(V)|T['tree'][V]); s[-1]=False; g=H-1-s[::-1].argmax(0); n=names(V); top=n[g,ii,jj]; NAT=['grass_block','moss_block','dirt','coarse_dirt','mud','podzol','stone','andesite','tuff','cobblestone','mossy_cobblestone','gravel','muddy_mangrove_roots']
nat=np.isin(top,NAT); road=ND.binary_dilation(~nat&~T['fluid'][V][g,ii,jj],iterations=2); edge=np.zeros((Z,X),bool); edge[3:-3,3:-3]=True
FP=np.array([[0,1,0],[1,0,1],[0,1,0]],bool); lo=ND.minimum_filter(g,footprint=FP); hi=ND.maximum_filter(g,footprint=FP); lip=(g-lo>=1)&(top=='grass_block')&edge&~road
clear=V[(g+1).clip(0,H-1),ii,jj]; m1=nz(2.6,1)+.6*nz(6,2); rock=lip&(nz(3.4,3)>1.35)&((g-lo)>=1); moss=lip&~rock&(m1>-.35); aw=clear==AIR
V[g[moss],ii[moss],jj[moss]]=I('moss_block'); rk=np.array([I('stone'),I('andesite'),I('mossy_cobblestone')]); r3=nz(2.2,4); pick=np.where(r3>.6,1,np.where(r3<-.9,2,0)); r_=rock&aw; V[g[r_],ii[r_],jj[r_]]=rk[pick[r_]]
rn=np.random.default_rng(7); foot=(hi-g>=1)&(hi-g<=3)&edge&~road&aw&np.isin(names(V[g,ii,jj]),['grass_block','moss_block','dirt','mud']); u=rn.random((Z,X)); v=nz(3,5); p=np.clip(.62+v*.16,.25,.9); f=foot&(u<p); w=rn.random((Z,X)); k=np.where(w<.50,I('short_grass'),np.where(w<.84,I('fern'),I('bush'))); V[g[f]+1,ii[f],jj[f]]=k[f]
PL=['short_grass','fern','bush','tall_grass','large_fern','dandelion','poppy','azure_bluet','blue_orchid','oxeye_daisy','cornflower','allium','firefly_bush']; n2=names(V); be=np.zeros_like(n2); be[1:]=n2[:-1]; bad=np.isin(n2,PL)&~np.isin(be,['dirt','grass_block','coarse_dirt','rooted_dirt','podzol','mud','moss_block','clay','muddy_mangrove_roots','farmland']+PL); V[bad]=AIR; V[:]=orphan(V,S)
def brown(W):   # 보이는 갈색 옆면: 잔디·흙 옆면 중 바로 앞에 풀이 없는 것
    q=np.isin(names(W),['grass_block','dirt','coarse_dirt','rooted_dirt']); a=T['air'][W]; r=0
    for ax,d in((1,1),(1,-1),(2,1),(2,-1)): r+=int((q&np.roll(a,d,ax)).sum())
    return r
keep=(V!=S)&~(T['air']|T['plant'])[S]&~np.isin(names(S),NAT); print('턱 가장자리',int(lip.sum()),'이끼',int(moss.sum()),'바위',int(r_.sum()),'턱 밑 풀',int(f.sum()),'바위 위 풀 걷음',int(bad.sum()),'건물·나무·물 바뀜',int(keep.sum()),'보이는 갈색 옆면',brown(A),'→',brown(S),'→',brown(V)); lst('합_둘레_마무리',S,V,O)
