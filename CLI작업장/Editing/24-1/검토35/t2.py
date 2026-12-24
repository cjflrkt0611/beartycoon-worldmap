"""21 콩콩 뛰어 건너기 / 32 글대로 한 박자에 한 숫자, 곧장 달리기 / 27·30 두 사람"""
from sn import *
s=S2('t2',25801,[21,32],2)
try:
    a=s.join('pA'); k=21; pr('입장',s.enter(k,a)); time.sleep(1.2); m=s.rooms[k]
    for lv in(2,3):
        A,e=m.st[lv-1]; d=m.D[lv-1]
        for X in(-5,-3,-1,1,3,5):
            r=[]
            for t in range(3):
                s.lvl(k,lv); s.go(a,k,X,A+.6,sprint=True); a.trace=[]; a.wish=(0,1); s.wait(lambda:a.pos[2]-k*256>A+2.2,3); a.jump=True; time.sleep(.1)
                L=s.wait(lambda:s.st(k)==lv+1,5); zm=max(q[2] for q in a.trace)-k*256; a.jump=False; a.phys=False; a.wish=(0,0); r.append((L,round(zm-A,1))); s.to(a,k,0,0,A+.6); time.sleep(.3)
            pr(lv,'세로줄',X,'콩콩 뛰기 (건넘, 가장 멀리 / 구덩이 끝',e-3-A,')',r)
    a.phys=False; s.ask('scoreboard players set pA bt_quit 1'); s.wait(lambda:not s.dim('pA'),5); time.sleep(1)
    k=32; pr('입장',s.enter(k,a)); time.sleep(1.2); m=s.rooms[k]; C=s.core(k)
    f=lambda A,c:(Q2.CX(c[0])+1,A+4+2*c[1])
    for lv in(1,2,3):
        s.lvl(k,lv); A,e=m.st[lv-1]; d=m.D[lv-1]; L=[set(map(tuple,x)) for x in d['빛']]; P=[tuple(d['들'])]
        for v in d['답']: P.append((P[-1][0]+Q.D4[v][0],P[-1][1]+Q.D4[v][1]) if v<4 else P[-1])
        for nm,per in(('글대로 1.8초에 한 숫자',36),('0.6초에 한 숫자',12)):
            s.to(a,k,0,0,A+.8); s.wait(lambda:s.score(C,'bt_t')>=138,9); s.wait(lambda:s.score(C,'bt_t')<6,9); t0=time.time()+.15; s.go(a,k,*f(A,P[0])); a.wish=(0,0); hit=None
            for n,c in enumerate(P[1:],1):
                time.sleep(max(0,t0+n*per/20-time.time())); s.run(a,k,[f(A,c)],1.2,.3); q=s.rel(a,k)
                if q[2]<A+2.6: hit=n+1; break
            a.phys=False; pr(lv,nm,'→ 들킨 숫자',hit,'/',len(P))
            if per==36 and not hit: break
        # 곧장 달리기: 어느 때 출발하든
        G={tuple(c) for c in d['기둥']}|{(i,r) for i,r,_ in d['파수꾼']}; from collections import deque
        S={tuple(d['들']):None}; q=deque(S)
        while q:
            u=q.popleft()
            for x,z in Q.D4:
                t=(u[0]+x,u[1]+z)
                if t not in S and 0<=t[0]<8 and 0<=t[1]<d['H'] and t not in G: S[t]=u; q.append(t)
        w=[tuple(d['날'])]
        while S[w[-1]]: w.append(S[w[-1]])
        w=w[::-1]; r=[]
        for st in range(0,144,12):
            s.lvl(k,lv); s.to(a,k,0,0,A+.8); s.wait(lambda:abs(s.score(C,'bt_t')-st)<3,9); s.go(a,k,f(A,w[0])[0],A+2.4,sprint=True); s.run(a,k,[f(A,c) for c in w]+[(f(A,w[-1])[0],e-.2)],1.5,.5); time.sleep(.15); a.phys=False
            if s.st(k)==lv+1: r.append(st)
        pr(lv,'파수꾼을 보지 않고 가장 짧은 길로 달림: 성공한 출발 틱',r,'/ 12번')
finally: s.stop()
