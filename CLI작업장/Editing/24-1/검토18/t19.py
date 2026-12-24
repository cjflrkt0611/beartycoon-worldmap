from 손님 import *
s=Srv('t19',25742,[19,12])
try:
    a=s.join('pA');b=s.join('pB'); k=19; pr('19',s.enter(k,a)); time.sleep(1.2); D=Q.J(19); m=s.rooms[k]
    for lv,(aa,e_) in enumerate(m.st,1):
        if s.st(k)!=lv: s.ask(f'execute in bt_shrine:room run scoreboard players set {s.core(k)} bt_st {lv}')
        r=[]
        for off in((1.0,0),(.5,.4)):
            for i,p in enumerate(D[lv-1]):
                ex,ez=p['눈'];X,Y,Z=p['가운데']; s.ask(f'execute in bt_shrine:room run tp pA {256+ex+off[0]} 64 {k*256+aa+ez+off[1]} facing {256+X} {64+Y} {k*256+aa+Z}'); time.sleep(2.); r.append((off,p['이름'],'"ok"' in s.ask(f'execute in bt_shrine:room run data get entity @e[type=marker,tag=k19,tag=g{lv},tag=i{i},limit=1,x=256,y=64,z={k*256},distance=..115] Tags')))
        pr('19',lv,r,'단계',s.st(k))
    s.ask('scoreboard players set pA bt_quit 1'); time.sleep(1.5); s.ask(f'execute in bt_shrine:room run forceload add 240 {k*256-16} 271 {k*256+110}'); time.sleep(2); pr('비운 뒤 남은 개체:',[l.split(']: ')[-1] for l in s.ask(f'execute in bt_shrine:room if entity @e[type=!player,x=200,y=0,z={k*256-60},dx=150,dy=200,dz=250]').splitlines() if 'Test' in l])
    # 12호: 다른 사람이 덩이 길에 서 있을 때 / 가둬지는지
    k=12; pr('12 함께',s.enter(k,a,b)); time.sleep(1.2); m=s.rooms[k]; aa,e_=m.st[0]; h=3; P=lambda c:(c[0]-h+.5,0,aa+3.5+c[1]); s.to(b,k,*P((2,2))); I=f'@e[type=interaction,tag=q12,tag=g1,tag=i1,limit=1,x=256,y=64,z={k*256},distance=..115]'; s.ask(f'execute in bt_shrine:room as {I} at @s run function bt_shrine:s12/go3'); time.sleep(1); pr('덩이가 지나간 자리에 선 B',s.rel(b,k),'얼음 (0,2)',s.blk(k,*P((0,2))[:1],1,P((0,2))[2],'packed_ice'),'B 자리 얼음',s.blk(k,*s.rel(b,k),'packed_ice'))
finally: s.stop()
