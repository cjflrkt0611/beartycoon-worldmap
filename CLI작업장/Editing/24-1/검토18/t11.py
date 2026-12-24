from 손님 import *
lag=float(sys.argv[1]); port=int(sys.argv[2]); s=Srv(f't11_{port}',port,[11]);k=11;J=Q.J(11)
try:
    a=s.join('pA',lag); pr('지연',lag,'입장',s.enter(k,a)); time.sleep(1.5+lag); m=s.rooms[k]; a.solid=s.solidfn(k)
    aa,e=m.st[0]; d=J[0]; n=d['n']; h=n//2; cell=lambda p:(math.floor(p[0])+h,math.floor(p[2])-aa-3); W=set(map(tuple,d['벽']))
    def go(c,q):
        i,r=c
        while 1:
            u,v=i+Q.D4[q][0],r+Q.D4[q][1]
            if (u,v)==(d['날'],n): return (u,v)
            if (u,v)==(d['들'],-1): return (u,v)
            if not(0<=u<n and 0<=v<n) or (u,v) in W: return (i,r)
            i,r=u,v
    # 가) 들어가 멈춘 뒤 답대로: 그 쪽 단추를 누른 채 멈출 때까지
    s.to(a,k,d['들']-h+.5,0,aa+2.5); a.phys=True; time.sleep(.5); a.flags.clear(); c=(d['들'],-1)
    for q in [0]+d['답']:
        exp=go(c,q); a.wish=Q.D4[q]; time.sleep(.15+lag+.12*max(1,abs(exp[0]-c[0])+abs(exp[1]-c[1]))+.3); a.wish=(0,0); time.sleep(.5+lag); g=cell(s.rel(a,k)); pr('  쪽',q,'기대',exp,'실제',g,'' if g==exp else '★어긋남', s.rel(a,k)); 
        if g!=exp: break
        c=g
    pr('순간이동 표시 비트',dict(a.flags))
    # 나) 미끄러지는 동안 옆 단추를 함께 누름
    for t in range(3):
        a.phys=False; a.wish=(0,0); s.to(a,k,d['들']-h+.5,0,aa+2.5); a.v=[0,0,0]; a.phys=True; time.sleep(.4); a.wish=(0,1); time.sleep(.2+lag*.5); a.wish=(1,1) if t!=2 else (-1,1); time.sleep(.9+lag); a.wish=(0,0); time.sleep(.6+lag); pr('나) 앞+옆 누른 채', '기대는 (4,1)류 멈춤칸', cell(s.rel(a,k)),s.rel(a,k),'단계',s.st(k))
    # 다) 점프로 건너기: 점프한 채 앞으로, 착지 전에 뗌
    a.phys=False; s.to(a,k,d['들']-h+.5,0,aa+2.5); a.v=[0,0,0]; a.phys=True; time.sleep(.4); tr=[]
    def hop(dx,dz,hold=.3):
        time.sleep(.35+lag); a.jump=True; time.sleep(.1); a.jump=False; a.wish=(dx,dz); time.sleep(hold); a.wish=(-dx*.6,-dz*.6); time.sleep(.1); a.wish=(0,0); time.sleep(.35+lag); r=s.rel(a,k); tr.append(cell(r)); return r
    for _ in range(9): hop(0,1)
    pr('다) 앞으로만 뛰기 자취',tr,'막힌 칸',sorted(W),'단계',s.st(k))
finally: s.stop()
