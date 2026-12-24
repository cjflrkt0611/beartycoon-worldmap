"""사당 21~35호 퍼즐판과 풀이. 인자: 번호 → 판/<번호>.json. 좌표 (i,r): i 는 +x 쪽(들어가며 왼쪽), r 은 +z(안쪽)"""
import sys,json,random,itertools,time; from collections import deque; from pathlib import Path
D4=[(0,1),(1,0),(0,-1),(-1,0)]; OUT=Path(__file__).resolve().parent/'판'; T0=time.time(); left=lambda t:time.time()-T0<t
def bfs(s0,nx,end,cap=400000):          # nx(s) → [(움직임,s2)]. 답 [(움직임)], 닿는 상태, 거꾸로 이음
    P={s0:None}; Q=deque([s0]); g=None; rev={}
    while Q:
        s=Q.popleft()
        if end(s):
            if g is None: g=s
            continue
        for mv,t in nx(s):
            rev.setdefault(t,[]).append(s)
            if t not in P: P[t]=(s,mv); Q.append(t)
        if len(P)>cap: return None,P,rev
    if g is None: return None,P,rev
    w=[]; s=g
    while P[s]: w.append(P[s][1]); s=P[s][0]
    return w[::-1],P,rev
def alive(P,rev,end):          # 모든 닿는 상태에서 끝으로 갈 수 있는지
    ok={s for s in P if end(s)}; Q=deque(ok)
    while Q:
        for t in rev.get(Q.popleft(),[]):
            if t not in ok: ok.add(t); Q.append(t)
    return len(ok)==len(P),ok
def g21():
    # 1: 마디 4×5(간격 4) 외길 나무(막다른 길 포함), 2·3: 2칸 판 W×H 가운데 이어진 길
    def tree(W,H,mn):
        while 1:
            s=(random.randrange(W),0); E=[]; S={s}; st=[s]
            while st:
                c=st[-1]; n=[(c[0]+a,c[1]+b) for a,b in D4 if 0<=c[0]+a<W and 0<=c[1]+b<H and (c[0]+a,c[1]+b) not in S]
                if not n: st.pop(); continue
                t=random.choice(n); S.add(t); E.append((c,t)); st.append(t)
            N={}; [(N.setdefault(a,[]).append(b),N.setdefault(b,[]).append(a)) for a,b in E]
            for x in range(W):
                w,_,_=bfs(s,lambda c:[(t,t) for t in N[c]],lambda c:c==(x,H-1))
                if w and mn<=len(w)<=mn+3 and len(N[(x,H-1)])==1 and len(N[s])<=2: return {'W':W,'H':H,'들':s,'날':(x,H-1),'이음':E,'답':[s]+w}
    def path(W,H,mn,mx):
        while 1:
            c=(random.randrange(W),0); p=[c]
            while c[1]<H-1:
                n=[(c[0]+a,c[1]+b) for a,b in((0,1),(1,0),(-1,0),(0,1),(0,-1))]; n=[t for t in n if 0<=t[0]<W and 0<=t[1]<H and t not in p and sum((t[0]+a,t[1]+b) in p for a,b in D4)==1 and not any((t[0]+a,t[1]+b) in p[:-2] for a in(-1,1) for b in(-1,1))]
                if not n: break
                c=random.choice(n); p.append(c)
            if c[1]==H-1 and mn<=len(p)<=mx: return {'W':W,'H':H,'길':p}
    return [tree(4,5,9),path(6,7,13,17),path(6,8,17,22)]
