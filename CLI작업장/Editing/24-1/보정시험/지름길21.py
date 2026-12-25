"""21호 지름길 시험(바닐라 충돌 걷기): 꺾 = 모든 꺾임에서 곧장 걷기·달리기, 앞 = 방 앞 전체 너비에서 앞으로만 달리기. 34 = 지난 방 금빛 판. 인자: 이름 포트 방식 방번호"""
import sys; from pathlib import Path; sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'검토36')); from rvlib import *
nm,port,md,lv=sys.argv[1],int(sys.argv[2]),sys.argv[3],int(sys.argv[4]); k=34 if md=='34' else 21; s=S2(nm,port,[k]); bad=[]; n=0
try:
    a=s.join('pA'); s.enter(k,a); time.sleep(1.2); m=s.rooms[k]; g=Grid(s,k); a.grid=g; a.solid=1; A,e=m.st[lv-1]
    st=lambda v:s.ask(s.IN+f'run scoreboard players set {s.core(k)} bt_st {v}')
    def go(x,z,v,sp,T=3.):
        st(lv); s.put(a,k,x,z); a.sprint=sp; a.phys=True; a.wish=v; t=time.time(); far=0
        while time.time()-t<T:
            p=rl(a,k)
            if p[1]<-1.2: break
            if p[1]>-.05: far=max(far,p[2]-A)
            if p[2]>e-.6 and p[1]>-.05: break
            time.sleep(.008)
        a.wish=(0,0); a.phys=False; return p[1]<-1.2,round(far,2),p
    if md=='꺾':
        d=m.D[lv-1]; L=[tuple(c) for c in d['길']]; F=[(L[0][0],-1)]+L
        for c in map(tuple,d['답']):
            i=L.index(c); q=F[i]; v=(c[0]-q[0],c[1]-q[1]); x,z=Q3.P21(A,c)
            for sp in(0,1): r=go(x+.5-1.6*v[0],z+.5-1.6*v[1],v,sp); n+=1; r[0] or bad.append((c,sp,r))
        W=Q3.way21(A,d); x,z=Q3.P21(A,L[-1]); r=go(x+.5,z+.5,(0,1),0); pr('마지막 마디에서 옳게 앞으로: 건너편',not r[0],r)
    elif md=='앞':
        gx=Q3.P21(A,m.D[lv-1]['길'][0])[0]+.5; x=-13.4
        while x<13.5:
            if abs(x-gx)>.85: r=go(x,A+.6,(0,1),1,2.); n+=1; r[0] and r[1]<4.4 or bad.append((x,r))
            x+=.45
        r=go(gx,A+.6,(0,1),1,1.2); pr('금빛 판에서 앞으로: 길에 닿음',r[1]>=4.5,r)
    else:
        b=s.join('pB'); s.ask('execute as pB at @s run tp @s ~ ~ ~'); BH=Q3.BH
        for now in(2,3,4): st(now); time.sleep(.5); s.put(a,k,0,m.st[0][0]+3.,BH); time.sleep(3); n+=1; (s.tag(a,'bt_sl') or s.tag(a,'bt_fall') or s.has(f'if entity {s.core(34)[:-1]},tag=run]')) and bad.append((now,s.rel(a,k)))
        st(1); time.sleep(.5); s.put(a,k,0,m.st[0][0]+3.,BH); pr('지금 방에서는 탐',s.wait(lambda:s.tag(a,'bt_sl'),4))
    pr(md,lv,'번 방 시험',n,'실패',len(bad),bad[:6])
finally: s.stop()
