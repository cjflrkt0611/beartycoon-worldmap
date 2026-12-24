from 손님 import *
lag=float(sys.argv[1]); port=int(sys.argv[2]); s=Srv(f't11_{port}',port,[11]);k=11;J=Q.J(11)
try:
    a=s.join('pA',lag); pr('지연',lag,'입장',s.enter(k,a)); time.sleep(1.5+lag); m=s.rooms[k]; a.solid=s.solidfn(k)
    def cen(a,c):
        X,Z=C(c); e=time.time()
        while time.time()-e<.35: a.wish=(np.sign(X-a.pos[0]) if abs(X-a.pos[0])>.15 else 0,np.sign(Z-a.pos[2]) if abs(Z-a.pos[2])>.15 else 0); time.sleep(.01)
        a.wish=(0,0); time.sleep(.15)
    def place(x,z): a.phys=False; a.wish=(0,0); s.to(a,k,x,0,z); a.v=[0,0,0]; a.phys=True; time.sleep(.5+lag)
    for lv in(1,2,3):
        aa,e=m.st[lv-1]; d=J[lv-1]; n=d['n']; h=n//2; cell=lambda p:(math.floor(p[0])+h,math.floor(p[2])-aa-3); W=set(map(tuple,d['벽'])); C=lambda c:(256+c[0]-h+.5,k*256+aa+3.5+c[1])
        if 0:
            for w in((1,1),(-1,1),(-1,1)):
                # 긴 미끄럼(7,2)→(7,8) 도중 옆을 함께 누름
                place(7-h+.5,aa+3.5+2); a.wish=(0,1); time.sleep(.15+lag/2); a.wish=w; time.sleep(.75+lag); a.wish=(0,0); time.sleep(.5+lag); pr('긴 미끄럼+옆',w,'서버가 본 칸',cell(s.rel(a,k)),'(기대 7,8 에서 옆으로 다시 미끄러지면 8,8은 벽/3,8)')
        # 점프로 한 칸씩
        st=(d['들'],-1); Qd=collections.deque([(d['들'],0)]); pv={(d['들'],0):None}
        while Qd:
            c=Qd.popleft()
            for u,v in Q.D4:
                t=(c[0]+u,c[1]+v)
                if t not in pv and ((0<=t[0]<n and 0<=t[1]<n and t not in W) or t==(d['날'],n)): pv[t]=c; Qd.append(t)
        P=[(d['날'],n)]
        while pv[P[-1]]: P.append(pv[P[-1]])
        P=P[::-1]; place(d['들']-h+.5,aa+2.5); t0=time.time(); ok=0; bad=0; i=0; tr=[]
        while i<len(P) and bad<25 and time.time()-t0<55:
            tx,tz=C(P[i]); cen(a,tr[-1] if tr else (d['들'],-1)); a.wish=(np.sign(tx-a.pos[0]) if abs(tx-a.pos[0])>.5 else 0,np.sign(tz-a.pos[2]) if abs(tz-a.pos[2])>.5 else 0); a.jump=True; time.sleep(.06); a.jump=False; e=time.time()
            while time.time()-e<.62:
                p=a.pos; y=p[1]-64
                a.wish=(np.sign(tx-p[0]) if abs(tx-p[0])>.12 else 0,np.sign(tz-p[2]) if abs(tz-p[2])>.12 else 0) ; time.sleep(.01)
            a.wish=(0,0); time.sleep(.15+lag); c=cell(s.rel(a,k)); tr.append(c)
            if c in P: i=P.index(c)+1
            else: bad+=1; q=min(range(len(P)),key=lambda j:abs(P[j][0]-c[0])+abs(P[j][1]-c[1])); i=q
        a.wish=(0,1); time.sleep(1.2); a.wish=(0,0); pr(lv,'점프로 건넘: 길',len(P),'어긋난 뛰기',bad,'초',round(time.time()-t0),'자취',tr,'단계',s.st(k))
        if s.st(k)==lv: s.ask(f'execute in bt_shrine:room run scoreboard players set {s.core(k)} bt_st {lv+1}')
finally: s.stop()
