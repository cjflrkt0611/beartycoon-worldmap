from 가짜손님 import *
s=Srv(sys.argv[2],25603); K=s.K
try:
    print('서버',round(time.time()-s.t0)); a=s.join('sonB'); s.ask('gamemode survival sonB'); print('입장',s.enter(a,2)); D=K.B.판(); c2=s.core(2); time.sleep(2)
    for k,(b,(a0,z0)) in enumerate(zip(D,K.B.STG),1):
        cs=[tuple(c) for p in b['풀이'] for c in p]; miss=0; n=0; t=time.time()
        for c in cs:
            x,z=256+K.B.cell(b,z0,c)[0]+.5,512+K.B.cell(b,z0,c)[1]+.5; s.ask(f'execute in bt_shrine:room run tp sonB {x} 64 {z}'); time.sleep(.12)
            if not s.wait(lambda:a.click(x,z),3): miss+=1
            n+=1
        r=s.wait(lambda:s.score(c2,'bt_st')==k+1,25); e=s.rooms[2].ends[k-1]; q=s.ask(*[f'execute in bt_shrine:room unless block {256+x} {64+y} {512+z} minecraft:air unless block {256+x} {64+y} {512+z} minecraft:light run say 막_{z}_' for z in range(e+1,e+7) for x in range(-2,2) for y in range(0,2)]); print(k,'번 방 진짜 손님 누름으로 풀림',r,'못 누른 칸',miss,'| 문',e+2,'| 통로에 남은 막힌 줄(눈·발 높이 4칸 폭)',{z:q.count(f'막_{z}_') for z in range(e+1,e+7) if f'막_{z}_' in q})
    # 후렴과(문 앞 e+1, 2호 1번 문을 다시 닫고)
    e=s.rooms[2].ends[0]; s.ask(f'execute in bt_shrine:room run fill 254 64 {512+e+2} 257 68 {512+e+2} light_blue_stained_glass',f'execute in bt_shrine:room run fill 254 64 546 257 68 546 smooth_basalt','item replace entity sonB weapon.mainhand with chorus_fruit 64','tick rate 80'); n=ov=far=0; t=time.time()
    while time.time()-t<20: 
        s.ask(f'execute in bt_shrine:room run tp sonB 256 64 {512+e+1.0}'); a.use(); time.sleep(.7); p=s.pos('sonB'); n+=1; zz=p[2]-512; ov+=zz>e+3; far+=zz>35
    print('후렴과',n,'번 중 문 넘음',ov,'그중 다음 방까지',far)
finally: s.stop()
