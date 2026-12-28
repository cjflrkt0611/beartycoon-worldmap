"""지면 위로 솟은 돌(기둥·돌무더기) 가운데 사라지거나 깎인 것 + 이름별 바뀐 칸"""
from 세계 import *
A,V=two(); na,nv=names(A),names(V); ch=A!=V
print('사라진(→공기·풀) 블록',collections.Counter(na[ch&E_(V)&~E_(A)].tolist()).most_common(30))
print('바뀌어 없어진 블록',collections.Counter(na[ch].tolist()).most_common(45))
print('새 블록',collections.Counter(nv[ch].tolist()).most_common(45))
# 기둥: 돌 계열이고 주위 지면(흙·잔디 최고 높이의 5x5 중앙값)보다 2칸↑
SO=np.isin(na,['grass_block','dirt','mud','moss_block','coarse_dirt','podzol','rooted_dirt','clay']); H=A.shape[0]; gs=np.where(SO.any(0),H-1-SO[::-1].argmax(0),0); med=ND.percentile_filter(gs,50,size=9); Y=np.arange(H)[:,None,None]
st=np.isin(na,['stone','cobblestone','mossy_cobblestone','andesite','tuff','stone_bricks','mossy_stone_bricks','cracked_stone_bricks','diorite','gravel']); col=st&(Y>med+1)
l,k=ND.label(col,np.ones((3,3,3)))
for j,s in enumerate(ND.find_objects(l),1):
    m=l[s]==j; n=int(m.sum()); lost=int((m&E_(V)[s]).sum()); 
    if lost and n<400: print('덩이',n,'사라짐',lost,'x',s[2].start+X0,s[2].stop-1+X0,'y',s[0].start+Y0,s[0].stop-1+Y0,'z',s[1].start+Z0,s[1].stop-1+Z0,dict(collections.Counter(na[s][m].tolist())),'남음',dict(collections.Counter(nv[s][m&~E_(V)[s]].tolist())))
