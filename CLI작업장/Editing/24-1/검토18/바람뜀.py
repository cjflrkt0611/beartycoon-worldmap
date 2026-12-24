"""8호: 공중 부양 7단으로 고리 사이를 건널 수 있나(클라이언트 물리 계산). 4호: 2칸 틈 뛰기 틱"""
import math
def fly(dx,dz,sprint):
    # 고리 가운데에서 위로: y<8 이면 바람(반지름 1.9 안), 벗어나면 풀림. 높이 다 찬 뒤 옆으로 출발
    x=z=0.;y=0.;vy=0.;vx=vz=0.;L=math.hypot(dx,dz);ux,uz=dx/L,dz/L;go=False;t=0;tf=None;top=0
    while t<400:
        t+=1; inw=(math.hypot(x,z)<=1.9 or math.hypot(x-dx,z-dz)<=1.9) and y<8
        if y>=7.5 or t>40: go=True
        a=(.026 if sprint else .02)*.98 if go else 0; vx+=ux*a;vz+=uz*a
        x+=vx;y+=vy;z+=vz; vx*=.91;vz*=.91
        vy=(vy+(.35-vy)*.2 if inw else vy-.08)*.98; top=max(top,y)
        d2=math.hypot(x-dx,z-dz)
        if go and d2<=1.9: return t,round(y,1),round(top,1)
        if y<-5: return '떨어짐',round(math.hypot(x,z),1)
print('부양 끝속도(칸/초)',round(.98*.07/(1-.784)*20,2))
for nm,d in(('바로 앞 5칸',(0,5)),('대각 6,5칸',(6,5)),('한 줄 건너뛰기 10칸',(0,10)),('옆 두 고리 12칸',(12,5))):
    for s in(0,1): print(nm,'달리기' if s else '걷기','→ (틱,그때 높이,꼭대기)',fly(*d,s))
