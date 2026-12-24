from rvlib import *
s=S2('rv_13',26109,[13,22]); 
try:
    a=s.join('pA'); b=s.join('pB'); pr('둘 입장',s.enter(13,a,b)); time.sleep(1.2); m=s.rooms[13]; W=lambda:[s.score(s.core(13),o) for o in Q3.WT[:3]]; Ws=lambda:[s.score(s.core(13),o) for o in Q3.WS[:3]]
    def press(q,k,x,A,near=1):
        if near: s.put(q,k,x,A+1.9)
        i=q.ids(256+x,64,k*256+A+3.5); q.hit(i[-1]) if i else pr('못 찾음',x)
    A,e=m.st[0]; d=m.D[0]; H=lambda j:Q3.bx(j)+.5
    pr('① 처음',W(),'목표',d['목표'])
    # 같은 손잡이를 사람 연타 빠르기로(초당 2.5, 4, 6번)
    for hz in(2.5,4,6):
        press(a,13,H(5),A); time.sleep(.8); w0=W(); s.put(a,13,H(1),A+1.9); T=[]
        press(a,13,H(1),A,0); time.sleep(1/hz); press(a,13,H(1),A,0); time.sleep(1/hz); press(a,13,H(1),A,0); time.sleep(.6); pr(f'   손잡이 2번을 초당 {hz}번 세 번 누름',w0,'→',W(),'한 번',d['손잡이'][1])
    # 물이 움직이는 도중 다른 손잡이·처음으로
    press(a,13,H(5),A); time.sleep(1.2); 
    for j in(0,1,0): press(a,13,H(j),A); time.sleep(.12)
    pr('② 도중 셈/보이는 물',W(),Ws()); press(b,13,H(5),A); time.sleep(.1); pr('   처음으로',W(),Ws()); time.sleep(1.5); pr('   가라앉은 뒤',Ws())
    press(a,13,H(0),A); press(b,13,H(1),A); time.sleep(1); pr('③ 둘이 다른 손잡이 함께',W()); press(a,13,H(5),A); time.sleep(1.); s.put(a,13,H(1)-.3,A+1.9); s.put(b,13,H(1)+.3,A+1.9); press(a,13,H(1),A,0); press(b,13,H(1),A,0); time.sleep(.7); pr('   둘이 같은 손잡이 동시에',W())
    press(a,13,H(5),A); time.sleep(1.4)
    for j in d['답']: press(a,13,H(j),A); time.sleep(.15)
    pr('④ 답 연타(0.15초 간격 다른 손잡이)',s.wait(lambda:s.st(13)==2,5),W(),Ws())
    A,e=m.st[1]; d=m.D[1]; time.sleep(.4)
    # 스치기만 해도 풀리나: 목표를 지나가는 손잡이
    for j in d['답'][:-1]: press(a,13,H(j),A); time.sleep(.45)
    pr('⑤ 2번 방 답 하나 전',W(),d['목표']); press(a,13,H(d['답'][-1]),A); pr('   풀림',s.wait(lambda:s.st(13)==3,5))
    wt=[s.blk(13,x,y,m.st[0][0]+9,'water') for x in(4,-4) for y in range(6)]; pr('   1번 방 물 그대로',sum(wt)); 
    # 22호
    s.ask('scoreboard players set pA bt_quit 1','scoreboard players set pB bt_quit 1'); time.sleep(1); pr('22호 입장',s.enter(22,a,b)); time.sleep(3); m=s.rooms[22]; tg=lambda:sorted(re.findall(r'\bc\d\b',s.ask(s.IN+f'run tag {s.core(22)} list')))
    for lv in(1,2):
        A,e=m.st[lv-1]; d=m.D[lv-1]; X=lambda j:Q3.LVX(j,d['색수'])+.5
        for j in d['답']: press(a,22,X(j),A); time.sleep(.45)
        pr('⑥',lv,'답 → 단계',s.wait(lambda:s.st(22)==lv+1,6),'눌린 색 표',tg()); time.sleep(.5); pr('   다음 방 처음 표',tg()); 
    A,e=m.st[2]; d=m.D[2]; X=lambda j:Q3.LVX(j,d['색수'])+.5
    s.put(a,22,X(1)-.2,A+1.9); s.put(b,22,X(1)+.2,A+1.9); time.sleep(.2); press(a,22,X(1),A,0); press(b,22,X(1),A,0); time.sleep(.5); pr('⑦ 둘이 같은 기둥 동시에(한 번으로)',tg()); press(a,22,X(2),A); press(b,22,X(3),A); time.sleep(.2); press(a,22,X(4),A); pr('   풀림',s.wait(lambda:s.st(22)==4,6),tg())
finally: s.stop()
