"""(읽기만) 8호 묘실 층도: .=빈칸 #=꽉 찬 칸 o=모양 있는 칸, 대문자 R=이번에 되돌린 칸(꽉 참) r=되돌린 칸(빔)"""
from cm import *
d=np.load(WS/'Editing/23-0/철거_목록.npz'); M={tuple(t) for t in d['c'][(d['c'][:,0]>=2125)&(d['c'][:,0]<=2205)&(d['c'][:,2]>=2690)&(d['c'][:,2]<=2760)].tolist()}
x0,x1,z0,z1=2128,2198,2712,2733; V=C.load_box(L.AR,x0,x1,z0,z1,-24,12)
for y in map(int,sys.argv[1:]):
    print('y',y,'x',x0,'~')
    for z in range(z0,z1):
        s=''
        for x in range(x0,x1):
            b=boxes(int(V[y+24,z-z0,x-x0])); f=b==((0,0,0,1,1,1),); m=(x,y,z) in M; s+=('R' if f else 'r') if m else ('#' if f else 'o' if b else '.')
        print(z,s)
nm=lambda x,y,z:io.REG.keys[V[y+24,z-z0,x-x0]][10:40]
for x in(2170,2171,2172,2177,2178,2179,2180): print(x,[(y,nm(x,y,2722),(x,y,2722) in M) for y in(-21,-20,-19,-18)])
