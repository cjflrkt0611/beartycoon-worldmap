from sn import *; import random
s=S2('t10',25810,[31],2)
try:
    a=s.join('pA'); k=31; pr('입장',s.enter(k,a)); time.sleep(1.2); m=s.rooms[k]; s.lvl(k,3); A,e=m.st[2]; d=m.D[2]; h=d['W']//2; s.to(a,k,0,0,A); time.sleep(.8); i=a.ids(256+5-h+.5,64,k*256+A+4.5+2)[-1]
    for r in(1,2): s.to(a,k,5-h+.5,0,A+4.5+r); time.sleep(.2); a.hit(i); time.sleep(.5)
    pr('앞줄 디딤돌',s.blk(k,5-h,-1,A+8,'cobblestone')); n=0
    for t in range(12):
        s.lvl(k,3); X=5-h+.5; s.go(a,k,X,A+4.4+random.random()*.3,sprint=True); s.run(a,k,[(X,A+11.5)],2,.4); time.sleep(.2); a.phys=False; q=s.rel(a,k); n+=q[2]>A+9.6 or s.st(k)==4; time.sleep(.1)
    pr('3번 방: 바위 하나(두 번 밀기)로 건너감',f'{n}/12')
finally: s.stop()
