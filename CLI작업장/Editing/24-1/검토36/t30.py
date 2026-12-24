from rvlib import *
s=S2('rv_30',26108,[30]); K_=30
try:
    a=s.join('pA'); b=s.join('pB'); pr('둘 입장',s.enter(30,a,b)); time.sleep(1.2); m=s.rooms[30]; g=Grid(s,30); a.grid=b.grid=g; a.solid=b.solid=1; sl=lambda q:s.tag(q,'bt_sl'); ro=lambda:s.score(s.core(30),'bt_ro')
    A,e=m.st[0]; d=m.D[0]; X0=Q3.KX[d['들']]
    # ① 답 없이 그냥 앞으로 달리기 / 첫 판
    for sp in(0,1):
        s.put(a,30,0,A+.5); r=walk(a,30,[(0,A+8)],sprint=bool(sp),t=3); time.sleep(.6); pr('① 앞으로',['걷기','달리기'][sp],s.rel(a,30),'단계',s.st(30))
    # ② 둘이 함께 첫 화살판
    s.put(a,30,X0+.3,A+1.5); s.put(b,30,X0+.7,A+1.5); time.sleep(1.1); pr('② 둘 다 탐',sl(a),sl(b)); s.wait(lambda:not sl(a) and not sl(b),6); time.sleep(.3); pr('   내린 자리',s.rel(a,30),s.rel(b,30),'섬 z',Q3.KZ(A,0))
    # ③ 섬 가장자리에서 떨어지기 + 다른 사람은 남음 → 화살 유지
    c=next(q for q in d['쪽'] if q[4]); x,z=Q3.KX[c[0]],Q3.KZ(A,c[1]); s.put(b,30,x+1.4,z-.4); time.sleep(.2); s.put(b,30,x-.5,z+1.5); time.sleep(.3); pr('③ B 푸른 칸 → 돌림',ro()); s.put(a,30,X0+.5,Q3.KZ(A,0)+1.2); r=walk(a,30,[(X0+.5,Q3.KZ(A,0)+3.4)],t=2); time.sleep(.8); pr('   A 걸어 떨어짐',s.rel(a,30),'돌림(남은 사람 있어 그대로)',ro()); walk(b,30,[(x-3.5,z+1.5)],t=2); time.sleep(.8); pr('   B 도 떨어짐',s.rel(b,30),'돌림',ro())
    # ④ 한 사람이 쏘는 도중 다른 사람이 포기/끊김
    s.put(a,30,X0+.5,A+1.5); time.sleep(.9); pr('④ A 나는 중',sl(a)); a.drop(); time.sleep(2); a=s.join('pA'); a.grid=g; a.solid=1; time.sleep(1.5); pr('   끊겼다 옴: 탄 표',sl(a),s.rel(a,30)); 
    # ⑤ 1단계 뒤 남은 사람이 옛 푸른 칸을 밟음
    s.put(a,30,0,e-.4); time.sleep(.8); s.put(a,30,0,m.st[1][0]+1); time.sleep(.4); v=ro(); s.put(b,30,x+1.4,z-.4); time.sleep(.2); s.put(b,30,x-.5,z+1.5); time.sleep(.4); pr('⑤ 단계',s.st(30),'2번 방 화살 돌림: 전',v,'→ 1번 방 푸른 칸 밟은 뒤',ro()); s.put(b,30,X0+.5,A+1.5); time.sleep(3.2); pr('   1번 방 화살판은 아직 쏨: B',s.rel(b,30))
    # ⑥ 마지막 방·제단
    A2,e2=m.st[1]; s.put(a,30,0,e2-.4); time.sleep(.8); pr('⑥ 단계',s.st(30),'제단 z',m.za); s.put(a,30,8,m.za+16); time.sleep(.3); pr('   제단 뒤 구석',s.rel(a,30)); s.put(a,30,0.,m.za+9.5,5); time.sleep(.8); pr('   빛판: 밖으로',not s.dim('pA'),'증표',s.score('pA','bt_done30'))
    time.sleep(.3); pr('   B 아직 안',s.dim('pB')); s.put(b,30,0,m.za+9.5,5); time.sleep(.8); pr('   B 도 증표',s.score('pB','bt_done30'))
finally: s.stop()
