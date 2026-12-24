"""27 1번 방: 판을 한 번도 밟지 않고 처음부터 끝까지 걸어서"""
from sn import *
s=S2('t9',25809,[27],2)
try:
    a=s.join('pA'); k=27; pr('입장',s.enter(k,a)); time.sleep(1.2); m=s.rooms[k]; C=s.core(k); A,e=m.st[0]; zc=A+14; n=0
    for t in range(6):
        s.lvl(k,1); s.ask(IN+f'as {C} at @s run function bt_shrine:s27/reset1'); time.sleep(.2); h=(s.score(C,'bt_hl'),s.score(C,'bt_hr')); T0=time.time()
        s.go(a,k,0,A+1); a.trace=[]; okk=s.run(a,k,[(0,A+3),(0,zc),(-3.2,zc+3.2),(-7,zc+7)],5,.3); a.sprint=False; s.run(a,k,[(-6.6,zc+6.4)],3,.25); a.sprint=True; s.run(a,k,[(-6.6,e-.6)],2,.4); time.sleep(.3); a.phys=False; w=s.st(k)==2; n+=w; pr(t,'건넘' if w else '실패',okk,h,'바늘',(s.score(C,'bt_hl'),s.score(C,'bt_hr')),round(time.time()-T0,1),'초',s.rel(a,k)); time.sleep(.2)
    pr('색판을 밟지 않고 1번 방 통과',f'{n}/6')
finally: s.stop()
