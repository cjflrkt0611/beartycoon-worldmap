from sn import *
s=S2('t13',25813,[32],2)
try:
    a=s.join('pA'); k=32; pr('입장',s.enter(k,a)); time.sleep(1.2); m=s.rooms[k]; C=s.core(k); f=lambda A,c:(Q2.CX(c[0])+1,A+4+2*c[1])
    for lv in(1,2,3):
        s.lvl(k,lv); A,e=m.st[lv-1]; d=m.D[lv-1]; P=[tuple(d['들'])]
        for v in d['답']: P.append((P[-1][0]+Q.D4[v][0],P[-1][1]+Q.D4[v][1]) if v<4 else P[-1])
        for nm,per in(('글대로 1.8초에 한 숫자',36),('0.6초에 한 숫자',12)):
            s.to(a,k,0,0,A+.8); s.wait(lambda:s.score(C,'bt_t')>=138,9); s.wait(lambda:s.score(C,'bt_t')<6,9); a.bar=[]; t0=time.time()+.15; s.go(a,k,*f(A,P[0])); hit=None
            for n,c in enumerate(P[1:],1):
                time.sleep(max(0,t0+n*per/20-time.time())); a.wish=(0,0)
                if any('들켰'.encode() in q for q in a.bar): hit=n; break
                s.run(a,k,[f(A,c)],.5,.3)
            a.phys=False; pr(lv,nm,'→ 들킨 숫자',hit,'/',len(P))
finally: s.stop()
