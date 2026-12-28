"""분수 앞 → 우물 둘레까지 걸어서 닿는지(문은 열림), 안뜰 그림"""
from 공 import *
import inspect
b=(3080,3270,3190,3290,80,150); V=rdw(*b); O=(b[0],b[4],b[2]); nm=names(V)
W=walk(V,(91-O[1],3245-O[2],3114-O[0])); D=W[0]; print('닿는 칸',int((D>=0).sum()))
for r,t in((4,'우물 둘레 4칸'),(2,'우물 테 위')):
    q=[(int(x),int(y),int(z),int(D[y-O[1],z-O[2],x-O[0]])) for x in range(3228-r,3229+r) for z in range(3231-r,3232+r) for y in range(122,130) if D[y-O[1],z-O[2],x-O[0]]>=0]; print(t,len(q),q[:6])
g=[(int(k[2]+O[0]),int(k[0]+O[1]),int(k[1]+O[2]),nm[tuple(k)]) for k in np.argwhere(np.char.find(nm,'_door')>=0) if k[2]+O[0]>3190]; 
for d in g:
    k=(d[1]-O[1],d[2]-O[2],d[0]-O[0]); a=[int(D[k[0],k[1]+dz,k[2]+dx]) for dz,dx in((0,0),(0,1),(0,-1),(1,0),(-1,0)) if 0<=k[1]+dz<D.shape[1] and 0<=k[2]+dx<D.shape[2]]
    if max(a)>=0 or True: print(d,'닿음',a) if d[1]<130 else None
eyes(V,O,[('안뜰에서 우물',(3233.5,127.6,3237.5),(3228,125,3231),80),('우물 위에서',(3231.5,131.5,3228),(3228,124,3231),80),('회관 동쪽 밖',(3262,132,3231),(3240,126,3231),70),('회관 위에서',(3250,149,3262),(3228,124,3231),70)],'_우물안뜰.png')
