"""27 한 칸 틈 달려 넘기(실제 걸음), 31 3번 방 한 줄만 메우고 넘기, 25 뗏목 가장자리, 33 엉뚱한 우리"""
from sn import *
s=S2('t8',25808,[25,27,31],2)
try:
    a=s.join('pA'); k=27; pr('입장',s.enter(k,a)); time.sleep(1.2); m=s.rooms[k]
    for lv in(1,2):
        s.lvl(k,lv); A,e=m.st[lv-1]; zc=A+14; r=[]
        for nm_,x in(('오른쪽 안 자리 → 문 쪽',-7),('왼쪽 안 자리 → 문 쪽',7)):
            n=0
            for t in range(8):
                s.lvl(k,lv); X=x+.5*(t%3)-.5; s.go(a,k,X,zc+5.8,sprint=True); s.run(a,k,[(X,e-.6)],2,.4); time.sleep(.3); a.phys=False; n+=s.st(k)==lv+1; time.sleep(.2)
            r.append((nm_,f'{n}/8'))
        s.lvl(k,lv); n=0
        for t in range(8): X=-6+.4*(t%3); s.go(a,k,X,A+.6,sprint=True); s.run(a,k,[(X,zc-7)],2,.4); time.sleep(.3); a.phys=False; q=s.rel(a,k); n+=q[2]>A+4 and q[1]>-.5
        r.append(('처음 자리 → 오른쪽 앞 자리',f'{n}/8')); pr(27,lv,'바늘 없이 한 칸 틈 달려 넘기',r)
    def out(): a.phys=False; s.ask('scoreboard players set pA bt_quit 1'); s.wait(lambda:not s.dim('pA'),6); time.sleep(.8)
    out(); k=31; pr('입장',s.enter(k,a)); time.sleep(1.2); m=s.rooms[k]; s.lvl(k,3); A,e=m.st[2]; d=m.D[2]; h=d['W']//2; s.to(a,k,0,0,A); time.sleep(.8)
    b=(5,2); P=[((5,2),0),((5,3),0)]          # 바위 하나만 두 번 밀어 앞줄 메움
    for c,q in P:
        dx,dz=Q.D4[q]; s.to(a,k,c[0]-dx-h+.5,0,A+4.5+c[1]-dz); time.sleep(.2); i=a.ids(256+c[0]-h+.5,64,k*256+A+4.5+c[1]); i and a.hit(i[-1]); time.sleep(.5)
    pr(31,'앞줄 디딤돌',s.blk(k,5-h,-1,A+8,'cobblestone')); n=0
    for t in range(8):
        s.lvl(k,3); X=5-h+.5; s.go(a,k,X,A+4.4,sprint=True); s.run(a,k,[(X,A+11.5)],2,.4); time.sleep(.2); a.phys=False; q=s.rel(a,k); n+=q[2]>A+9.6 or s.st(k)==4; time.sleep(.1)
    pr('  3번 방: 바위 하나(두 번 밀기)만으로 건너감',f'{n}/8'); out()
    k=25; pr('입장',s.enter(k,a)); time.sleep(1.2); m=s.rooms[k]; A,e=m.st[0]; d=m.D[0]; x0,z0,x1,z1=Q2.raft(A,e,d['R'],[1,-1],[1,0]); C=s.core(k); Y=Q2.HY(d['처음'])
    for nm_,x in(('가운데',x0+2),('가장자리(발은 걸치고 몸 가운데는 밖)',x1+1.2)):
        s.wait(lambda:s.score(C,'bt_g')==0,5); s.ask(IN+f'as {C} at @s run function bt_shrine:s25/reset1'); time.sleep(.3); s.to(a,k,x,Y,z0+2.); s.ask(IN+'run scoreboard players set #n bt_s 2',IN+f'as {C} at @s run function bt_shrine:s25/set'); s.wait(lambda:s.score(C,'bt_g')>3,6); on='bt_sl' in s.tags('pA'); s.wait(lambda:s.score(C,'bt_g')==0,5); pr(25,'뗏목',nm_,'함께 탐',on,s.rel(a,k))
    out()
finally: s.stop()
