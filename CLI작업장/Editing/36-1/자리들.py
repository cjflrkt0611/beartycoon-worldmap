"""광산 여덟 곳의 지금 모습: 눈높이 네 방향 + 위 그림(읽기만). python 자리들.py 광3"""
import sys; _W=sys.argv[1]
from 틀 import *
P={'광1':(3243,90,3238),'광3':(1134,-8,2517),'광5':(1128,115,1215),'광6':(5030,45,1990),'광7':(4048,-14,505),'광8':(3318,-7,5210),'광9':(1874,-5,4467),'광10':(2861,-3,1363)}
x,y,z=P[_W]; R=46; O=(x-R,max(-64,y-30),z-R); V=rdw(x-R,x+R+1,z-R,z+R+1,O[1],y+62); np.savez_compressed(f'_{_W}.npz',V=V); h=hmap(V,O)
if _W!='광1':
    topmap(V,O,f'_{_W}위.png',7,10); L=[]
    for t,(a,b) in {'남에서':(0,1),'동에서':(1,0),'북에서':(0,-1),'서에서':(-1,0)}.items():
        ex,ez=x+a*26,z+b*26; g=int(h[ez-O[2],ex-O[0]]); L.append((_W+' '+t,(ex,max(g+2.6,y+2.6),ez),(x,y+4,z),75))
    찍기(V,O,L,f'_{_W}눈.png')
    print(_W,'가운데 높이',int(h[R,R])); q=range(-28,29,4); print('z\\x   '+' '.join(f'{i:4d}' for i in q)); [print(f'{j:4d}  '+' '.join(f'{int(h[R+j,R+i]):4d}' for i in q)) for j in q]
    t=names(np.take_along_axis(V,(h-O[1])[None],0)[0]); print(collections.Counter(t[R-24:R+25,R-24:R+25].ravel().tolist()).most_common(9))
    w=names(V)[:, R-24:R+25,R-24:R+25]; print('물',int((w=='water').sum()))
