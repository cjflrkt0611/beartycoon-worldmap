from 가짜손님 import *
s=Srv(sys.argv[2],25601); K=s.K
try:
    print('서버',round(time.time()-s.t0)); a=s.join('sonA'); s.ask('gamemode survival sonA'); print('gm',s.gm('sonA'))
    print('입장',s.enter(a,2),'안에서 모드(2=모험)',s.gm('sonA')); time.sleep(1); import collections as cc; print('개체',cc.Counter(t for t,_ in a.ents.values()),ITYPE,a.pos,a.alive,a.bar[-1:]); T=b''.join(b for t,b in a.bar if isinstance(t,float)).decode('utf8','replace'); print('입구 안내에 나온 초',re.findall(r'(\d)초 뒤',T))
    D=K.B.판(); b=D[0]; z0=K.B.STG[0][1]; c2=s.core(2); O=lambda c,b=b,z0=z0:(256+K.B.cell(b,z0,c)[0]+.5,512+K.B.cell(b,z0,c)[1]+.5)
    s.wait(lambda:sum(1 for t,_ in a.ents.values() if t==ITYPE)>40); print('보이는 누름칸',sum(1 for t,_ in a.ents.values() if t==ITYPE)); sol=[tuple(c) for c in b['풀이'][0]]; c=sol[0]; x,z=O(c); s.ask(f'execute in bt_shrine:room run tp sonA {x} 64 {z-1.5}'); time.sleep(.5)
    B=lambda:s.score(c2,'bt_b'); print('시작 초',B()); a.click(x,z); time.sleep(.8); print('한 번 누름 →',B(),'(17이면 한 번만 처리)')
    a.click(x,z); time.sleep(.6); print('다시 누름(거두기) →',B()); a.click(x,z); time.sleep(.2); a.click(x,z); time.sleep(.6); print('누르고 0.2초 길게(클라이언트가 4틱 뒤 되풀이) →',B(),'(18이면 놓였다 바로 거둬짐)')
    r=[]
    for i in range(10): a.click(x,z); time.sleep(.35); r.append(B())
    print('열 번 이어 누름',r)
    # 푼 사람이 짐이 가득
    s.ask('gamemode adventure sonA','give sonA stone 2304','item replace entity sonA weapon.offhand with stone 64'); s.ask(f'execute in bt_shrine:room run tp sonA 256 69 {512+s.rooms[2].za+1+8.5}'); print('증표판 → 입구',s.wait(lambda:not s.dim('sonA'))); time.sleep(.6); print('증표 수:',s.ask('clear sonA minecraft:echo_shard 0').strip()[-90:],'| 기록',s.score('sonA','bt_done2')); print('던전에 떨어진 증표:',s.ask('execute in bt_shrine:room run data get entity @e[type=item,limit=1] Item').strip()[-160:],'| 입구 쪽:',s.ask('execute in overworld positioned 100 -60 9 run data get entity @e[type=item,distance=..20,limit=1] Item').strip()[-120:]); print('돌아온 모드(0=생존)',s.gm('sonA'))
    # 구경 모드·창조 모드
    s.ask('clear sonA','gamemode spectator sonA'); print('구경 모드 원판 6초',s.wait(lambda:s.score('sonA','bt_room') is not None,0.1), s.enter(a,2) if False else ''); s.ask('tp sonA 100.5 -60 .5'); time.sleep(5); print('  들어감?',s.dim('sonA')); s.ask('gamemode creative sonA'); print('창조 모드 입장',s.wait(lambda:s.dim('sonA'),12),s.gm('sonA')); s.ask('scoreboard players set sonA bt_quit 1'); time.sleep(.6); print('  포기 뒤 모드(1=창조)',s.gm('sonA'))
    # 죽음
    s.ask('gamemode survival sonA'); time.sleep(3); print('재입장',s.enter(a,2)); time.sleep(1); s.ask('kill sonA'); time.sleep(1); a.tx(12,vi(0)); time.sleep(1.5); print('죽은 뒤',s.dim('sonA'),'모드',s.gm('sonA'),'방 기록',s.score('sonA','bt_room'))
    # 후렴과로 문 넘기
    time.sleep(.5); s.ask('scoreboard players reset sonA bt_w'); a.pos=None; time.sleep(1); print('재입장',s.enter(a,2),s.pos('sonA')); time.sleep(1); e=s.rooms[2].ends[0]; s.ask('give sonA chorus_fruit 64','item replace entity sonA weapon.mainhand with chorus_fruit 64'); s.ask('tick rate 80'); best=0; k=0; n0=a.tp
    t=time.time()
    while time.time()-t<28:
        s.ask(f'execute in bt_shrine:room run tp sonA 256 64 {512+e+1.0}'); a.use(); time.sleep(.75); p=s.pos('sonA'); k+=1
        if p and p[2]-512>best: best=p[2]-512
        if best>e+3: break
    print('후렴과',k,'번: 가장 멀리 z',round(best,2),'문 z',e+2,'→','문을 넘음' if best>e+3 else '못 넘음'); s.ask('tick rate 20')
finally: s.stop()
