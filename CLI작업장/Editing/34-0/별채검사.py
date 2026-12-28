"""별채 언덕: 통행·문·창·들머리·재질·뜬 칸. 인자 앞(목록을 얹어 봄)|뒤(저장된 세계에서 되짚음)"""
from 공 import *
m_=sys.argv[1]; b=(1700,1935,4480,4730,-35,115); T=TT; O=(b[0],b[4],b[2]); L=['별채언덕','둘레_북둑','둘레_동물가','둘레_서언덕','둘레_마무리']
if m_=='앞': N=rdw(*b); A=put(N.copy(),O,['별채고침']+L[::-1],'b'); V=put(N.copy(),O,['별채고침2'])
else: V=rdw(*b); A=put(V.copy(),O,['북둑턱','별채고침2','별채고침']+L[::-1],'b')
n,nv=names(A),names(V); E=lambda W:(T['air']|T['plant'])[W]
def st(W): p=E(W); a=~p&~T['fluid'][W]; s=np.zeros_like(p); s[1:-1]=p[1:-1]&p[2:]&a[:-2]; return s
NAT=['dirt','grass_block','coarse_dirt','rooted_dirt','podzol','packed_mud','mud','granite','dripstone_block','stone','andesite','diorite','tuff','deepslate','cobblestone','mossy_cobblestone','moss_block','smooth_basalt','gravel','sand','clay','calcite','coal_ore','iron_ore','copper_ore','muddy_mangrove_roots']
art=~(E(A)|T['tree'][A]|T['fluid'][A]|np.isin(n,NAT)); fl=np.zeros_like(art); fl[1:]=art[:-1]; print('건물 바닥 서는 칸',int((st(A)&fl).sum()),'→',int((st(V)&fl).sum()),'건물 바뀐 칸',int((art&(A!=V)).sum()),'물',int((T['fluid'][A]!=T['fluid'][V]).sum()),'나무',int((T['tree'][A]&(A!=V)).sum()))
R=[]
for W in(A,V):
    s=np.nonzero(st(W)[:,4704-O[2],1840-O[0]])[0]; y=int(s[np.abs(s+O[1]).argmin()]); R.append(walk(W,(y,4704-O[2],1840-O[0]))[0]>=0)
print('걸어 닿는 칸',[int(r.sum()) for r in R],'건물 바닥',[int((r&fl).sum()) for r in R]); Q=R[0]&fl&~R[1]; l,k=ND.label(Q,np.ones((3,3,3)))
for j,sl in enumerate(ND.find_objects(l),1):
    c=int((l[sl]==j).sum())
    if c>2: print('잃은 바닥',c,[int(sl[2].start+O[0]),int(sl[0].start+O[1]),int(sl[1].start+O[2])])
g=hmap(A,O); far=[('북 못가',(1822,4508)),('동 풀밭',(1900,4600)),('서 풀밭',(1750,4600)),('북둑 위',(1760,4490))]
for t,(x,z) in far: print(t,'닿음',[bool(r[:,z-O[2]-3:z-O[2]+4,x-O[0]-3:x-O[0]+4].any()) for r in R])
w=np.char.endswith(n,'pane')|np.char.endswith(n,'_glass')|np.char.endswith(n,'_door')|(n=='iron_bars'); q=ND.binary_dilation(w,np.ones((3,3,3)))&E(A)&~E(V); print('창·문 앞 새로 막힘',int(q.sum()),[(int(a[2]+O[0]),int(a[0]+O[1]),int(a[1]+O[2])) for a in np.argwhere(q)[:4]])
def flo(W): s=~(T['air']|T['plant']|T['fluid'])[W]; l,_=ND.label(s,np.ones((3,3,3))); e=np.unique(np.concatenate([l[0].ravel(),l[:,0].ravel(),l[:,-1].ravel(),l[:,:,0].ravel(),l[:,:,-1].ravel()])); return s&~np.isin(l,e)
f=flo(V)&~flo(A); print('새로 뜬 칸',int(f.sum()),'떨어질 것',int(((V!=A)&np.isin(nv,['gravel','sand'])).sum()),'물 옆 새 빈칸',int((E(V)&~E(A)&ND.binary_dilation(T['fluid'][V],iterations=1)).sum()))
def pl(n): B=np.zeros_like(n); B[1:]=n[:-1]; P_=['short_grass','fern','bush','tall_grass','large_fern','dandelion','poppy','azure_bluet','oxeye_daisy','cornflower','allium','firefly_bush']; return np.isin(n,P_)&~np.isin(B,['dirt','grass_block','coarse_dirt','rooted_dirt','podzol','mud','moss_block','clay','muddy_mangrove_roots']+P_)
print('바위 위 풀',int(pl(n).sum()),'→',int(pl(nv).sum()))
def soil(W,nn,m): E_=E(W); s=np.zeros(E_.shape,bool); s[:,1:]|=E_[:,:-1]; s[:,:-1]|=E_[:,1:]; s[:,:,1:]|=E_[:,:,:-1]; s[:,:,:-1]|=E_[:,:,1:]; return [int((np.isin(nn,a)&s&m).sum()) for a in(['dirt','coarse_dirt','rooted_dirt','packed_mud'],['grass_block'])]
h1,h2=hmap(A,O),hmap(V,O)
for t,(x0,x1,z0,z1) in dict(별채언덕=(1770,1900,4534,4640),북쪽둑=(1700,1900,4482,4534),서쪽언덕=(1702,1760,4590,4712)).items():
    m=np.zeros(V.shape[1:],bool); m[z0-O[2]:z1-O[2],x0-O[0]:x1-O[0]]=True; print(t,'드러난 [흙,잔디] 옆면',soil(A,n,m[None]),'→',soil(V,nv,m[None]))

# 검토에서 놓쳤던 것: 솟은 돌·한 칸 구멍·나무 밑동(면으로 이어짐)·안쪽 바닥
from scipy import ndimage as ND
K=np.load('_잠금.npz'); a0,b0=O[2]-4420,O[0]-1630; s_=np.s_[a0:a0+V.shape[1],b0:b0+V.shape[2]]; inn,st_,tk=[K[k][s_] for k in('inn','st','tk')]; nz_=~E(A)&~T['fluid'][A]
h1,h2=hmap(A,O)-O[1],hmap(V,O)-O[1]; Y=np.arange(V.shape[0])[:,None,None]; print('솟은 돌 바뀜',int((((A!=V)&nz_)&(Y>h1-3))[:,st_].sum()),'담 안쪽 딱딱한 칸 바뀜',int(((A!=V)&nz_)[:,inn].sum()))
FP=np.array([[0,1,0],[1,0,1],[0,1,0]],bool); pit=lambda h:(ND.minimum_filter(h,footprint=FP)-h); print('한 칸 구멍(깊이 1,2,3↑) 새로',[int(((pit(h2)==k)&(pit(h1)<k)).sum()) for k in(1,2)],int(((pit(h2)>=3)&(pit(h1)<3)).sum()))
def f6(W): s=~(T['air']|T['plant']|T['fluid'])[W]; l,_=ND.label(s); e=np.unique(np.concatenate([l[0].ravel(),l[:,0].ravel(),l[:,-1].ravel(),l[:,:,0].ravel(),l[:,:,-1].ravel()])); return s&~np.isin(l,e)
f=f6(V)&~f6(A); print('면으로 이어지지 않아 새로 뜬 칸',int(f.sum()))
