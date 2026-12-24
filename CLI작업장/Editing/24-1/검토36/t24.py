from rvlib import *
s=S2('rv_24',26101,[24])
try:
    a=s.join('pA'); pr('입장',s.enter(24,a)); time.sleep(1.2); g=Grid(s,24); a.grid=g; a.solid=1; m=s.rooms[24]
    pr(str(RB.io.REG.keys[int(m.V[m.Y0,m.st[0][0]+12,2+15])]))
    for lv in(1,2,3):
        s.lvl(24,lv); A,e=m.st[lv-1]; n=m.D[lv-1]['n']
        for sprint in(False,True):
            for tr in range(4):
                s.lvl(24,lv)
                s.put(a,24,3.0,A+1.0,1.6); a.phys=True; time.sleep(.5); st=rl(a,24)
                w0=a.steps; a.sprint=sprint; T=time.time(); a.wish=(-1,1.0 if tr%2 else .6); mx=0; got=None
                while time.time()-T<2.5:
                    p=rl(a,24)
                    if p[2]>A+2.2 and p[1]>.9: got=p; break
                    time.sleep(.01)
                pr(lv,'달리기' if sprint else '걷기',tr,'계단 위',st,'난간 위로 올라섬',got,'끝',rl(a,24))
                a.wish=(0,0); time.sleep(.2)
                if got and tr==0:
                    # 난간 위로 판 옆을 돌아 끝까지
                    h=n//2; 
                    side=-(h)-.7
                    r=walk(a,24,[(1,A+2.5),(-7.6 if n==13 else -8.5,A+2.5),(-7.6 if n==13 else -8.5,A+3.5+n),(0,A+3.5+n)],t=9); pr('   판 옆 길',r,rl(a,24),'서버',s.rel(a,24)); r=walk(a,24,[(0,e-.5)],t=4); time.sleep(.5); pr('   출구까지',r,'단계',s.st(24),rl(a,24))
                a.phys=False
finally: s.stop()
