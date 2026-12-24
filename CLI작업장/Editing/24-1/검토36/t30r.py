from rvlib import *
s=S2('rv_30r',26150,[30])
try:
    a=s.join('pA'); b=s.join('pB'); s.enter(30,a,b); time.sleep(1.2); m=s.rooms[30]; A,e=m.st[0]; d=m.D[0]; c=next(c for c in d['쪽'] if c[4]); x,z=Q3.KX[c[0]],Q3.KZ(A,c[1]); R=lambda:s.score(s.core(30),'bt_ro')
    s.put(b,30,x-.5,z+1.5); s.put(a,30,x+1.3,z+.9); time.sleep(.4); pr('돌림',R()); s.put(a,30,0,A+20,-8); time.sleep(.6); pr('A 떨어짐(B 남음)',R(),s.rel(a,30)); s.put(b,30,0,A+20,-8); time.sleep(.8); pr('B 도 떨어짐',R(),s.rel(b,30),s.rel(a,30))
finally: s.stop()