def g22():          # 물길: 마디 W×H, 이음(문 색/뒤집힘), 손잡이마다 바꾸는 색
    o=[]
    for W,H,C,L,G,Dn,mn in((4,3,3,3,1,1,2),(5,4,4,4,2,1,3),(5,4,5,5,2,2,3)):
        best=None
        while not best:
            N=[(i,r) for i in range(W) for r in range(H)]; E=[((i,r),(i+1,r)) for i in range(W-1) for r in range(H)]+[((i,r),(i,r+1)) for i in range(W) for r in range(H-1)]
            src=(W//2,0); S={src}; T=[]; ee=E[:]; random.shuffle(ee)
            while len(S)<len(N):
                e=random.choice([e for e in ee if (e[0] in S)!=(e[1] in S)]); T.append(e); S|=set(e)
            X=[e for e in ee if e not in T]; T+=X[:random.randint(1,3)]; gt={}
            for e in random.sample(T,min(len(T),{0:7,1:11,2:13}[len(o)])): gt[e]=(random.randrange(C),random.random()<.5)
            if len({c for c,_ in gt.values()})<C: continue
            lv=[]; 
            while len(lv)<L:
                s=tuple(sorted(random.sample(range(C),random.choice((1,2,2)) if len(o)==0 else random.choice((1,2,2,3)))))
                if s not in lv: lv.append(s)
            far=[n for n in N if n!=src and n[1]>0]
            def wet(st):
                op=[e for e in T if e not in gt or (st>>gt[e][0]&1)^gt[e][1]]; S={src}; ch=1
                while ch:
                    ch=0
                    for a,b in op:
                        if (a in S)!=(b in S): S|={a,b}; ch=1
                return S
            # 목표 상태를 먼저 고르고(손잡이 셋 이상), 그 상태에서 젖는 곳·마르는 곳으로 그릇과 구멍을 정함
            ws=[]
            for m in range(1<<L):
                st=0
                for j in range(L):
                    if m>>j&1:
                        for c in lv[j]: st^=1<<c
                ws.append(wet(st))
            hit=None
            for m in random.sample(range(1<<L),1<<L):
                if bin(m).count('1')<mn: continue
                y=[q for q in far if q in ws[m]]; z=[q for q in far if q not in ws[m]]
                for _ in range(12):
                    if len(y)<G or len(z)<Dn: break
                    goal,dr=random.sample(y,G),random.sample(z,Dn); s_=sorted((bin(v).count('1'),v) for v in range(1<<L) if all(q in ws[v] for q in goal) and not any(q in ws[v] for q in dr))
                    if s_[0][0]>=mn and len(s_)<=(2,3,4)[len(o)]: hit=s_; break
                if hit: break
            if not hit: continue
            sol=hit
            sol.sort()
            if sol[0][0]<mn or len(sol)>(2,3,4)[len(o)]: continue
            w0=wet(0); sc=len(gt)-abs(len(w0)-len(N)/2); best={'W':W,'H':H,'색수':C,'샘':src,'그릇':goal,'구멍':dr,'이음':[[a,b,*(gt.get((a,b),(None,0)))] for a,b in T],'손잡이':lv,'답':[j for j in range(L) if sol[0][1]>>j&1]}; break
        o.append(best)
    return o
def g23():          # 뒤섞인 방: 방 3×3, 귀퉁이 판 넷. 두 짝(두 쪽) 또는 한 쪽 판
    o=[]
    for one,mn,mx in((0,4,5),(0,6,8),(1,7,9)):
        while 1:
            P=[(b,q) for b in range(9) for q in range(4)]; random.shuffle(P); links=[]; used=set(); s,g=random.sample(range(9),2); n=11 if not one else 14
            while len(links)<n and len(P)>1:
                a=P.pop(); b=next((q for q in P if q[0]!=a[0]),None)
                if not b: break
                P.remove(b); links.append((a,b))
            if len(links)<n: continue
            def nx(r): return [((a if a[0]==r else b),(b if a[0]==r else a)[0]) for a,b in links if r==a[0] or (not one and r==b[0])]
            w,R,rev=bfs(s,nx,lambda r:r==g)
            if not w or not mn<=len(w)<=mx or len(R)<8 or not alive(R,rev,lambda r:r==g)[0]: continue
            break
        o.append({'한쪽':one,'들':s,'날':g,'짝':links,'답':w})
    return o
def g24():          # 화살 바닥: 0 바닥 1 벽 2 멈춤 3 돌림판 4~7 화살(D4)
    o=[]
    for n,sw,mn in((9,0,4),(11,0,7),(11,1,8)):
        best=None; t1=time.time()
        while time.time()-t1<14 or not best:
            G=[[random.choices((0,1,2,4,5,6,7),(18,12,8,10,10,10,10))[0] for _ in range(n)] for _ in range(n)]; s=(n//2,-1); g=(random.randrange(n),n)
            if sw:
                for _ in range(2): G[random.randrange(n)][random.randrange(1,n-1)]=3
            G[s[0]][0]=0; G[g[0]][n-1]=2
            def at(i,r): return 2 if (i,r)==g else 1 if not(0<=i<n and 0<=r<n) else G[i][r]
            bad=[0]
            def ride(i,r,rot):          # 화살 위에서 시작
                d=None; seen=set()
                while 1:
                    v=at(i,r)
                    if v>=4: d=(v-4+rot)%4
                    elif v in(2,3): return i,r
                    if (i,r,d) in seen: bad[0]=1; return None
                    seen.add((i,r,d)); a,b=i+D4[d][0],r+D4[d][1]
                    if at(a,b)==1: return i,r
                    i,r=a,b
            def nx(s_):
                i,r,rot=s_; q=[]
                for k,(a,b) in enumerate(D4):
                    v=at(i+a,r+b)
                    if v==1: continue
                    t=(i+a,r+b) if v<4 else ride(i+a,r+b,rot)
                    if t is None: continue
                    q.append((k,(t[0],t[1],(rot+1)%4 if at(*t)==3 and t!=(i,r) else rot)))
                return q
            end=lambda s_:(s_[0],s_[1])==g; w,P,rev=bfs((s[0],0,0),nx,end)
            if bad[0] or not w: continue
            ok,_=alive(P,rev,end)
            if not ok: continue
            # 화살을 타는 횟수와 돌림판을 쓰는지
            st=(s[0],0,0); rd=0; ro=0
            for k in w:
                t=dict((a,b) for a,b in nx(st))[k]; rd+=at(st[0]+D4[k][0],st[1]+D4[k][1])>=4; ro+=t[2]!=st[2]; st=t
            if sw and not ro: continue
            sc=rd*2+len(w)*.3+ro*2
            if rd>=mn and (not best or sc>best[0]) and len(w)<=34: best=(sc,{'n':n,'들':s[0],'날':g[0],'판':G,'답':w,'탄':rd,'돌림':ro})
            if time.time()-t1>40: break
        o.append(best[1])
    return o
def g25():          # 차오르는 섬: 섬 3×R 높이 0~2, 단추(정하는 물 높이), 뗏목 이음
    o=[]
    for R,mn in((2,5),(3,8)):
        best=None; t1=time.time()
        while time.time()-t1<20 or not best:
            N=[(i,r) for r in range(R) for i in range(3)]; h={n:random.randrange(3) for n in N}; bt={n:random.choice((None,0,1,2)) for n in N}; bt={n:(None if v is None else v) for n,v in bt.items()}; E=[(a,b) for a in N for b in N if a<b and abs(a[0]-b[0])+abs(a[1]-b[1])==1 and random.random()<.72]; s,g=(1,-1),(1,R); h[s]=h[g]=2; bt[s]=random.choice((None,0,1)); bt[g]=None; E+=[(s,(1,0)),((1,R-1),g)]; NB={}; [(NB.setdefault(a,[]).append(b),NB.setdefault(b,[]).append(a)) for a,b in E]
            def nx(st):
                n,L=st; q=[]
                if h[n]<L: return q
                for t in NB.get(n,[]):
                    if h[t]==L: q.append((['걷기',t],(t,L)))
                b=bt[n]
                if b is not None and b!=L:
                    if h[n]>=b: q.append((['누름',b],(n,b)))
                    for t in NB.get(n,[]):          # 누르고 뗏목에 올라타 함께 움직임
                        if h[t]==b: q.append((['타기',b,t],(t,b)))
                return q
            for L0 in(0,1,2):
                end=lambda st:st[0]==g; w,P,rev=bfs((s,L0),nx,end)
                if not w: continue
                lift=sum(q[0]=='타기' for q in w); lv=len({q[1] for q in w if q[0]!='걷기'}); sc=len(w)+lift*1.5+lv
                if len(w)>=mn and lift>=1 and (not best or sc>best[0]): best=(sc,{'R':R,'높이':[[h[(i,r)] for r in range(R)] for i in range(3)],'단추':[[bt[(i,r)] for r in range(R)] for i in range(3)],'들단추':bt[s],'이음':E,'처음':L0,'답':w})
        o.append(best[1])
    return o
def g26():          # 거울 인형: 두 판의 벽·구멍. 놀이하는 이 p, 인형 q(좌우 뒤집힘)
    o=[]
    for n,hole,zz,mn in((7,0,0,14),(8,5,0,18),(8,4,1,20)):
        best=None; t1=time.time()
        while time.time()-t1<14 or not best:
            A={(i,r) for i in range(n) for r in range(n) if random.random()<.2}; B={(i,r) for i in range(n) for r in range(n) if random.random()<.2}; s=(n//2,0); qs=(n//2,n-1) if zz else s; A.discard(s); B.discard(qs)
            free=[(i,r) for i in range(n) for r in range(n)]; pg,qg=random.choice([c for c in free if c not in A and c[1]>=n-3]),random.choice([c for c in free if c not in B and (c[1]>=n-3 if not zz else c[1]<3)]); H=set(random.sample([c for c in free if c not in B and c not in(qs,qg)],hole)); In=lambda c:0<=c[0]<n and 0<=c[1]<n
            def nx(st):          # q 의 i 는 인형 쪽 +x 기준. 놀이하는 이가 +x 면 인형은 -x
                p,q=st; o_=[]
                for k,(a,b) in enumerate(D4):
                    t=(p[0]+a,p[1]+b)
                    if not In(t) or t in A: continue
                    u=(q[0]-a,q[1]+(-b if zz else b)); u=u if In(u) and u not in B else q
                    if u in H: continue
                    o_.append((k,(t,u)))
                return o_
            end=lambda st:st==(pg,qg); w,P,rev=bfs((s,qs),nx,end)
            if not w: continue
            if len(w)>=mn and len(w)<=(18,24,26)[len(o)] and (not best or len(w)>best[0]): best=(len(w),{'n':n,'벽':sorted(A),'인형벽':sorted(B),'구멍':sorted(H),'들':s,'인형들':qs,'날':pg,'인형날':qg,'세로뒤집힘':zz,'답':w})
        o.append(best[1])
    return o
def g27():          # 시곗바늘: 여덟 자리(0=+z 문 쪽, 차례로 +x 로 돎), 바늘 둘
    o=[]
    for mn,mx in((8,11),(13,18)):
        while 1:
            A=[None]*8
            for i in range(1,8): A[i]=random.choice([(1,0),(2,0),(-1,0),(3,0),(0,1),(0,2),(0,-1),(0,3),(1,1),(-1,1),(2,-1),(1,-2)])
            a0,b0=random.choice([4,4,3,5]),random.randrange(1,8)
            if 4 not in(a0,b0) and A[4] is None: continue
            if a0==b0: continue
            def nx(s):
                l,a,b=s
                if l=='가운데': return [(f'{i}로',(i,a,b)) for i in {a,b}]
                q=[('가운데로',('가운데',a,b))] if l in(a,b) else []
                if l and A[l]: q.append(('누름',(l,(a+A[l][0])%8,(b+A[l][1])%8)))
                return q
            end=lambda s:s[0]==0; w,P,rev=bfs((4,a0,b0),nx,end)
            if not w or not mn<=len(w)<=mx or len({s[0] for s in P})<7: continue
            if not alive(P,rev,end)[0]: continue
            import itertools; J_=[(v,len(list(g))) for v,g in itertools.groupby(w)]          # 같은 판만 되풀이 밟는 답은 버림
            if max(n for v,n in J_ if v=='누름')>3 or sum(v=='가운데로' for v in w)<len(o)+2: continue
            o.append({'판':A,'긴':a0,'짧은':b0,'답':w}); break
    return o
def g28():          # 거짓말하는 석상
    NM=['붉은','푸른','노란','초록','흰']; o=[]
    for n,lie in((3,2),(4,2),(5,3)):          # 거짓말하는 석상 수
        V=[]
        while len(V)<5:
            def st(me):
                k=random.randrange(6); x,y=random.sample([q for q in range(n) if q!=me],2)
                return [(f'증표는 {NM[x]} 석상에게 있다',lambda T,L:T==x),(f'증표는 {NM[x]} 석상에게 없다',lambda T,L:T!=x),(f'{NM[x]} 석상은 거짓말을 한다',lambda T,L:x in L),(f'{NM[x]} 석상은 참말을 한다',lambda T,L:x not in L),('증표는 나에게 없다',lambda T,L:T!=me),(f'증표는 {NM[x]} 석상이나\n{NM[y]} 석상에게 있다',lambda T,L:T in(x,y))][k]
            S=[st(i) for i in range(n)]
            if len({s[0] for s in S})<n: continue
            ok=[(T,L) for T in range(n) for L in itertools.combinations(range(n),lie) if all(f(T,L)==(i not in L) for i,(_,f) in enumerate(S))]
            if len(ok)!=1: continue
            if [v['답'] for v in V].count(ok[0][0])>=2: continue
            if any(v['말']==[s[0] for s in S] for v in V): continue
            V.append({'말':[s[0] for s in S],'답':ok[0][0],'거짓':ok[0][1]})
        o.append({'n':n,'거짓수':lie,'판':V})
    return o
def g29():          # 항아리: 크기와 횟수를 좋은 풀이로 확인
    o=[]
    for W,H,S in((5,4,1),(6,5,2),(6,5,3)):
        C=[(i,r) for i in range(W) for r in range(H)]; K=[c for c in itertools.combinations(range(len(C)),S)]; d=[[abs(a[0]-b[0])+abs(a[1]-b[1]) for b in C] for a in C]; use=[]
        for _ in range(60 if S>2 else 120):
            sw=set(random.choice(K)); poss=K if len(K)<4100 else random.sample(K,4000); poss=[p for p in poss]; n=0; found=set(); tried=set()
            while found!=sw:
                rem=[c for c in range(len(C)) if c not in tried]; pr={}
                for p in poss:
                    for c in p:
                        if c not in found: pr[c]=pr.get(c,0)+1
                if pr and max(pr.values())>len(poss)*.45: g=max(pr,key=pr.get)
                else:
                    smp=random.sample(poss,min(len(poss),120)); bestg=None
                    for c in rem:
                        b={}
                        for p in smp: v=min((d[c][q] for q in p if q not in found),default=0); b[v]=b.get(v,0)+1
                        s=sum(v*v for v in b.values())-(pr.get(c,0)/max(1,len(poss)))*len(smp)
                        if bestg is None or s<bestg[0]: bestg=(s,c)
                    g=bestg[1]
                n+=1; tried.add(g); v=min(d[g][q] for q in sw-found); poss=[p for p in poss if min((d[g][q] for q in p if q not in found),default=0)==v]
                if v==0: found.add(g)
                if not poss: poss=[tuple(sw)]
            use.append(n)
        use.sort(); o.append({'W':W,'H':H,'수':S,'번':use[int(len(use)*.95)]+1,'평균':sum(use)/len(use)})
    return o
def g30():          # 대포 섬: 4×R, 대포 방향, 붉은 대포는 돌림판으로 함께 돌아감
    o=[]
    for R,mn in((3,5),(4,8)):
        best=None; t1=time.time()
        while time.time()-t1<20 or not best:
            I={(i,r) for i in range(4) for r in range(R) if random.random()<.85}; d={c:random.randrange(4) for c in I}; red={c for c in I if random.random()<.55}; sw={c for c in I if random.random()<.4}; s=random.randrange(4)
            if not any(c[0]==s for c in I): continue
            def fire(c,k):
                i,r=c
                while 1:
                    i+=D4[k][0]; r+=D4[k][1]
                    if (i,r) in I: return (i,r)
                    if r==R: return '끝'
                    if not(0<=i<4 and 0<=r<R): return None
            def nx(st):
                c,t=st; q=[]
                x=fire(c,(d[c]+(t if c in red else 0))%4)
                if x: q.append(('쏨',(x,t)))
                if c in sw: q.append(('돌림',(c,(t+1)%4)))
                return q
            end=lambda st:st[0]=='끝'; s0=next((s,r) for r in range(R) if (s,r) in I); w,P,rev=bfs((s0,0),nx,end)
            if not w: continue
            sh=w.count('쏨'); tn=len(w)-sh; sc=sh+tn*.6+len({p[0] for p in P})*.2
            if len(w)<=(12 if R==3 else 17) and sh>=mn and tn>=(2 if R==3 else 3) and (not best or sc>best[0]): best=(sc,{'R':R,'섬':sorted(I),'쪽':[[*c,d[c],int(c in red),int(c in sw)] for c in sorted(I)],'들':s,'답':w})
        o.append(best[1])
    return o
def g31():          # 바위 다리: 한 칸씩 밀어 용암에 넣음
    o=[]
    for W,H,rows,nb,mn in((7,7,(4,),2,5),(8,8,(3,5),3,8),(8,8,(4,5),3,10)):
        best=None; t1=time.time()
        while time.time()-t1<14 or not best:
            Lv={(i,r) for r in rows for i in range(W)}; wall={(i,r) for i in range(W) for r in range(H) if (i,r) not in Lv and r not in(0,H-1) and random.random()<.13}; s=(W//2,0); cand=[(i,r) for i in range(W) for r in range(1,rows[-1]) if (i,r) not in Lv|wall]
            if len(cand)<nb: continue
            B=frozenset(random.sample(cand,nb)); In=lambda c:0<=c[0]<W and 0<=c[1]<H
            def reach(p,B,F):
                S={p}; q=[p]
                while q:
                    c=q.pop()
                    for a,b in D4:
                        t=(c[0]+a,c[1]+b)
                        if In(t) and t not in S and t not in wall and t not in B and (t not in Lv or t in F): S.add(t); q.append(t)
                return S
            def nm(p,B,F): S=reach(p,B,F); return (min(S),B,F)
            def nx(st):
                p,B,F=st; S=reach(p,B,F); q=[]
                for b in B:
                    for k,(a,c) in enumerate(D4):
                        t=(b[0]+a,b[1]+c)
                        if (b[0]-a,b[1]-c) in S and In(t) and t not in wall and t not in B:
                            if t in Lv and t not in F: q.append(((b,k),nm(b,B-{b},F|{t})))
                            else: q.append(((b,k),nm(b,B-{b}|{t},F)))
                return q
            end=lambda st:any(r==H-1 for _,r in reach(*st)); w,P,_=bfs(nm(s,B,frozenset()),nx,end,2500)
            if not w: 
                pass
                continue
            if len(w)>=mn and len(w)<=30 and (not best or len(w)>best[0]): best=(len(w),{'W':W,'H':H,'용암':list(rows),'벽':sorted(wall),'바위':sorted(B),'들':s,'답':w})
        o.append(best[1])
    return o
def g32():          # 파수꾼: 칸(2블록) 8×H, 네 박자마다 보는 쪽이 바뀜. 한 걸음 12틱, 한 박자 36틱
    o=[]; W=8; ST=3
    for H,ng,mw in((6,2,2),(7,3,4),(7,4,5)):
        best=None; t1=time.time()
        while time.time()-t1<14 or not best:
            C=[(i,r) for i in range(W) for r in range(H)]; s=(random.choice((3,4)),0); g=(random.choice((3,4)),H-1); pil=set(random.sample([c for c in C if 0<c[1]<H-1],random.randint(6,9))); gd=[]; 
            for c in random.sample([c for c in C if c not in pil and 0<c[1]<H-1],ng):
                turn=random.choice((1,-1)); k=random.randrange(4); gd.append((c,[(k+turn*j)%4 for j in range(4)] if random.random()<.7 else [k,k,(k+2)%4,(k+2)%4]))
            sol=pil|{c for c,_ in gd}; lit=[]
            for p in range(4):
                S=set()
                for c,ks in gd:
                    i,r=c
                    while 1:
                        i+=D4[ks[p]][0]; r+=D4[ks[p]][1]
                        if not(0<=i<W and 0<=r<H) or (i,r) in sol: break
                        S.add((i,r))
                lit.append(S)
            if any(s in L for L in lit) or s in sol or g in sol: continue
            per=4*ST; L_=lambda t:lit[(t//ST)%4]
            def nx(st):
                c,t=st; q=[]
                for k,(a,b) in list(enumerate(D4))+[(4,(0,0))]:
                    u=(c[0]+a,c[1]+b)
                    if not(0<=u[0]<W and 0<=u[1]<H) or u in sol: continue
                    if u in L_(t) or u in L_(t+1) or c in L_(t+1) and k<4: continue
                    q.append((k,(u,(t+1)%per)))
                return q
            end=lambda st:st[0]==g; w,P,rev=bfs((s,0),nx,end)
            if not w: continue
            wt=w.count(4); base=abs(s[0]-g[0])+H-1; cv=sum(len(x) for x in lit)/4; sc=wt+(len(w)-base)*.7+cv*.15
            if wt>=mw and (not best or sc>best[0]): best=(sc,{'W':W,'H':H,'들':s,'날':g,'기둥':sorted(pil),'파수꾼':[[*c,ks] for c,ks in gd],'빛':[sorted(x) for x in lit],'답':w})
        o.append(best[1])
    return o
def g33(): return [{'깊이':22,'흰':3,'검':0},{'깊이':26,'흰':3,'검':2}]
def g34(): return [{'칸':3,'색':4},{'칸':4,'색':5},{'칸':4,'색':6}]
def g35():          # 보이지 않는 벽: 칸 n×n(간격 3)
    o=[]
    for n,mode,mn in((5,0,8),(5,1,11),(5,2,13)):
        while 1:
            s=(random.randrange(n),0); S={s}; op=set(); st=[s]
            while st:
                c=st[-1]; q=[(c[0]+a,c[1]+b) for a,b in D4 if 0<=c[0]+a<n and 0<=c[1]+b<n and (c[0]+a,c[1]+b) not in S]
                if not q: st.pop(); continue
                t=random.choice(q); S.add(t); op.add(tuple(sorted((c,t)))); st.append(t)
            g=(random.randrange(n),n-1); w,_,_=bfs(s,lambda c:[((c[0]+a,c[1]+b),(c[0]+a,c[1]+b)) for a,b in D4 if tuple(sorted((c,(c[0]+a,c[1]+b)))) in op],lambda c:c==g)
            if w and mn<=len(w)<=mn+6: break
        o.append({'n':n,'뒤집힘':mode,'들':s[0],'날':g[0],'뚫림':sorted(op),'답':[s]+w})
    return o
if __name__=='__main__':
    k=int(sys.argv[1]); random.seed(int(sys.argv[2]) if len(sys.argv)>2 else 7); r=globals()[f'g{k}'](); json.dump(r,open(OUT/f'{k}.json','w',encoding='utf8'),ensure_ascii=False); print(k,round(time.time()-T0),'초',[len(q['답']) if '답' in q else {a:b for a,b in q.items() if a in('번','평균','수')} for q in r],[q.get('탄') for q in r] if k==24 else '')
