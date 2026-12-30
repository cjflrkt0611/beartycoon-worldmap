from 틀 import *
b=(985,1070,2850,2930,-12,36); O=(b[0],b[4],b[2]); V=rdw(*b); n=names(V); so=TT['air'][V]|TT['plant'][V]
print('입구 앞에서 본 단면(x 1008~1042): 빈칸=. 막힘=#  z=2890,2888,2885,2880')
for z in(2896,2892,2890,2888,2886,2883,2880):
    print('z',z); 
    for y in range(16,-10,-1): print('%3d'%y,''.join('.' if so[y-O[1],z-O[2],x-O[0]] else '#' for x in range(1004,1046)))
for z,y,x in((z,y,x) for z in range(2870,2912) for y in range(-10,24) for x in range(1000,1050)):
    q=n[y-O[1],z-O[2],x-O[0]]
    if q in('lantern','shroomlight','sea_lantern','verdant_froglight','spruce_fence','barrel','chest') or 'sign' in q or 'glass' in q: print(q,(x,y,z),end=' ')
print(); print('바닥',collections.Counter(n[-7-O[1],2878-O[2]:2905-O[2],1018-O[0]:1032-O[0]].ravel().tolist()).most_common(8))
찍기(V,O,[('입구 앞',(1025.,-4.,2914.),(1025.,2.,2886.),80),('입구 가까이',(1025.,-4.,2902.),(1025.,0.,2884.),90),('비스듬히',(1040.,-3.,2908.),(1024.,2.,2888.),80),('안에서 밖',(1025.,-4.,2872.),(1025.,-2.,2892.),85)],'_고목2.jpg',None,2,(720,450))
