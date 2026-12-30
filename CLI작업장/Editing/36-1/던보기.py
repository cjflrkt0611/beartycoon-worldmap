"""던전 자리 둘레 살핌(정본은 읽기만): 바닥 높이 평면도 글자, 네 방향 눈높이. python 던보기.py 던N x y z [굴] [반지름]"""
import sys; n,x,y,z=sys.argv[1],*map(int,sys.argv[2:5]); cave='굴' in sys.argv; D=int(sys.argv[-1]) if sys.argv[-1].isdigit() and len(sys.argv)>5 else 14
from 틀 import *
R=44; O=(x-R,y-30,z-R); V=rdw(x-R,x+R+1,z-R,z+R+1,y-30,y+60); so=TT['air'][V]|TT['plant'][V]
def col(i,k):
    c=so[:,k-O[2],i-O[0]]; f=[h for h in range(1,len(c)-2) if c[h] and c[h+1] and not c[h-1]]; 
    if not f: return '  .'
    h=min(f,key=lambda q:abs(q+O[1]-y)); u=0
    while h+u<len(c) and c[h+u]: u+=1
    return f'{h+O[1]-y:3d}' if abs(h+O[1]-y)<30 else '  .'
q=range(-24,25,2); print(n,(x,y,z),'발 높이 차'); print('z\\x '+''.join(f'{i:3d}' for i in q)); [print(f'{k:4d}'+''.join(col(x+i,z+k) for i in q)) for k in q]
b=V[24:42,R-14:R+15,R-14:R+15]; print(collections.Counter(names(b[~so[24:42,R-14:R+15,R-14:R+15]]).tolist()).most_common(14))
L=[]
for t,(a,c) in {'남에서':(0,1),'동에서':(1,0),'북에서':(0,-1),'서에서':(-1,0)}.items():
    d=D
    while d>4:
        i,k=x+a*d-O[0],z+c*d-O[2]; h=[g for g in range(20,60) if so[g,k,i] and so[g+1,k,i] and not so[g-1,k,i]]
        if h: g=min(h,key=lambda g:abs(g-30)); 
        if h and abs(g-30)<12 and so[max(g+1,31):33,min(k,R):max(k,R)+1,min(i,R):max(i,R)+1].mean()>.9: break
        d-=1
    e=(x+a*d,(g+O[1]+1.7) if h else y+2,z+c*d); L.append((f'{n} {t} {d}',tuple(map(float,e)),(float(x),y+4.,float(z)),88))
찍기(V,O,L,f'_보_{n}.png',cave=cave,size=(640,400))
