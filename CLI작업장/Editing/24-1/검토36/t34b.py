from rvlib import *
s=S2('rv_34',26103,[34]); K_=34
try:
    a=s.join('pA'); b=s.join('pB'); pr('둘 입장',s.enter(34,a,b)); time.sleep(1.2); m=s.rooms[34]; g=Grid(s,34); a.grid=b.grid=g; a.solid=b.solid=1
    jn=lambda l:[s.score(f'@e[type=marker,tag=k34,tag=jn,tag=g{l},tag=i{j},limit=1]','bt_v') for j in range(len(m.D[l-1]['갈림']))]; run=lambda:s.has(f'if entity {s.core(34)[:-1]},tag=run]'); got=lambda l:sum(s.has(f'if entity @e[type=block_display,tag=gm{l},tag=got,tag=gi{i}]') for i in range(4)); sl=lambda q:s.tag(q,'bt_sl'); ns=lambda:s.has('if entity @e[tag=sl34]')
    def press(q,k,j,A):
        s.put(q,34,Q3.bx(j)+.5,A+1.9); i=q.ids(256+Q3.bx(j)+.5,64,34*256+A+3.5); q.hit(i[-1]) if i else pr('기둥 못 찾음'); time.sleep(.5)
    A,e=m.st[1]; d=m.D[1]; s.lvl(34,2); time.sleep(.5); p=Q3.rails34(d,A)[2][0]
    for j in d['답']: press(a,34,j,A)
    pr('맞춤',jn(2),d['정답값']); s.put(b,34,0,A+1); s.put(a,34,p[0]+.5,A+5.5); time.sleep(4); pr('A 달리는 중',sl(a),run(),'보석',got(2)); a.drop(); time.sleep(1.5); pr('① A 끊김(B 남음): 썰매',ns(),'달림',run(),'갈림길',jn(2),'보석',got(2))
    a=s.join('pA'); a.grid=g; a.solid=1; time.sleep(1); pr('   A 다시 옴: 탄 표',sl(a),'썰매',ns(),'달림',run(),'자리',s.rel(a,34))
    pr('   이때 B 가 기둥 누르면'); v=jn(2); press(b,34,1,A); pr('   ',v,'→',jn(2)); s.wait(lambda:not sl(a),25); time.sleep(.5); pr('   A 내린 뒤',s.rel(a,34),'단계',s.st(34),'달림',run(),jn(2),'보석',got(2),'A 표',s.tag(a,'bt_sl'))
    # ② B 가 새로 타서 푸는 데 문제 없나
    v=jn(2); [press(b,34,j,A) for j in range(len(v)) if v[j]!=d['정답값'][j]]; pr('② 다시 맞춤',jn(2)); s.put(b,34,p[0]+.5,A+5.5); time.sleep(3.5)
    # A 가 B 달리는 동안 선로 위를 걸음/앞을 막음
    s.put(a,34,0,A+12.); r=walk(a,34,[(3,A+15),(-3,A+15)],t=2); pr('A 선로 위 걷기',s.rel(a,34)); s.wait(lambda:not sl(b),25); time.sleep(.6); pr('   B 내린 뒤 단계',s.st(34),s.rel(b,34),'A 가 앞 문으로 나갈 수 있나',walk(a,34,[(5,A+17),(0,e-1),(0,e+3.6)],t=4),s.rel(a,34))
    # ③ 혼자 끊김
    s.ask('scoreboard players set pB bt_quit 1'); A,e=m.st[2]; d=m.D[2]; p=Q3.rails34(d,A)[2][0]; time.sleep(.5); [press(a,34,j,A) for j in d['답']]; s.put(a,34,p[0]+.5,A+5.5); time.sleep(4); pr('③ 혼자 타다 끊김',sl(a)); a.drop(); time.sleep(3); a=s.join('pA'); time.sleep(.6); pr('   탄 표',sl(a),'달림',run(),'보석',got(3),s.rel(a,34)); s.wait(lambda:not sl(a),25); time.sleep(.5); pr('   끝',s.st(34),s.rel(a,34))
finally: s.stop()
