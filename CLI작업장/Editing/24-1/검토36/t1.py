from rvlib import *
s=S2('rv_1',26114,[1,12,13])
try:
    a=s.join('pA'); b=s.join('pB'); pr('1호 입장',s.enter(1,a,b)); time.sleep(1.2); C=s.core(1); s.put(a,1,0,22); time.sleep(.5); s.put(a,1,0,19); pr('시작 단계',s.st(1)); ln=lambda:s.score(C,'bt_ln')
    def fill(rows): s.ask(*[s.IN+f'run fill {256-5} {64+r} {256+39} {256+4} {64+r} {256+39} minecraft:red_concrete' for r in rows])
    s.put(a,1,2.2,16); 
    def drop(): 
        s.put(b,1,0,20.); time.sleep(4.5); s.put(b,1,0,16)
    fill([0,1,2]); drop(); pr('세 줄 지운 뒤',ln(),'단계',s.st(1)); fill([0,1,2]); drop(); pr('여섯 줄',ln(),s.st(1),'등불',[s.blk(1,9,y,39,'sea_lantern') for y in range(1,9)])
    # 여섯 줄에서 꽉 참
    s.ask(s.IN+f'run fill {256-5} {64} {256+39} {256+2} {64+16} {256+39} minecraft:red_concrete'); time.sleep(.2); drop(); pr('꽉 참 뒤',ln(),'단계',s.st(1),'등불',sum(s.blk(1,9,y,39,'sea_lantern') for y in range(1,9)))
    s.ask(s.IN+f'run scoreboard players set {C} bt_ln 6'); fill([0]); drop(); pr('일곱째 줄',ln(),'단계',s.st(1),'다리',s.blk(1,0,-1,33,'sea_lantern'))
    s.put(a,1,0,51.5,5); time.sleep(.8); pr('증표',s.score('pA','bt_done1'),'밖',not s.dim('pA'))
    s.ask('scoreboard players set pB bt_quit 1'); time.sleep(.8)
    # 13호 두 번 누르는 빠르기 (2번 방, 손잡이 1번: +1,0,-2 → 처음 (7,4,3) 한 번만 됨 → 손잡이 2번 +1,-2 도 한 번 … 3번 방 4번 손잡이 -1,+2: (8,2,0)→(7,4)→(6,6)→(5,8))
    pr('13호',s.enter(13,a)); time.sleep(1); s.lvl(13,3); s.ask(s.IN+f'run scoreboard players set {s.core(13)} bt_l 8',s.IN+f'run scoreboard players set {s.core(13)} bt_r 2',s.IN+f'run scoreboard players set {s.core(13)} bt_g 0'); A=s.rooms[13].st[2][0]; W=lambda:[s.score(s.core(13),o) for o in Q3.WT[:3]]
    for gap in(.15,.25,.33,.45):
        s.put(a,13,Q3.bx(5)+.5,A+1.9); i=a.ids(256+Q3.bx(5)+.5,64,13*256+A+3.5); a.hit(i[-1]); time.sleep(1.); s.put(a,13,Q3.bx(3)+.5,A+1.9); i=a.ids(256+Q3.bx(3)+.5,64,13*256+A+3.5); w=W(); [(a.hit(i[-1]),time.sleep(gap)) for _ in range(3)]; time.sleep(.5); pr(f'같은 손잡이를 {gap}초마다 세 번: {w} → {W()} (세 번 다 되면 [5, 8, 0])')
    s.ask('scoreboard players set pA bt_quit 1'); time.sleep(.6)
    # 12호: 미끄러지는 길에 사람
    pr('12호',s.enter(12,a,b)); time.sleep(1); m=s.rooms[12]; A,e=m.st[0]; d=m.D[0]; h=3; P=lambda c:(c[0]-h+.5,A+3.5+c[1]); c=d['덩이'][1]; X,Z=P(c); i=a.ids(256+X,64,12*256+Z); s.put(b,12,*P((0,2))); s.put(a,12,X+1,Z); time.sleep(.2); a.hit(i[-1]); time.sleep(1.2); bx=[(x,r) for x in range(7) for r in range(7) if s.blk(12,P((x,r))[0],0,P((x,r))[1],'packed_ice')]; pr('덩이 자리',bx,'길 끝에 서 있던 B',s.rel(b,12),'체력',re.findall(r'([\d.]+)f',s.ask('data get entity pB Health'))[-1:]); 
    g=Grid(s,12); b.grid=g; b.solid=1; [g.O.__setitem__((math.floor(P(q)[0]),y,math.floor(P(q)[1])),FULL if q in bx else []) for q in [(x,r) for x in range(7) for r in range(7)] if list(q) not in d['벽'] for y in(0,1)]; pr('   B 걸어 나오기',walk(b,12,[P((0,1))],t=2),s.rel(b,12))
finally: s.stop()
