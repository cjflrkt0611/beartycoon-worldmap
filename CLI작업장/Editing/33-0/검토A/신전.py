import sys; sys.path.insert(0,'검토A'); from 공 import *; from 길재기 import route
b=(780,960,1040,1150,0,110); V=rdw(*b); O=(b[0],b[4],b[2]); N=put(V,O,['합_신전새얼굴']); n=names(N)
print('벽돌담 (865,40,1095) 둘레'); 
for y in (41,40,39): print(y,[[n[y-O[1],z-O[2],x-O[0]] for x in range(863,868)] for z in (1094,1095,1096)])
for lab,A in(('전',V),('후',N)): print(lab,'뼈·등',{g:int((names(A)==g).sum()) for g in('bone_block','shroomlight','lantern','magma_block','orange_stained_glass','lava')})
for w in (1095.5,):
    E=[('정면 멀리',(940,45,1095.5),(860,45,1095.5),75),('정면 가까이',(905,30,1095.5),(865,45,1095.5),90),('비스듬히',(915,40,1065),(862,42,1095),80),('위에서',(925,95,1095),(855,35,1095),75)]
eyes(V,O,[('전 '+e[0],)+e[1:] for e in E],'_검토A_7전.png'); eyes(N,O,[('후 '+e[0],)+e[1:] for e in E],'_검토A_7후.png')
