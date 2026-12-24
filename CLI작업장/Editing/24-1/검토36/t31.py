from rvlib import *
s=S2('rv_31',26105,[31]); K_=31
try:
    a=s.join('pA'); b=s.join('pB'); pr('둘 입장',s.enter(31,a,b)); time.sleep(1.2); m=s.rooms[31]; g=Grid(s,31); a.grid=b.grid=g; a.solid=b.solid=1
    mv=lambda:s.has('if entity @e[type=interaction,tag=q31,tag=mv]')
    def die(lv,j): t=s.ask(s.IN+f'run data get entity @e[type=interaction,tag=q31,tag=g{lv},tag=i{j},limit=1] Pos'); M=re.search(r'\[(-?[\d.]+)d, (-?[\d.]+)d, (-?[\d.]+)d\]',t); return (float(M[1])-256,float(M[3])-31*256) if M else None
    ups=lambda lv,j:[s.score(f'@e[type=interaction,tag=q31,tag=g{lv},tag=i{j},limit=1]',o) for o in('bt_m0','bt_m1','bt_m2')]
    A,e=m.st[0]; d=m.D[0]; X,Z=die(1,0); pr('주사위',(X,Z),ups(1,0),'칸 크기 방 z',A)
    ID={q.name:(q.ids(256+X,64,31*256+Z) or [0])[-1] for q in(a,b)}; idq=lambda q,x,z:ID[q.name]; pr(ID)
    # ① 두 사람이 다른 면에서 동시에
    s.put(a,31,X,Z-1.7); s.put(b,31,X-1.7,Z); time.sleep(.3); i=idq(a,X,Z); a.hit(i); b.hit(idq(b,X,Z)); time.sleep(1); pr('① 둘이 다른 면 동시 누름 → 자리',die(1,0),ups(1,0),'구르는 중 표',mv())
    # ② 굴러오는 자리에 사람
    X,Z=die(1,0); s.put(a,31,X,Z-1.7); s.put(b,31,X,Z+1.5); time.sleep(.3); a.hit(idq(a,X,Z)); time.sleep(1); pr('② 앞에 사람 → 자리',die(1,0),(X,Z)); s.put(b,31,X,Z+2.99); time.sleep(.2); a.hit(idq(a,X,Z)); time.sleep(1.); pr('   사람이 칸 끝에 걸침(2.99) →',die(1,0),'B',s.rel(b,31)); X,Z=die(1,0); s.put(a,31,X,Z-1.7); s.put(b,31,X,Z+3.25); time.sleep(.3); a.hit(idq(a,X,Z)); time.sleep(1); pr('   칸 바깥(3.25, 몸 가장자리 2.95) →',die(1,0),'B',s.rel(b,31))
    # ③ 처음부터: 주사위 자리에 사람이 서 있음
    x0,z0=Q3.DXZ(d,A,tuple(d['주사위'][0][:2])); s.put(b,31,x0+.5,z0+.5); s.put(a,31,*m.rs[1]); time.sleep(2.8); pr('③ 되돌림 뒤 주사위',die(1,0),'집',(x0,z0),'B',s.rel(b,31)); s.wait(lambda:False,.1); 
    for x in(-1,0):
        for z in(-1,0):
            for y in(0,1): g.O[math.floor(x0)+x,y,math.floor(z0)+z]=FULL
    r=walk(b,31,[(x0+2.5,z0+.5)],t=2); pr('   B 걸어 나오기(+x)',r,s.rel(b,31)); s.put(b,31,x0+.5,z0+.5); r=walk(b,31,[(x0-2.5,z0+.5)],t=2); pr('   B 걸어 나오기(-x)',r,s.rel(b,31))
    # ④ 벽·판 밖으로 굴리기
    s.put(b,31,0,A+.5); n=[]
    for q in range(4):
        for _ in range(6):
            X,Z=die(1,0); dx,dz=Q.D4[q]; s.put(a,31,X-1.7*dx,Z-1.7*dz); a.hit(idq(a,X,Z)); time.sleep(.55)
        n.append(die(1,0))
    pr('④ 네 쪽으로 여섯 번씩: 멈춘 자리',n,'판 x',(-d['W'],d['W']),'z',(A+4,A+4+2*d['H']))
    # ⑤ 구르는 도중 되돌리기 (노란 판에 A, B 가 굴림)
    s.put(a,31,*m.rs[1]); X,Z=die(1,0); T=time.time()
    while time.time()-T<2.3:
        X,Z=die(1,0)
        for q in range(4):
            dx,dz=Q.D4[q]; s.to(b,31,X-1.7*dx,0,Z-1.7*dz); b.hit(idq(b,X,Z)); time.sleep(.02)
    time.sleep(1); X,Z=die(1,0); pr('⑤ 구르는 도중 되돌림: 자리',(X,Z),ups(1,0),'표',mv(),'그 자리 단단',s.blk(31,X-.5,0,Z-.5,'barrier')); cnt=sum(s.blk(31,x+.5,0,A+4+z+.5,'barrier') for x in range(-d['W'],d['W']) for z in range(2*d['H'])); pr('   판 위 단단한 칸 수(4여야)',cnt)
finally: s.stop()
