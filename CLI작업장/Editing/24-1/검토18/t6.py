from 손님 import *
s=Srv('t6',25717,[6]);k=6;J=Q.J(6)
try:
    a=s.join('pA');b=s.join('pB'); pr('함께 입장',s.enter(k,a,b),s.score('pA','bt_run'),s.score('pB','bt_run')); time.sleep(1); m=s.rooms[k]; aa,e=m.st[0]; d=J[0]
    G=lambda lv:[s.blk(k,0,1,m.st[lv-1][0]+13+2*g,'air') for g in range(len(J[lv-1]['문']))]
    # 1) 문 사이에 갇힘: 문 넷을 연 뒤 사이 칸에 서서 기다림
    def pad(b_,i,lv=1): q=J[lv-1]['발판'][i]; s.to(b_,k,q[0]+.5,0,m.st[lv-1][0]+q[1]+.5)
    for i in range(3): pad(a,i); time.sleep(.1)
    pr('문 열림',G(1)); s.to(a,k,.5,0,aa+14.5); time.sleep(8); pr('8초 뒤 문',G(1),'자리',s.rel(a,k),'앞뒤 두 문 사이(z',aa+13,aa+15,')'); a.solid=s.solidfn(k)
    for dz in(1,-1):
        for dx in(1,-1): a.phys=True; a.wish=(dx,dz); a.jump=True; time.sleep(1.2)
    a.wish=(0,0); a.jump=False; time.sleep(.3); a.phys=False; pr('걷고 뛰어도',s.rel(a,k)); time.sleep(20); pr('20초 더 뒤에도',s.rel(a,k),G(1))
    # 2) 앞사람이 통과하면 뒷사람은?
    for i in range(3): pad(a,i); time.sleep(.1)
    s.to(b,k,0,0,aa); s.to(a,k,0,0,e+.5); time.sleep(.5); pr('앞사람 통과 단계',s.st(k),'문',G(1)); time.sleep(6); pr('6초 뒤 문',G(1)); 
    s.ask(f'execute in bt_shrine:room run function bt_shrine:s6/c1_0') if False else None
    # 뒤쪽 문이 닫힌 채 통과하는 경우: 문 하나씩 닫히길 기다림
    s.ask(f'execute in bt_shrine:room run scoreboard players set {s.core(k)} bt_st 2')
    lv=2; aa2,e2=m.st[1]; n=len(J[1]['문'])
    od=J[1]['차례']; 
    for i in od: pad(a,i,2); time.sleep(.1)
    # 마지막 문 뒤(끝 칸 앞)에 서서 문이 닫히길 기다렸다가 넘음
    s.to(a,k,0,0,aa2+13+2*(n-1)+1.3); time.sleep(8); pr('2단계 문(닫히길 기다림)',G(2),'단계',s.st(k)); s.to(a,k,0,0,e2+.4); time.sleep(.5); pr('앞사람 통과 단계',s.st(k),'문',G(2)); s.to(b,k,0,0,aa2+1)
    for i in range(n): pad(b,i,2); time.sleep(.2)
    pr('뒷사람이 발판을 모두 밟은 뒤 문',G(2),'→ 못 지나가면 False')
finally: s.stop()
