from 도구 import *
V,O=rd('_신전_굴.npz'); A=rdw(970,1000,1100,1128,60,72); n=names(A); 
for y in(63,64,65,66): 
    print('y',y); 
    for z in range(1104,1126): print(z,''.join({'air':'.','ladder':'H','cave_air':'.'}.get(k,('o' if TT['art'][A[y-60,z-1100,x]] else '#')) for x,k in enumerate(n[y-60,z-1100])))
