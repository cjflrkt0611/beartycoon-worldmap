"""34호 조종대에서 내려다본 그림(선로는 그림에만 돌판으로 그림) → Preview/24-1/방34_조종대.png"""
from 사당방 import *; from PIL import Image; import 사당퍼즐 as QQ, 사당퍼즐3 as Q3
m=QQ.room34(); print(m.V.shape,m.st,m.za); m.V=m.V.copy()
for D,(a,e) in zip(m.D,m.st):
    RL,JN,(s,sd),g,dead,ge=Q3.rails34(D,a)
    for x,z in RL: m.p(x,0,z,R('polished_blackstone_pressure_plate',powered='false')) if 0 else m.p(x,-1,z,R('polished_blackstone'))
    for j,(co,sm,b0,b1) in enumerate(JN): x,z=Q3.RAX(a,co); b=(b0,b1)[D['처음'][j]]; m.p(x+Q3.D4[b][0],-1,z+Q3.D4[b][1],R('pearlescent_froglight',axis='y'))
m.V[np.isin(m.V,[R('light',level=str(q),waterlogged='false') for q in range(16)]+[R('barrier')])]=AIR; o=[]
for i in(0,2):
    a,e=m.st[i]
    for E_,l,fv in(((0,11.62,a+5.6),(0,0,a+14),88),((0,1.62,a-1.5),(3,5,a+8),88),((-6,4,e-1),(0,8,a),88)): o.append(shot(m,np.array(E_)-.5,np.array(l)-.5,size=(640,440),fov=fv,sunc=(0,0,0),amb=(.2,.22,.22),glow=.8,fog=((.05,.2,.25),70,.35)))
W_=Image.new('RGB',(1920,880)); [W_.paste(q,(640*(i%3),440*(i//3))) for i,q in enumerate(o)]; W_.save(W/'Preview/24-1/방34_조종대.png')
