"""4호 2번 방을 접속자 물리로: 12틱 뛰기 16번이 되는지 — 옆으로 꺾는 뛰기가 몇 틱 걸리나"""
import types,math,sys; sys.argv=['x']; from 손님 import Bot
def run(path,sprint=True,edge=.95):
    b=Bot.__new__(Bot); b.pos=[.0,0.,.0]; b.v=[0,0,0]; b.wish=(0,0); b.sprint=sprint; b.jump=False; b.gr=True; b.lev=None; b.tx=lambda *a:None
    P=[(0,0)]+path; b.solid=lambda x,y,z:y==-1 and any(px-1<=x<px+1 and pz-1<=z<pz+1 for px,pz in P); t=0; land=[]; 
    for i in range(1,len(P)):
        T=P[i]; A=P[i-1]; dx,dz=T[0]-A[0],T[1]-A[1]; n=math.hypot(dx,dz); ux,uz=dx/n,dz/n; t0=t
        while t-t0<80:
            along=(b.pos[0]-A[0])*ux+(b.pos[2]-A[1])*uz; side=(b.pos[0]-A[0])*uz-(b.pos[2]-A[1])*ux
            on=b.gr and max(abs(b.pos[0]-T[0]),abs(b.pos[2]-T[1]))<1.3
            if on: break
            wx,wz=ux,uz
            if b.gr: b.jump=along>edge-1.25 and (along>.1 or b.v[0]*ux+b.v[2]*uz>.12)
            else:
                b.jump=False; r=(T[0]-b.pos[0])*ux+(T[1]-b.pos[2])*uz
                if r<.2: wx,wz=(0,0)
            if abs(side)>.35: wx,wz=wx-uz*math.copysign(.7,side),wz+ux*math.copysign(.7,side)
            b.wish=(wx,wz); b.tick(); t+=1
            if b.pos[1]<-2: return land,'떨어짐'
        b.jump=False; land.append(t-t0)
    return land,'성공'
import itertools
pth=[(3,0),(3,1),(3,2),(2,2),(1,2),(1,1),(2,1),(3,1),(3,2),(2,2),(1,2),(0,2),(0,3),(0,4),(1,4),(1,5)]; o=pth[0]
P=[(4*(x-o[0]),4*(y-o[1])) for x,y in pth[1:]]
for e in(.3,.6,.95,1.2): print('달려 뛰기, 뛰는 자리',e,run(P,True,e))
