from rvlib import *
s=S2('rv_32',26102,[32]); Z=time.time(); K_=32
def gate(q,A,d,t=25):
    x0,z0=next((x0,z0) for c,x0,z0,*_ in d['문'] if c==q); return s.wait(lambda:s.blk(K_,x0,1,A+z0,'air'),t)
def solid_live(g,A,d):
    for q,x0,z0,x1,z1 in d['문']:
        op=s.blk(K_,x0,1,A+z0,'air')
        for x in range(x0,x1+1):
            for z in range(z0,z1+1):
                for y in range(3): g.O[x,y,A+z]=[] if op else FULL
try:
    a=s.join('pA'); b=s.join('pB'); pr('둘 입장',s.enter(32,a,b)); time.sleep(1.2); m=s.rooms[32]; g=Grid(s,32); a.grid=b.grid=g; a.solid=b.solid=1
    (A,e),(A2,e2),(A3,e3)=m.st; d=m.D[0]
    # ① 둘: 한 사람이 발판, 다른 사람이 문으로
    s.put(b,32,-9,A+5); time.sleep(.3); pr('B 발판에 서면 문 열림',gate(0,A,d,3)); solid_live(g,A,d); s.put(a,32,0,A+10); r=walk(a,32,[(0,A+14),(0,e-.4)]); time.sleep(.6); pr('A 메아리 없이 통과',r,'단계',s.st(32),'담긴 수',s.score('@e[type=marker,tag=eh1,limit=1]','bt_n'))
    time.sleep(.5); pr('  넘어간 뒤 문(B 는 아직 발판 위)',s.blk(32,0,1,A+12,'air')); s.put(b,32,0,A+8); time.sleep(1.5); pr('  B 가 문 앞으로 온 뒤 문',s.blk(32,0,1,A+12,'air'))
    s.put(b,32,-9,A+5); time.sleep(1.); pr('  B 가 다시 발판에 서면 문',s.blk(32,0,1,A+12,'air'))
    # ② 문이 닫힌 채 단계가 끝남
    s.ask(s.IN+f'run scoreboard players set {s.core(32)} bt_st 1'); time.sleep(.3); s.put(b,32,0,A+8); time.sleep(.6); pr('② 문 닫힘',s.blk(32,0,1,A+12,'orange_stained_glass')); s.put(a,32,0,e-.4); time.sleep(.6); pr('   A 끝, 단계',s.st(32)); solid_live(g,A,d); r=walk(b,32,[(0,A+14)],t=3); pr('   B 걸어서 문 통과',r,rl(b,32)); s.put(b,32,-9,A+5); time.sleep(1.2); pr('   B 가 주황 발판에 서도 문 열림?',s.blk(32,0,1,A+12,'air')); 
    s.put(b,32,-4,A+3); time.sleep(.8); pr('   B 가 1번 방 푸른 판: 담기 시작?',s.tag(b,'bt_rec'),'bt_v',s.score(s.core(32),'bt_v')); time.sleep(.6); b.setsneak(1); time.sleep(.4); b.setsneak(0); s.put(b,32,-9,A+5); time.sleep(1); pr('   문',s.blk(32,0,1,A+12,'air'))
    # ③ 2번 방에서 A 메아리 → B 가 1번 방 푸른 판을 밟음
    d2=m.D[1]; s.put(a,32,0,A2+.5); time.sleep(.3); s.put(a,32,-4,A2+3); time.sleep(.3); s.put(a,32,-9,A2+7); time.sleep(2.); a.setsneak(1); time.sleep(.3); a.setsneak(0); time.sleep(.3); n1=s.score('@e[type=marker,tag=eh1,limit=1]','bt_n'); s.put(b,32,0,A+1); time.sleep(.3); s.put(b,32,-4,A+3); time.sleep(.5); pr('③ A 메아리 길이',n1,'→ 뒤에 남은 B 가 지난 방 푸른 판 밟은 뒤',s.score('@e[type=marker,tag=eh1,limit=1]','bt_n'),'B 담는 중',s.tag(b,'bt_rec'))
    # ④ B 담는 중 끊김, A 는 남음, B 다시 접속
    b.drop(); time.sleep(1.5); pr('④ B 끊긴 뒤 bt_v',s.score(s.core(32),'bt_v')); b=s.join('pB'); b.grid=g; b.solid=1; time.sleep(1); pr('   다시 옴: 던전 안',s.dim('pB'),'bt_rec 표',s.tag(b,'bt_rec')); s.put(b,32,0,A2+1); time.sleep(.4); s.put(b,32,-4,A2+3); time.sleep(1); pr('   푸른 판에 서도 담기 시작? bt_v',s.score(s.core(32),'bt_v')); s.put(b,32,0,A2+1); time.sleep(.3); b.setsneak(1); time.sleep(.4); b.setsneak(0); time.sleep(.3); pr('   웅크린 뒤 표',s.tag(b,'bt_rec')); s.put(b,32,-4,A2+3); time.sleep(.8); pr('   그 뒤 푸른 판 bt_v',s.score(s.core(32),'bt_v'))
    # ⑤ 담는 중 포기(B), A 남음
    s.ask('scoreboard players set pB bt_quit 1'); time.sleep(.8); pr('⑤ 담는 중 포기: 밖',not s.dim('pB'),'bt_v',s.score(s.core(32),'bt_v'),'표',s.tag(b,'bt_'))
finally: s.stop()
