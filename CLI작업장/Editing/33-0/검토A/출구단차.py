import sys; sys.path.insert(0,'검토A'); from 공 import *; from 길재기 import route
b=(5380,5490,2220,2340,-40,120); V=rdw(*b); O=(b[0],b[4],b[2]); N=put(V,O,['합_출구2손질'])
h0,h1=hmap(V,O),hmap(N,O); ch=(V!=N).any(0)
for lab,h in(('전',h0),('후',h1)):
    print(lab); print('z\\x',list(range(5414,5434)))
    for z in range(2268,2292,2): print(z,h[z-O[2],5414-O[0]:5434-O[0]].tolist())
print('바뀐 열'); 
for z in range(2268,2292,2): print(z,ch[z-O[2],5414-O[0]:5434-O[0]].astype(int).tolist())
# 아래→출구 오르기
for lab,A in(('전',V),('후',N)):
    print(lab)
    for s in [(5448,None,2320),(5430,None,2315),(5470,None,2320)]: route(A,O,s,(5438,34,2260),verbose=True)
eyes(N,O,[('절벽 정면',(5425,14,2325),(5432,22,2270),80),('서쪽에서',(5395,28,2300),(5425,18,2280),75)],'_검토A_2출구단차.png')
eyes(V,O,[('전 정면',(5425,14,2325),(5432,22,2270),80),('전 서쪽에서',(5395,28,2300),(5425,18,2280),75)],'_검토A_2출구단차전.png')
