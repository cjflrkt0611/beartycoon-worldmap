"""31 달려서 용암 한 줄 건너기 / 불붙은 채 나가기 / 34 지난 결과 남음"""
from sn import *
s=S2('t1',25800,[31,34],2)
try:
    a=s.join('pA'); k=31; pr('입장',s.enter(k,a)); time.sleep(1.2); m=s.rooms[k]
    for lv,x,zs in((1,None,None),(2,None,None),(3,None,None)):
        s.lvl(k,lv); A,e=m.st[lv-1]; d=m.D[lv-1]; h=d['W']//2; solid={tuple(c) for c in d['벽']}|{tuple(c) for c in d['바위']}
        cols=[i for i in range(d['W']) if not any((i,r) in solid for r in range(d['H']))]; pr(lv,'막힘 없는 세로줄',cols,'용암',d['용암'])
        for sp in(True,False):
            r=[]
            for c in cols[:3] or [0]:
                X=c-h+.5; s.go(a,k,X,A+4.5 if sp else A+4.3,sprint=sp); s.run(a,k,[(X,A+4+d['H']-.5)],3); time.sleep(.3); a.phys=False; p=s.rel(a,k); r.append((c,p,s.st(k))); 
                s.st(k)!=lv and s.ask(IN+f'run scoreboard players set {s.core(k)} bt_st {lv}'); time.sleep(.2)
            pr('  달리기' if sp else '  걷기',r)
    # 용암에 닿은 뒤 곧바로 포기
    a.phys=False; s.lvl(k,3); A,e=m.st[2]; s.to(a,k,0.5,-1.6,A+8.5); time.sleep(.3); s.ask('scoreboard players set pA bt_quit 1'); s.wait(lambda:not s.dim('pA'),5); hp=[]
    for _ in range(14): hp.append((re.findall(r'entity data: (.*)',s.ask('data get entity pA Health')),re.findall(r'entity data: (.*)',s.ask('data get entity pA Fire')))); time.sleep(1)
    pr('나온 뒤 체력/불',hp)
    k=34; s.ask('effect give pA instant_health 1 5'); pr('입장',s.enter(k,a)); time.sleep(1.2); m=s.rooms[k]; s.lvl(k,2); A,e=m.st[1]; time.sleep(1)
    C=s.core(k); col=[0]*4
    def press(x): 
        s.to(a,k,x,0,A+4.9); i=a.ids(256+x,64,k*256+A+6.5); a.hit(i[-1]); time.sleep(.42)
    def board(): return {y:''.join('초' if s.blk(k,x,y,e,'verdant_froglight') else '노' if s.blk(k,x,y,e,'ochre_froglight') else '.' for x in range(11,-3,-1)) for y in range(1,9)}
    ans=[s.score(C,f'bt_m{j}') for j in range(4)]; pr('답',ans)
    # 첫 판: 답과 자리만 다른 조합(같은 색 수)로 여덟 번
    g=ans[1:]+ans[:1]; g=g if g!=ans else [(v+1)%5 for v in ans]
    for j in range(4):
        while col[j]!=g[j]: press(Q2.SLX(4,j)+.5); col[j]=(col[j]+1)%5
    for t in range(8): press(-5.5)
    pr('여덟 번 뒤 bt_n',s.score(C,'bt_n'),'새 답',[s.score(C,f'bt_m{j}') for j in range(4)]); pr('새로 시작한 판에 남은 불빛',board())
    press(-5.5); ans2=[s.score(C,f'bt_m{j}') for j in range(4)]; ex=sum(x==y for x,y in zip(g,ans2)); tot=sum(min(g.count(v),ans2.count(v)) for v in range(5)); pr('둘째 판 첫 결과: 맞는 값 초록',ex,'노랑',tot-ex,'보이는 줄',board()[1])
    pr('문 앞(z=e) x -2..3, y0..4',[[x for x in range(-2,4) if not s.blk(k,x,y,e,'air')] for y in range(5)])
finally: s.stop()
