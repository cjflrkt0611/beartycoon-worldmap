from g10_세부 import *
print('Y44 앞띠 u=5,17'); print([(sg*u,44,134,sym(0,sg*u,134,44)) for sg in(1,-1) for u in(5,6,16,17)])
print('탑 옆 y42..46 w=134, u -20..20'); ver(0,-20,20,134,41,47)
print('사당 그림 남 앞 등(0,77,49)'); print('깃대 밑', [ (u,[sym(0,u,138,y) for y in range(1,6)]) for u in(9,16)])
# 귀퉁이 계단 이음: 단 난간 바깥
W_=lambda x,z:(x+4968,z+3493); print('구덩이 막힌 5곳 깊이 재기')
g1=ground(V)-64
for x0,x1,z0,z1 in((-22,-12,-161,-154),(12,22,-161,-154),(154,161,-22,-12),(154,161,12,22),(-161,-154,12,22),(-161,-154,-22,-12)):
    rim=[int(g1[z+250,x+250]) for x in range(x0-1,x1+2) for z in range(z0-1,z1+2) if x in(x0-1,x1+1) or z in(z0-1,z1+1)]; rim=[r for r in rim if r<0]; print('x',x0+4968,x1+4968,'z',z0+3493,z1+3493,'가장자리 땅',min(rim),max(rim),'바닥 -14 → 깊이',min(rim)+14,'~',max(rim)+14)
