from 걷 import *
import pickle
R=field(N); RV=field(V); pickle.dump((R,RV),open(H+'/_서는자리.pkl','wb'))
G=lambda p:(p[0]+OX,p[2]+OY,p[1]+OZ)
s=[(3150-OX,3212-OZ,f) for f in R[3150-OX,3212-OZ]]; print('출발',s,R.get((3150-OX,3225-OZ)))
s=s[0]
for nm,j,dr in(('점프 됨',1.25,3.5),('점프 없이 0.6',.6,3.5),('되돌아올 수 있게 1.25/1.25',1.25,1.25)):
    for t,ban in (('아무 길',None),('낮은 길만(발 y<=93)',lambda v:v[2]>93.01-OY)):
        P=bfs(R,s,ban,j,dr); out=[]
        for a,x,z in(('다리1',3144,3219),('다리2',3154,3219),('광장 남',3150,3226),('서쪽 못 북',3168,3206),('굴 안',3186,3198),('굴 가운데',3229,3177),('동굴 끝',3270,3180),('동쪽 못 북',3293,3180),('호숫가',3312,3174)):
            q=near(P,x,z); out.append((a,[v[2]+OY for v in q][:3]))
        print(nm,t,len(P),out)
P=bfs(R,s,lambda v:v[2]>93.01-OY)
