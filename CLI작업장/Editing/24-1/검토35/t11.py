from sn import *
s=S2('t11',25811,[30],2)
try:
    a=s.join('pA'); k=30; pr('입장',s.enter(k,a)); time.sleep(1.2); m=s.rooms[k]; A,e=m.st[0]; d=m.D[0]
    s.to(a,k,Q2.KX[d['들']]+.5,0,A+1.5); t0=time.time(); last=None
    while time.time()-t0<14:
        q=(s.rel(a,k),'bt_sl' in s.tags('pA')); v=s.score('pA','bt_v')
        if last is None or q[1]!=last[1]: pr(round(time.time()-t0,2),q,'bt_v',v)
        last=q
    pr('끝',last,s.score('pA','bt_v'),'돌림',s.score(s.core(k),'bt_ro'),'발밑',[s.blk(k,Q2.KX[0],-1,Q2.KZ(A,r),'magenta_glazed_terracotta') for r in range(3)])
    b=s.join('pB'); s.ask('scoreboard players operation pB bt_run = pA bt_run','scoreboard players operation pB bt_room = pA bt_room',IN+f'run tp pB 256 64 {k*256+A}'); time.sleep(1)
    X=Q2.KX[d['들']]+.5; s.to(a,k,X,0,A+1.5); s.to(b,k,X+.3,0,A+1.4); t0=time.time(); L=None
    while time.time()-t0<9:
        q=('bt_sl' in s.tags('pA'),'bt_sl' in s.tags('pB'))
        if q!=L: pr('둘',round(time.time()-t0,2),q,s.rel(a,k),s.rel(b,k),s.score('pA','bt_v'),s.score('pB','bt_v'))
        L=q
finally: s.stop()
