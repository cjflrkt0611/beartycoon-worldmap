from 가짜손님 import *
s=Srv(sys.argv[2],25602); K=s.K
try:
    print('서버',round(time.time()-s.t0)); a,b,c=[s.join(n) for n in('pA','pB','pC')]; s.ask('gamemode survival @a')
    s.ask('tp pA .5 -60 .5','tp pB 100.5 -60 .5','tp pC 1.5 -60 .5'); print('같은 틱에 두 원판(A·C는 1호 함께, B는 2호)',s.wait(lambda:all(s.dim(n) for n in('pA','pB','pC')),12),[s.pos(n) for n in('pA','pB','pC')])
    R=lambda n,x,y,z,k=1,sl=1:s.ask(f'execute in bt_shrine:room run tp {n} {sl*256+x} {64+y} {k*256+z}'); c1=s.core(1)
    R('pA',0,0,22); time.sleep(.5); print('시작',s.score(c1,'bt_st'))
    # 왼쪽 판 가장자리·두 사람이 왼쪽·오른쪽에 함께
    pc=lambda:float(re.search(r'\[(-?[\d.]+)d',s.ask('execute in bt_shrine:room run data get entity @e[type=marker,tag=bt_pc,x=256,y=64,z=295,distance=..40,limit=1] Pos'))[1])
    R('pA',-.5,0,22); x0=pc(); R('pA',1.05,0,21.5); time.sleep(.12); R('pA',0,0,22); time.sleep(.2); print('왼쪽 판 가장자리 짧게 → 옮긴 칸',pc()-x0); x0=pc(); s.ask('execute in bt_shrine:room run tp pA 258 64 278','execute in bt_shrine:room run tp pC 254 64 278'); time.sleep(1.2); print('왼쪽·오른쪽 함께 1.2초 → 옮긴 칸',pc()-x0); R('pA',0,0,22); R('pC',0,0,10)
    # 투명 벽 밖으로 나갔을 때, 도착 자리 아래로
    # 둘 다 끊긴 동안 조각이 계속 떨어지나
    cnt=lambda:sum(1 for _ in re.finditer('칸_',s.ask(*[f'execute in bt_shrine:room unless block {256+x} {64+y} 295 minecraft:air run say 칸_{x}_{y}' for x in range(-5,5) for y in range(18)])))
    s.ask(f'execute in bt_shrine:room run scoreboard players set {c1} bt_ln 7'); n0=cnt(); a.close(); c.close(); time.sleep(1); s.ask('tick rate 60'); time.sleep(14); n1=cnt(); s.ask('tick rate 20'); print('둘 다 끊긴 42초(빨리 돌림) 동안 놀이판 칸',n0,'→',n1,'지운 줄(7이던 것)',s.score(c1,'bt_ln'),'방 상태',s.score('#st_1_1','bt_s'))
    a=s.join('pA'); time.sleep(1); print('1분 안에 돌아옴: 방 안',s.dim('pA'),'모드',s.gm('pA')); 
    a.close(); time.sleep(1); s.ask('tick rate 200'); s.wait(lambda:s.score('#st_1_1','bt_s')==0,15); s.ask('tick rate 20'); print('1분 넘김: 방 상태',s.score('#st_1_1','bt_s')); a=s.join('pA'); time.sleep(1.5); print('  돌아온 사람: 방 안',s.dim('pA'),s.pos('pA'),'모드(0)',s.gm('pA'),'방 기록',s.score('pA','bt_room'))
    # 비운 자리를 다른 사람이 쓰는 중에 pC 돌아옴
    s.ask('tp pA .5 -60 .5'); print('pA 다시 입장',s.wait(lambda:s.dim('pA'),12)); c=s.join('pC'); time.sleep(1.5); print('  옛 칸 주인 pC 돌아옴: 방 안',s.dim('pC'),s.pos('pC'),'모드',s.gm('pC'))
    # 던전 안에서 구경 모드로 바뀐 사람이 남의 방·제단으로
    s.ask('scoreboard players set pB bt_quit 1'); time.sleep(.5); print('B 포기 뒤 모드',s.gm('pB'),s.pos('pB')); 
    # 도로 나간 뒤 방이 몇 초 잡혀 있나
    t=time.time(); print('나간 뒤 비우기까지(틱)',s.wait(lambda:s.score('#st_2_1','bt_s')==0,3),'idle',s.score('#idle_2_1','bt_s'))
    # 다른 순간이동(다른 명령)으로 방을 떠났다 바로 돌아오기: 모드
    print('틱 시간',re.findall(r'Average time per tick: [\d.]+ms',s.ask('tick query')))
finally: s.stop()
