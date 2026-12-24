from sn import *
s=S2('t12',25812,[30],2)
try:
    a=s.join('pA'); k=30; pr('입장',s.enter(k,a)); time.sleep(1.2); m=s.rooms[k]; A,e=m.st[0]; d=m.D[0]
    s.to(a,k,Q2.KX[d['들']]+.5,0,A+1.5); s.wait(lambda:'bt_sl' in s.tags('pA'),4); s.wait(lambda:'bt_sl' not in s.tags('pA'),4); pr(s.ask('data get entity pA Pos')[-120:]); a.solid=s.solidfn(k); a.v=[0,0,0]; a.gr=True; pr('클라이언트가 아는 자리',a.pos); a.wish=(0,0); a.phys=True; t0=time.time(); pr('다시 쏨',s.wait(lambda:'bt_sl' in s.tags('pA'),5),round(time.time()-t0,2),'초'); a.phys=False
finally: s.stop()
