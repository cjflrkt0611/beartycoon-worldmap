from 공 import *
b=(1680,1920,4690,4950,-26,150); V=rdw(*b); O=(b[0],b[4],b[2]); n=names(V); E=(TT['air']|TT['plant'])[V]; side=np.zeros_like(E); 
side[:,1:]|=E[:,:-1]; side[:,:-1]|=E[:,1:]; side[:,:,1:]|=E[:,:,:-1]; side[:,:,:-1]|=E[:,:,1:]; up=np.zeros_like(E); up[:-1]=E[1:]; dn=np.zeros_like(E); dn[1:]=E[:-1]; s=~E&~TT['fluid'][V]&~TT['tree'][V]
nat=['dirt','grass_block','coarse_dirt','rooted_dirt','podzol','granite','stone','andesite','tuff','cobblestone','mossy_cobblestone','deepslate','cobbled_deepslate','gravel','diorite','moss_block','mud','packed_mud','terracotta','brown_terracotta','dripstone_block','calcite','smooth_basalt']
print('이름','옆 드러남','아래 드러남','높이 분포(-26~0,0~20,20~40,40~60,60↑)')
for k in nat:
    m=(n==k)&s; q=m&side; 
    if q.sum(): y=np.nonzero(q)[0]-26; print(k,int(q.sum()),int((m&dn).sum()),np.histogram(y,[-26,0,20,40,60,150])[0].tolist())
print(collections.Counter(n[s&side].tolist()).most_common(40))
