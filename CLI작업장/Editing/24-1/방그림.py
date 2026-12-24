"""3~20호 단계마다 들어선 눈높이에서 본 그림. 인자: 번호 [눈높이]"""
import sys; from 사당방 import *; from PIL import Image; import 사당퍼즐 as Q, 사당퍼즐2
s=int(sys.argv[1]); h=float(sys.argv[2]) if len(sys.argv)>2 else 4.6; m=getattr(Q,f'room{s}')(); m.V=m.V.copy(); m.V[np.isin(m.V,[R('light',level=str(q),waterlogged='false') for q in range(16)]+[R('barrier')])]=AIR; o=[]
for a,e in m.st:
    E_=np.array([1.5,h,a+.2])-[.5,0,.5]; l=np.array([0,.3 if h>3 else 2.5,a+(e-a)*.62])-[.5,0,.5]; o.append(shot(m,E_,l,size=(560,420),fov=88,sunc=(0,0,0),amb=(.2,.22,.22),glow=.8,fog=((.05,.2,.25),70,.35)))
W_=Image.new('RGB',(560*len(o),420)); [W_.paste(q,(560*i,0)) for i,q in enumerate(o)]; W_.save(W/f'Preview/24-1/방_{s}.png')
