from rvlib import *
from t32h import *
s=S2('rv_32',26102,[32])
try:
    a=s.join('pA'); b=s.join('pB'); pr('둘 입장',s.enter(32,a,b)); time.sleep(1.2); m=s.rooms[32]; g=Grid(s,32); a.grid=b.grid=g; a.solid=b.solid=1
    (A,e),(A2,e2),(A3,e3)=m.st; d=m.D[0]
    s.put(b,32,3,A+1); s.put(a,32,0,A+.5); time.sleep(.3); r=walk(a,32,[(-4,A+3)]); time.sleep(.3); walk(a,32,[(-9,A+5)],t=5); time.sleep(3); a.setsneak(1); time.sleep(.4); a.setsneak(0); n=s.score('@e[type=marker,tag=eh1,limit=1]','bt_n'); s.put(a,32,0,A+10); time.sleep(.3)
    op=[]; T=time.time()
    while time.time()-T<16: op.append(s.blk(32,0,1,A+12,'air')); time.sleep(.1)
    pr('걸어서 담은 메아리',n,'→ 문 열려 있는 비율',round(sum(op)/len(op),2))
    s.wait(lambda:s.blk(32,0,1,A+12,'air'),20); s.put(a,32,0,A+14); s.wait(lambda:not s.blk(32,0,1,A+12,'air'),20); s.put(a,32,0,e-.4); time.sleep(.6); pr('A 끝, 단계',s.st(32)); s.put(b,32,0,A+8); time.sleep(10); solid_live(s,g,A,d); pr('10초 뒤 1번 방 문 닫혀 있음',s.blk(32,0,1,A+12,'orange_stained_glass')); r=walk(b,32,[(0,A+14)],t=3); pr('B 문 통과',r,rl(b,32))
    s.put(b,32,-9,A+5); time.sleep(1.); pr('B 가 주황 발판에 서면 열림?',s.blk(32,0,1,A+12,'air')); s.put(b,32,0,A+1); time.sleep(.2); s.put(b,32,-4,A+3); time.sleep(.5); pr('B 가 1번 방에서 담기 시작?',s.tag(b,'bt_rec')); s.put(b,32,-9,A+5); time.sleep(2.); b.setsneak(1); time.sleep(.4); b.setsneak(0); s.put(b,32,0,A+8); time.sleep(6); pr('   메아리로 열림?',s.blk(32,0,1,A+12,'air'))
    # 3번 방: 혼자 메아리 없이/하나로 되는 지름길
    s.lvl(32,3); d3=m.D[2]; s.put(a,32,3.7,A3+11); time.sleep(.4); solid_live(s,g,A3,d3); pr('3번 방 안쪽 발판 가장자리(3.7): 열림',s.blk(32,2,1,A3+10,'air')); res=[]
    for i in range(5):
        s.put(a,32,3.68,A3+11); time.sleep(.3); s.wait(lambda:s.blk(32,2,1,A3+10,'air'),2); [g.O.__setitem__((2,y,A3+z),[]) for y in range(3) for z in(10,11)]; a.sprint=True; r=walk(a,32,[(0.5,A3+11)],sprint=True,t=1.2); p=s.rel(a,32); res.append(p[0]); 
    pr('안쪽에서 달려 빠져나오기(서버 자리 x, 2 아래면 나옴)',res)
finally: s.stop()
