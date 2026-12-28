from 공 import *
b=(1622,1930,4630,4966,-30,115); A=rdw(*b); O=(b[0],b[4],b[2]); V=put(A.copy(),O,['고침학원']); n=names(A); E=lambda W:(TT['air']|TT['plant'])[W]
def st(W): p=E(W); a=~p&~TT['fluid'][W]; s=np.zeros_like(p); s[1:-1]=p[1:-1]&p[2:]&a[:-2]; return s
NAT=['dirt','grass_block','coarse_dirt','rooted_dirt','podzol','packed_mud','mud','granite','dripstone_block','stone','andesite','diorite','tuff','deepslate','cobblestone','mossy_cobblestone','moss_block','smooth_basalt','gravel']; art=~(E(A)|TT['tree'][A]|TT['fluid'][A]|np.isin(n,NAT)); fl=np.zeros_like(art); fl[1:]=art[:-1]; S1,S2=st(A),st(V); print('건물 바닥 서는 칸',int((S1&fl).sum()),'→',int((S2&fl).sum()))
R=[]
for W in(A,V):
    s=np.nonzero(st(W)[:,4704-O[2],1840-O[0]])[0]; y=int(s[np.abs(s+O[1]).argmin()]); R.append(walk(W,(y,4704-O[2],1840-O[0]))[0]>=0)
print('걸어 닿는 칸',[int(r.sum()) for r in R],'건물 바닥',[int((r&fl).sum()) for r in R]); L=R[0]&fl&~R[1]; l,k=ND.label(L,np.ones((3,3,3))); 
for j,sl in enumerate(ND.find_objects(l),1):
    c=int((l[sl]==j).sum()); 
    if c>4: print('잃은 바닥',c,[int(sl[2].start+O[0]),int(sl[0].start+O[1]),int(sl[1].start+O[2])])
for t,(x,z) in dict(북=(1840,4704),서=(1696,4790),남=(1770,4934)).items(): print(t,'들머리 닿음',[bool(r[:,z-O[2]-2:z-O[2]+3,x-O[0]-2:x-O[0]+3].any()) for r in R])
w=np.char.endswith(n,'pane')|np.char.endswith(n,'_glass')|np.char.endswith(n,'_door')|(n=='iron_bars'); q=ND.binary_dilation(w,np.ones((3,3,3)))&E(A)&~E(V); print('창·문 앞 새로 막힘',int(q.sum()))
print('떨어질 것',int(((V!=A)&np.isin(names(V),['gravel','sand'])).sum()),'물 옆 새 빈칸',int((E(V)&~E(A)&ND.binary_dilation(TT['fluid'][V],iterations=1)).sum()))
