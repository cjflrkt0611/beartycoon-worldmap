from 손님 import *
s=Srv('tz',25741,[12,15,20,19])
try:
    a=s.join('pA');b=s.join('pB')
    ent=lambda k:s.ask(f'execute in bt_shrine:room if entity @e[type=!player,x=0,y=0,z={k*256-60},dx=900,dy=200,dz=250]').strip().split(']: ')[-1][-60:]
    k=20; pr('20 함께',s.enter(k,a,b)); time.sleep(1.2); m=s.rooms[k]; aa,e_=m.st[0]; d=Q.J(20)[0]; f=lambda q:(2*q[0]-d['n']+1,0,aa+4+2*q[1]); A=d['답']
    s.to(b,k,0,0,aa+1); 
    for q in A[:5]: s.to(a,k,*f(q)); time.sleep(.1)
    pr('20: A가 다섯 판 감, 첫 판 사라짐',s.blk(k,2*A[0][0]-d['n'],-1,aa+3,'air')); s.to(b,k,0,-6,aa+9); time.sleep(.6); pr('   B가 떨어지면 A 자리',s.rel(a,k),'첫 판',not s.blk(k,2*A[0][0]-d['n'],-1,aa+3,'air')); s.ask('scoreboard players set pA bt_quit 1','scoreboard players set pB bt_quit 1'); time.sleep(1); pr('   비움 뒤 남은 것(시험 실패=없음)',ent(k),'잡힌 청크',s.ask('execute in bt_shrine:room run forceload query').strip()[-80:])
    k=15; pr('15',s.enter(k,a)); time.sleep(1.2); m=s.rooms[k]; aa,e_=m.st[0]; a.solid=s.solidfn(k); d=Q.J(15)[0]; seg=lambda S:Q.seg(aa,S); cl=[0,0,0]
    def walls():
        for i,j,c,o in d['돌문']:
            for S,on in((('H',i-1,j),1),(('H',i,j),1),(('V',i,j-1),0),(('V',i,j),0)):
                x0,z0,x1,z1=seg(S); v=(cl[c]^o)==on
                for x in range(x0,x1+1):
                    for z in range(z0,z1+1):
                        for y in range(4): a.solid.O[x,y,z]=bool(v)
    walls(); C=lambda c:(-10+4*c[0]+.5,aa+4+4*c[1]+.5); pad={(i,j):c for i,j,c in d['발판']}; s.to(a,k,C(d['들'])[0],0,aa+1); a.v=[0,0,0]; a.phys=True; time.sleep(.2); bad=None; t0=time.time()
    def go(x,z,T=2.5,r=.15):
        e=time.time()
        while time.time()-e<T:
            dx,dz=256+x-a.pos[0],k*256+z-a.pos[2]
            if math.hypot(dx,dz)<r+.1: a.wish=(0,0); return True
            a.wish=(dx if abs(dx)>r else 0,dz if abs(dz)>r else 0); time.sleep(.01)
        a.wish=(0,0); return False
    P=d['답']; pb=0
    # 발판 칸은 귀퉁이로 비켜 지나가고, 밟을 때만 가운데로
    for (c,bb),(c2,b2) in zip([[d['들'],0]]+P,P):
        x,z=C(c2); off=1.0 if tuple(c2) in pad else 0
        if bb!=b2: ok=go(x,z); time.sleep(.12); cl[pad[tuple(c2)]]^=1; walls(); ok&=go(x+off,z)
        else:
            x0,z0=C(c); ok=True
            if off or tuple(c) in pad:      # 귀퉁이 길
                if c2[0]!=c[0]: s_=1.0; ok=go(a.pos[0]-256,z0+s_)and go(x+off,z+s_)and go(x+off,z)
                else: ok=go(x0+1.0,a.pos[2]-k*256)and go(x+1.0,z)and (off or go(x,z))
            else: ok=go(x,z)
        if not ok: bad=(c,c2,bb,b2,s.rel(a,k)); break
    pr('15 걸어서',len(P),'걸음','막힘' if bad else '끝 칸까지',bad,round(time.time()-t0),'초',s.rel(a,k)); go(C(d['날'])[0],e_-.5,4); time.sleep(.4); pr('   단계',s.st(k)); a.phys=False; s.ask('scoreboard players set pA bt_quit 1'); time.sleep(1)
    k=19; pr('19',s.enter(k,a)); time.sleep(1.2); D=Q.J(19); m=s.rooms[k]
    for lv,(aa,e_) in enumerate(m.st,1):
        r=[]
        for i,p in enumerate(D[lv-1]):
            ex,ez=p['눈'];X,Y,Z=p['가운데']; s.ask(f'execute in bt_shrine:room run tp pA {256+ex+.5} 64 {k*256+aa+ez+.4} facing {256+X} {64+Y} {k*256+aa+Z}'); time.sleep(2.2); r.append('ok' in s.ask(f'execute in bt_shrine:room run data get entity @e[type=marker,tag=k19,tag=g{lv},tag=i{i},limit=1,x=256,y=64,z={k*256},distance=..115] Tags'))
        pr('19',lv,'0.64칸 비켜서도 됨',r,'단계',s.st(k))
finally: s.stop()
