import sys; sys.path.insert(0,'검토A'); from 공 import *
b=(900,1330,930,1300,60,230); V=rdw(*b); O=(b[0],b[4],b[2]); N=put(V,O,['합_용암잇기'])
import collections
kk=np.array(io.REG.keys+['?']); ch=V!=N
print('전 용암 상태',collections.Counter(kk[V[names(V)=='lava']].tolist()))
E=[('동쪽 비탈 아래서',(1300,125,1090),(1130,166,1095),70),('분화구 가장자리',(1150,185,1060),(1115,165,1098),80),('위에서',(1190,235,1090),(1185,140,1092),75),('목 가까이',(1160,172,1097),(1120,166,1096),80)]
eyes(V,O,[('전 '+e[0],)+e[1:] for e in E],'_검토A_3전.png'); eyes(N,O,[('후 '+e[0],)+e[1:] for e in E],'_검토A_3후.png')
