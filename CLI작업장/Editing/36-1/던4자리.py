from 틀 import *
O=(795,20,1065); V=rdw(795,900,1065,1126,20,80); so=TT['air'][V]; sf=so|TT['plant'][V]; n=names(V)
print('x  발높이 빈높이 좌우폭 바닥')
for x in range(812,886,3):
    c=sf[:,1095-O[2],x-O[0]]; h=[y for y in range(6,20) if c[y] and c[y+1] and not c[y-1]]
    if not h: print(x,'-'); continue
    y=h[0]; up=int(np.argmax(~c[y:])) if (~c[y:]).any() else 99; r=sf[y+1,:,x-O[0]]; a=b=1095-O[2]
    while r[a-1]: a-=1
    while b+1<len(r) and r[b+1]: b+=1
    print(x,y+O[1],up,(a+O[2],b+O[2]),n[y-1,1095-O[2],x-O[0]],'타원 막힘',sum((( z)/2.6)**2+((q+.5-3.8)/3.8)**2<=1 and not sf[y+q,1095-O[2]+z,x-O[0]+t] for z in range(-3,4) for q in range(8) for t in(-1,0,1)))
찍기(V,O,[('서쪽으로',(850,33,1095),(828,37,1095),80),('안방에서 문 쪽',(828,34,1091),(850,36,1095),85),('북쪽 옆',(836,33,1082),(830,36,1100),85),('남쪽 옆',(838,33,1108),(824,36,1092),85)],'_보4c.jpg',None,2,(720,450),True)
