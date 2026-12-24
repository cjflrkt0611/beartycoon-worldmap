from rvlib import *
import random
s=S2('rv_35',26116,[35,30]); Z=time.time(); random.seed(3)
try:
    a=s.join('pA'); b=s.join('pB'); pr('35 입장',s.enter(35,a,b)); time.sleep(1.2); g=Grid(s,35); a.grid=b.grid=g; a.solid=b.solid=1; m=s.rooms[35]
    for lv in(1,2,3):
        A,e=m.st[lv-1]; d=m.D[lv-1]; s.lvl(35,lv); G_=Q3.lines35(d); x0=Q3.X35(d); S=len(G_); out=0; T=time.time(); s.put(a,35,x0+d['간격']*d['들']+1.5,A+2.); a.phys=True; a.nojump=False; a.jump=False; seen=set()
        # 벽을 마구 비비며 달리기(진행 방향으로 치우친 무작위)
        while time.time()-T<14:
            t=random.random()*2*math.pi; a.sprint=random.random()<.7; a.wish=(math.cos(t),math.sin(t)+.25); time.sleep(random.uniform(.15,.5)); p=rl(a,35); i,j=math.floor(p[0])-x0,math.floor(p[2])-A-3; seen.add((i,j))
            if p[1]>.01 or (0<=i<S and 0<=j<S and G_[i,j]): out+=1
            if s.st(35)!=lv: break
        a.wish=(0,0); a.phys=False; pr(35,lv,'벽 속·벽 위에 있던 때',out,'다닌 칸',len(seen),'서버',s.rel(a,35),'단계',s.st(35))
    s.ask('scoreboard players set pA bt_quit 1','scoreboard players set pB bt_quit 1'); time.sleep(.8); pr('30 입장',s.enter(30,a,b)); time.sleep(1); g=Grid(s,30); a.grid=b.grid=g; m=s.rooms[30]; A,e=m.st[0]; d=m.D[0]; ro=lambda:s.score(s.core(30),'bt_ro'); c=next(q for q in d['쪽'] if q[4]); x,z=Q3.KX[c[0]],Q3.KZ(A,c[1])
    s.put(b,30,x-.5,z+1.5); time.sleep(.3); pr('돌림',ro()); s.put(a,30,0,A+5,-9); time.sleep(.5); pr('A 만 떨어짐: 돌림',ro(),s.rel(a,30)); s.put(b,30,0,A+5,-9); time.sleep(.5); pr('B 도 떨어짐: 돌림',ro(),s.rel(b,30))
    # 첫 섬이 막힌 화살 상태에서 다른 사람이 가만히 있을 때
    s.put(b,30,x-.5,z+1.5); time.sleep(.3); s.put(a,30,Q3.KX[d['들']]+.5,A+1.5); time.sleep(3.2); p=s.rel(a,30); s.put(a,30,p[0],p[2]+1); time.sleep(3.5); pr('B 가 푸른 칸 한 번 밟고 가만히: A 첫 섬에서 쏜 뒤',s.rel(a,30),'돌림',ro())
finally: s.stop()
