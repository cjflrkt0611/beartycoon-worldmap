from rvlib import *
from t32h import *
s=S2('rv_32',26102,[32])
try:
    a=s.join('pA'); b=s.join('pB'); pr('둘 입장',s.enter(32,a,b)); time.sleep(1.2); m=s.rooms[32]; g=Grid(s,32); a.grid=b.grid=g; a.solid=b.solid=1
    (A,e),(A2,e2),(A3,e3)=m.st; d=m.D[0]
    s.put(a,32,0,A+.5); s.put(b,32,3,A+1); time.sleep(.3); s.put(a,32,-4,A+3); time.sleep(.2); s.put(a,32,-9,A+5); time.sleep(1.5); a.setsneak(1); time.sleep(.3); a.setsneak(0); s.put(a,32,0,A+10); pr('A 메아리로 열림',gate(s,0,A,d)); solid_live(s,g,A,d); r=walk(a,32,[(0,A+14)]); s.wait(lambda:not s.blk(32,0,1,A+12,'air'),8); pr('A 통과',r,'문 다시 닫힘',s.blk(32,0,1,A+12,'orange_stained_glass')); solid_live(s,g,A,d); walk(a,32,[(0,e-.4)]); time.sleep(.6); pr('단계',s.st(32))
    s.put(b,32,0,A+8); time.sleep(8); solid_live(s,g,A,d); pr('8초 뒤 1번 방 문 닫혀 있음',s.blk(32,0,1,A+12,'orange_stained_glass')); r=walk(b,32,[(0,A+14)],t=3); pr('B 문 통과',r,rl(b,32))
    s.put(b,32,-9,A+5); time.sleep(1.); pr('B 가 주황 발판에 서면 열림?',s.blk(32,0,1,A+12,'air')); s.put(b,32,0,A+1); time.sleep(.2); s.put(b,32,-4,A+3); time.sleep(.8); pr('B 가 1번 방에서 담기 시작?',s.tag(b,'bt_rec')); s.put(b,32,-9,A+5); time.sleep(2.); b.setsneak(1); time.sleep(.4); b.setsneak(0); s.put(b,32,0,A+8); time.sleep(6); pr('   메아리로 열림?',s.blk(32,0,1,A+12,'air'))
    # 길게 담다가 끊김
    s.put(a,32,0,A2+1); s.put(b,32,0,A2+1); time.sleep(.3); s.put(b,32,-4,A2+3); time.sleep(2.5); b.drop(); time.sleep(1.5); pr('④ B 2.5초 담다 끊김, 메아리 길이',s.score('@e[type=marker,tag=eh1,limit=1]','bt_n'),'bt_v',s.score(s.core(32),'bt_v')); b=s.join('pB'); b.grid=g; b.solid=1; time.sleep(1.); pr('   다시 옴 표',s.tag(b,'bt_rec')); s.put(b,32,0,A2+1); time.sleep(.4); s.put(b,32,-4,A2+3); time.sleep(1); pr('   푸른 판에 서도 담기 시작? bt_v',s.score(s.core(32),'bt_v')); s.put(b,32,0,A2+1); time.sleep(.3); b.setsneak(1); time.sleep(.4); b.setsneak(0); time.sleep(.3); pr('   웅크린 뒤 표',s.tag(b,'bt_rec')); s.put(b,32,-4,A2+3); time.sleep(.8); pr('   그 뒤 푸른 판 bt_v',s.score(s.core(32),'bt_v'))
    # A 가 담는 동안 끊긴 옛 표 가진 사람 → 섞임?
finally: s.stop()
