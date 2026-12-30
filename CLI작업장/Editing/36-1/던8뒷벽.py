"""던8 뒷벽: 바둑판 자수정을 걷고, 닫힌 검은 돌벽 가운데로 보랏빛이 새는 비뚤배뚤한 금 한 줄"""
from 틀 import *
O=(1712,56,4826); A=rdw(1712,1772,4826,4872,56,84); V=A.copy(); l=L_(V,O,1731,63,4847,'east'); r=np.random.default_rng(3)
old=[(u,h) for u in range(-5,6) for h in range(0,11) if l.g(u,h,2) in('amethyst_block','pearlescent_froglight')]; print('걷을 칸',len(old),collections.Counter(l.g(u,h,2) for u in range(-4,5) for h in range(0,10)).most_common(5))
for u,h in old: l.s_(u,h,2,'black_concrete')
G_={1:[0],2:[0],3:[0,1],4:[1],5:[1,0],6:[0],7:[0,-1],8:[-1]}
for h,us in G_.items():
    for u in us: l.s_(u,h,2,'amethyst_block')
l.s_(1,5,2,'pearlescent_froglight',axis='h')
for u,h in((-1,1),(1,1),(-1,2),(1,2),(-1,3),(2,3),(2,4),(0,4),(2,5),(-1,5),(-1,6),(1,6),(1,7),(-2,7),(0,8),(-2,8),(-1,9),(0,9)):
    if l.g(u,h,2)=='black_concrete': l.s_(u,h,2,'crying_obsidian' if r.random()<.3 else 'obsidian')
lst('합_던8뒷벽',A,V,O); 찍기(V,O,[('정면',눈(l,0,1.7,-6.4),눈(l,0,5,0),100),('비스듬히',눈(l,3,1.7,-5),눈(l,-.5,5,1),90)],'_던8뒷벽.jpg',None,2,(720,450),True,1)
