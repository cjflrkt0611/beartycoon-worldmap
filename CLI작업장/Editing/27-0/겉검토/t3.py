from g10_세부 import *
for y in(108,111): 
    print('정자 y',y,'x10..18 (줄 z 10..18)'); 
    for z in range(10,19): print(''.join((NM[V[y+64,z+250,x+250]][:6]+' ').rjust(8) for x in range(10,19)))
    for (x,z) in((15,15),(16,15),(15,16),(16,16)): print([(sx*x,sz*z,str(NM[V[y+64,sz*z+250,sx*x+250]])) for sx in(1,-1) for sz in(1,-1)])
print('큰 귀퉁이 천장 22..25 x,z 118..124'); 
for y in(20,21,22,23,24): print(y,[''.join(sym(0,x,z,y) for x in range(117,126)) for z in range(117,126)])
print('소벽 귀퉁이 y30 색띠 x 92..101'); print([str(NM[V[30+64,350,x+250]]) for x in range(90,102)],[str(NM[V[30+64,x+250,350]]) for x in range(90,102)])
