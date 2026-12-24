from 손님 import *
s=Srv('tm',25731,[10,8,4,15,20])
try:
    a=s.join('pA'); 
    # 10호: 빠르게 누르기
    k=10; s.enter(k,a); time.sleep(1.2); m=s.rooms[k]; X,Z=m.dial[0][0]; s.to(a,k,X-1.5,0,Z+.5); e=a.ids(256+X+.5,64,k*256+Z+.5)[-1]; T=f'@e[type=interaction,tag=q10,tag=g1,tag=i0,x=256,y=64,z={k*256},distance=..115,limit=1]'
    for gap in(.4,.25,.2,.15): v0=s.score(T,'bt_v'); [ (a.hit(e),time.sleep(gap)) for _ in range(8)]; time.sleep(.5); pr('10호 다이얼 8번 누름, 간격',gap,'초 → 오른 수',(s.score(T,'bt_v')-v0)%10)
    s.ask('scoreboard players set pA bt_quit 1'); time.sleep(1); pr('포기 → 입구',not s.dim('pA')); s.enter(k,a); time.sleep(1); pr('다시 들어오면 다이얼',s.score(T,'bt_v'),'단계',s.st(k)); s.ask('scoreboard players set pA bt_quit 1'); time.sleep(1)
    # 8호: 실제로 바람 타기
    k=8; s.enter(k,a); time.sleep(1.2); m=s.rooms[k]; a.solid=s.solidfn(k)
    for lv in(1,2):
        aa,e_=m.st[lv-1]; g=Q.J(8)[lv-1]['길']; s.to(a,k,Q.WX[g[0]],0,aa+1.2); a.v=[0,0,0]; a.phys=True; time.sleep(.4); tg=[(Q.WX[i],aa+6+5*r) for r,i in enumerate(g)]+[(0,e_)]; t0=time.time(); hi=[]
        for q,(x,z) in enumerate(tg):
            e=time.time(); up=q>0
            while time.time()-e<7:
                p=a.pos; dx,dz=256+x-p[0],k*256+z-p[2]; y=p[1]-64
                hold=q>0 and y<7.3 and math.hypot(256+tg[q-1][0]-p[0],k*256+tg[q-1][1]-p[2])<1.8 and up
                if y>=7.3: up=False
                a.sprint=False; a.wish=(0,0) if hold else (dx if abs(dx)>.3 else 0,dz if abs(dz)>.3 else 0)
                if math.hypot(dx,dz)<1.2: break
                time.sleep(.02)
            hi.append(round(a.pos[1]-64,1))
        a.wish=(0,0); time.sleep(.6); pr('8호',lv,'단계 바람 타고 건넘',s.st(k)==lv+1,'고리마다 높이',hi,round(time.time()-t0,1),'초',s.rel(a,k),'부양 남음',a.lev); a.phys=False
        if s.st(k)==lv: s.ask(f'execute in bt_shrine:room run scoreboard players set {s.core(k)} bt_st {lv+1}')
    s.ask('scoreboard players set pA bt_quit 1'); time.sleep(1)
    # 20호: 걸어서 답대로
    k=20; s.enter(k,a); time.sleep(1.2); m=s.rooms[k]; a.solid=s.solidfn(k)
    for lv in(1,2,3):
        aa,e_=m.st[lv-1]; d=Q.J(20)[lv-1]; f=lambda q:(2*q[0]-d['n']+1,aa+4+2*q[1]); x,z=f(d['답'][0]); s.to(a,k,x,0,aa+1.5); a.v=[0,0,0]; a.phys=True; time.sleep(.3); t0=time.time()
        for q in d['답']:
            x,z=f(q); e=time.time()
            while time.time()-e<3:
                dx,dz=256+x-a.pos[0],k*256+z-a.pos[2]
                if math.hypot(dx,dz)<.35: break
                a.wish=(dx if abs(dx)>.15 else 0,dz if abs(dz)>.15 else 0); time.sleep(.01)
        a.wish=(0,0); time.sleep(.5); pr('20호',lv,'걸어서 풀림',s.st(k)==lv+1,round(time.time()-t0,1),'초',s.rel(a,k)); a.phys=False
        if s.st(k)==lv: s.ask(f'execute in bt_shrine:room run scoreboard players set {s.core(k)} bt_st {lv+1}')
finally: s.stop()
