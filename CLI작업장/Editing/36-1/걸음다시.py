from 광4 import *
hm=hmap(A,O); f=lambda x,z:(x,int(hm[z-O[2],x-O[0]])+1,z); T={'서쪽 들':f(4940,2885),'동쪽 들':f(4995,2885),'남쪽 들':f(4974,2930)}; print(T,걷기(A,O,(4984,-5,2895),T)[0],걷기(V,O,(4984,-5,2895),{**T,'포탈':(4974,-5,2863)})[0])
D0=걷기(A,O,(4984,-5,2895),{})[1]; ch=V!=A; D1=걷기(V,O,(4984,-5,2895),{})[1]; l_=[k for k in D0 if k not in D1 and not ch[k]]; print('못 가게 된 자리 높이',sorted({k[0]+O[1] for k in l_}))
print('낮은 자리',[(k[2]+O[0],k[0]+O[1],k[1]+O[2]) for k in l_ if k[0]+O[1]<3])
