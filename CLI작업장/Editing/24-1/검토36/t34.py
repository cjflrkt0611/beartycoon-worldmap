from rvlib import *
s=S2('rv_34',26103,[34]); K_=34
try:
    a=s.join('pA'); b=s.join('pB'); pr('둘 입장',s.enter(34,a,b)); time.sleep(1.2); m=s.rooms[34]; g=Grid(s,34); a.grid=b.grid=g; a.solid=b.solid=1
    A,e=m.st[0]; d=m.D[0]; RL,JN,(p,sd),gg,dead,ge=Q3.rails34(d,A); jn=lambda l:[s.score(f'@e[type=marker,tag=k34,tag=jn,tag=g{l},tag=i{j},limit=1]','bt_v') for j in range(len(m.D[l-1]['갈림']))]; run=lambda:'run' in s.ask(s.IN+f'run tag {s.core(34)} list').split('tags:')[-1]; gems=lambda l:s.ask(s.IN+f'run execute if entity @e[type=block_display,tag=gm{l},tag=got]').strip()[-30:]; sl=lambda q:s.tag(q,'bt_sl'); cart=lambda l:re.search(r'\[(.*?)\]',s.ask(s.IN+f'run data get entity @e[type=block_display,tag=ct{l},limit=1] Pos'))
    pr('처음',jn(1),d['처음'],'출발칸',p,'끝',gg)
    # 동시 타기
    s.put(a,34,p[0]+.4,A+4.); s.put(b,34,p[0]+.6,A+4.); s.ask(s.IN+f'run tp pA {256+p[0]+.4} 64 {34*256+A+5.5}',s.IN+f'run tp pB {256+p[0]+.6} 64 {34*256+A+5.5}'); time.sleep(1.5); pr('동시에 금빛 판: 탄 사람',sl(a),sl(b),'달림',run())
    # 달리는 중 기둥 누르기 / 포기
    s.put(b,34,Q3.bx(0)+.5,A+1.9); i=b.ids(256+Q3.bx(0)+.5,64,34*256+A+3.5); v=jn(1); b.hit(i[-1]) if i else pr('기둥 못 찾음'); time.sleep(.5); pr('달리는 중 누르면 안 바뀜',jn(1)==v or (v,jn(1)))
    s.ask('scoreboard players set pA bt_quit 1'); time.sleep(1.2); pr('포기: 밖',not s.dim('pA'),'달림 표',run(),'갈림길',jn(1),'보석',gems(1),'pA 표',s.ask('tag pA list').strip()[-40:])
    # B 끊김(혼자)
    s.put(b,34,p[0]+.5,A+5.5); time.sleep(2.5); pr('B 탐',sl(b),run()); b.drop(); time.sleep(3); b=s.join('pB'); b.grid=g; b.solid=1; time.sleep(1); pr('혼자 끊겼다 옴: 안',s.dim('pB'),'탄 표',sl(b),'달림',run(),'자리',s.rel(b,34)); s.wait(lambda:not sl(b),25); time.sleep(.5); pr('   끝난 뒤 자리',s.rel(b,34),'달림',run(),'갈림길',jn(1),'썰매 수',s.ask(s.IN+'run execute if entity @e[tag=sl34]').strip()[-20:])
    # 둘: B 타는 중 끊김, A 남음
    pr('A 다시',s.enter(34,a)); time.sleep(1); same=s.score('pA','bt_room')==s.score('pB','bt_room'); pr('같은 던전?',same,s.score('pA','bt_room'))
finally: s.stop()
