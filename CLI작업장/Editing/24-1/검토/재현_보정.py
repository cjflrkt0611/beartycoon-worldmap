"""보정 뒤 진짜 접속자로: 짐 가득 증표, 끊긴 동안 멈춤, 풀면 바로 비움, 3초 안내"""
from 가짜손님 import *
s=Srv(sys.argv[2],25604); K=s.K; ok=lambda t,c,x='':print('통과' if c else '실패',t,x,flush=True)
T=lambda b:' '.join(q.decode('utf8','replace') if isinstance(q,bytes) else (''.join(e.decode('utf8','replace') if isinstance(e,bytes) else str(e) for e in q) if isinstance(q,tuple) else str(q)) for q in b.bar)
try:
    a=s.join('pA'); s.ask('gamemode survival pA'); a.bar.clear(); ok('2호 입장',s.enter(a,2)); ok('3초 안내부터 나옴','3초' in T(a),T(a)[:120]); time.sleep(1)
    s.ask(*[f'item replace entity pA container.{i} with minecraft:dirt 64' for i in range(36)],f'execute in bt_shrine:room run scoreboard players set {s.core(2)} bt_st 4'); za=s.rooms[2].za; s.ask(f'execute in bt_shrine:room run tp pA 256 69 {512+za+9.5}'); ok('제단 → 입구',s.wait(lambda:not s.dim('pA'),5),s.pos('pA')); ok('바로 비워짐',s.wait(lambda:s.score('#st_2_1','bt_s')==0,1)); time.sleep(.5)
    ok('짐이 가득 차도 증표가 입구 발밑에 있음','echo_shard' in s.ask('execute at pA run data get entity @e[type=item,distance=..4,limit=1] Item')); s.ask('clear pA minecraft:dirt'); time.sleep(2); print(s.ask('execute at pA run data get entity @e[type=item,distance=..6,limit=1]')[-500:],s.pos('pA')); ok('주우면 짐에 들어옴',s.wait(lambda:'echo_shard' in s.ask('data get entity pA Inventory'),6))
    s.ask('clear pA'); ok('1호 입장',s.enter(a,1)); time.sleep(1); c=s.core(1); s.ask('execute in bt_shrine:room run tp pA 256 64 278'); s.wait(lambda:s.score(c,'bt_st')==1); time.sleep(1); ok('발판 이름이 화면 아래에','가운데' in T(a),T(a)[-120:]); pc=lambda:(re.search(r'\[(-?[\d.]+d, -?[\d.]+d)',s.ask('execute in bt_shrine:room run data get entity @e[type=marker,tag=bt_pc,limit=1] Pos')) or [0,''])[1]
    a.close(); time.sleep(1.5); p0=pc(); time.sleep(6); p1=pc(); ok('끊긴 동안 조각이 멈춤',p0==p1 and p0,(p0,p1)); a=s.join('pA'); time.sleep(1); ok('돌아오면 이어 떨어짐',s.dim('pA') and s.wait(lambda:pc()!=p1,4)); s.ask('scoreboard players set pA bt_quit 1'); ok('포기 → 입구, 바로 비워짐',s.wait(lambda:not s.dim('pA') and s.score('#st_1_1','bt_s')==0,3))
finally: s.stop()
