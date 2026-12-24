from sn import *
class F(B2):
    def __init__(s): s.O={}; s.blind=False; s.wish=(0,1); s.sprint=False; s.jump=False; s.gr=True; s.v=[0,0,0]; s.alive=True
    def tx(s,*a): pass
ok={True:0,False:0}; N=400
import random
for sp in(True,False):
    for t in range(N):
        b=F(); b.solid=lambda x,y,z:y==-1 and z!=5; b.sprint=sp; b.pos=[.5,0,random.uniform(0,.5)]; T=[]
        for _ in range(60): b.tick(); T.append((round(b.pos[2],3),round(b.pos[1],3)))
        ok[sp]+=b.pos[1]>-.5
        if t==0: print(sp,[q for q in T if 4.9<q[0]<6.6])
print('한 줄 틈을 건넌 비율 달리기/걷기',ok[True]/N,ok[False]/N)
