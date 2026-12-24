"""사당 3~20호 퍼즐판 만들기와 풀이 확인. 인자: 번호 → 판/<번호>.json. 좌표 (i,r): i 는 +x 쪽, r 은 +z(안쪽) 쪽"""
import sys,json,random,itertools,time,math; from collections import deque; from pathlib import Path
D4=[(0,1),(1,0),(0,-1),(-1,0)]        # 0:+z 1:+x 2:-z 3:-x
OUT=Path(__file__).resolve().parent/'판'; T0=time.time(); LIM=45; more=lambda f=1.:time.time()-T0<LIM*f
def g3():        # 다섯 화로: 글귀로 차례 알아내기(셋째 방은 하나가 거짓)
    N=['붉은 불','푸른 불','흰 불','초록 불','보라 불']; P=list(itertools.permutations(range(5))); C=[]      # p[k]=k번 색의 차례(0~4)
    for a in range(5):
        C+=[(f'{N[a]}은 처음이 아니다',lambda p,a=a:p[a]!=0),(f'{N[a]}은 마지막이 아니다',lambda p,a=a:p[a]!=4),(f'{N[a]}은 홀수 번째에 켠다',lambda p,a=a:p[a]%2==0),(f'{N[a]}은 짝수 번째에 켠다',lambda p,a=a:p[a]%2==1)]
        for b in range(5):
            if a!=b: C+=[(f'{N[a]}은 {N[b]}보다 먼저다',lambda p,a=a,b=b:p[a]<p[b])]
            if a<b: C+=[(f'{N[a]}과 {N[b]}은 잇따르지 않는다',lambda p,a=a,b=b:abs(p[a]-p[b])!=1),(f'{N[a]}과 {N[b]}은 잇따라 켠다',lambda p,a=a,b=b:abs(p[a]-p[b])==1),(f'{N[a]}과 {N[b]} 사이에 불이 꼭 하나 있다',lambda p,a=a,b=b:abs(p[a]-p[b])==2)]
    V=[[f(p) for p in P] for _,f in C]; o=[]
    for st,n in((1,4),(2,4),(3,5)):
        while True:
            q=random.sample(range(len(C)),n); cnt=[sum(V[c][k] for c in q) for k in range(120)]; ok=[k for k in range(120) if cnt[k]==(n-1 if st==3 else n)]
            if len(ok)!=1: continue
            if st<3 and any(sum(all(V[c][k] for c in q if c!=e) for k in range(120))<2 for e in q): continue
            if st>1 and sum('먼저' in C[c][0] for c in q)>2: continue
            if len({C[c][0][:3] for c in q})<3: continue
            break
        o.append({'글':[C[c][0] for c in q],'차례':list(P[ok[0]])})
    return o
PER,ON,WARN,HOP=80,40,10,12
def g4():        # 식은 용암: 무리 넷이 번갈아 굳음
    def alive(g,t): return (t-g*20)%PER<ON
    def solve(G,R):
        Q=deque(); S={}
        for t in range(PER):
            for i in range(4):
                if all(alive(G[0][i],t+k) for k in(HOP,HOP+4)): S[(i,0,(t+HOP)%PER)]=None; Q.append((i,0,(t+HOP)%PER,1,t))
        best=None
        while Q:
            i,r,t,n,t0=Q.popleft()
            if r==R-1 and alive(G[r][i],t): return S,(i,r,t),n
            nx=[]
            if alive(G[r][i],t+1): nx.append((i,r,(t+1)%PER,n,None))
            for a,b in D4:
                I,K=i+a,r+b
                if 0<=I<4 and 0<=K<R and all(alive(G[K][I],t+k) for k in(HOP,HOP+4)) and alive(G[r][i],t+2): nx.append((I,K,(t+HOP)%PER,n+1,None))
            for q in nx:
                if q[:3] not in S: S[q[:3]]=(i,r,t); Q.append((*q[:4],None))
    o=[]
    for R in(5,6):
        best=None
        for _ in range(4000):
            G=[[random.randrange(4) for _ in range(4)] for _ in range(R)]; z=solve(G,R)
            if z and (best is None or z[2]>best[0]): best=(z[2],G,z)
            if not more(.5 if R==5 else 1): break
        n,G,(S,e,_)=best; p=[e]
        while S[p[-1]]: p.append(S[p[-1]])
        o.append({'무리':G,'뛰기':n,'길':[q for q in p[::-1]]})
    return o
def beam(W,H,src,M,ori,gem,wall):
    (i,r),d=src; seen=set(); path=[]
    while True:
        i+=D4[d][0]; r+=D4[d][1]
        if not(0<=i<W and 0<=r<H) or (i,r) in wall: return seen,path
        path.append((i,r))
        if (i,r) in gem: seen.add((i,r))
        if (i,r) in M: d=([1,0,3,2] if ori[M[(i,r)]]==0 else [3,2,1,0])[d]
def g5():        # 거울: 한 줄기로 보석을 모두 지남
    o=[]
    for W,H,k,g,f in((5,5,7,3,.4),(7,6,11,5,1)):
        best=None
        while more(f):
            cs=[(i,r) for i in range(W) for r in range(H)]; random.shuffle(cs); M={c:n for n,c in enumerate(cs[:k])}; gem=set(cs[k:k+g]); wall=set(cs[k+g:k+g+3]); src=((W//2,-1),0)
            if (W//2,0) in wall: continue
            sol=[]; use=0
            for b in range(1<<k):
                ori=[b>>n&1 for n in range(k)]; s,p=beam(W,H,src,M,ori,gem,wall)
                if len(s)==g: sol.append((ori,len({c for c in p if c in M})))
                if len(sol)>8: break
            if not sol or len(sol)>8: continue
            u=min(s[1] for s in sol); q=(u-len(sol)*.5,)
            if best is None or q>best[0]: best=(q,M,gem,wall,sol,src)
        q,M,gem,wall,sol,src=best; b0=[1-v for v in sol[0][0]]
        for _ in range(50):
            s0=[random.randrange(2) for _ in range(k)]
            if min(sum(a!=b for a,b in zip(s0,s[0])) for s in sol)>=3 and len(beam(W,H,src,M,s0,gem,wall)[0])<=1: b0=s0; break
        o.append({'W':W,'H':H,'거울':[[*c] for c in M],'처음':b0,'답':[s[0] for s in sol],'보석':[*map(list,gem)],'벽':[*map(list,wall)],'쓰는거울':q[0]})
    return o
def g6():        # 모래시계: 발판 k개, 문 k개. 시간(틱)은 한 차례만 맞게
    o=[]
    for k,f in((3,.2),(4,.5),(5,1)):
        best=None
        while more(f):
            pts=[(random.randrange(-9,9),random.randrange(1,10)) for _ in range(k)]
            if any(math.dist(a,b)<4.3 for a,b in itertools.combinations(pts,2)): continue
            gate=[(0,13+2*i) for i in range(k)]; dn=random.sample(range(k),k)       # 발판 n → 문 dn[n]
            def slack(od,sp,T=None):
                t=0; at={}; p=None
                for n in od: t+=0 if p is None else max(math.dist(p,pts[n])-1.4,0)/sp; at[n]=t; p=pts[n]
                e=t+math.dist(p,(0,12))/sp; use=[e+(gate[dn[n]][1]+1-12)/sp-at[n] for n in range(k)]; return use
            od=random.sample(range(k),k); T=[math.ceil((u*1.12+.4)*20) for u in slack(od,5.)]; good=[q for q in itertools.permutations(range(k)) if all(u*20<=t for u,t in zip(slack(q,7.),T))]; q5=[q for q in itertools.permutations(range(k)) if all(u*20<=t for u,t in zip(slack(q,5.6),T))]
            q=-len(good)-len(q5)*2-abs(max(T)-min(T))*.002
            if best is None or q>best[0]: best=(q,pts,dn,T,od,len(good),len(q5))
        q,pts,dn,T,od,a,b=best; o.append({'발판':pts,'문':dn,'틱':T,'차례':od,'되는차례_빠르게':a,'되는차례_달리기':b})
    return o
def g7():        # 저울
    o=[]
    for n,lo,hi in((6,3,19),(8,5,39),(7,2,15)):
        while True:
            w=random.sample(range(lo,hi+1),n); s=sum(w)
            if s%2: continue
            q=[b for b in range(1<<(n-1)) if sum(w[i] for i in range(n) if b>>i&1)*2==s]
            if len(q)==1 and 2<bin(q[0]).count('1')<n-1: break
        o.append({'무게':w,'답':[1 if q[0]>>i&1 else 2 for i in range(n)]})
    return o
def g8():        # 바람길: 네 줄기 가운데 하나
    o=[]
    for R in(4,4):
        while True:
            p=[random.randrange(4)]
            while len(p)<R: p.append(max(0,min(3,p[-1]+random.choice((-1,0,1)))))
            if len(set(p))>=3 and p not in [q['길'] for q in o]: break
        o.append({'길':p})
    return o
ROT=lambda m,k=1:((m<<k)|(m>>(4-k)))&15
def g9():        # 번개: 모든 판이 이어지는 돌림 하나
    def uniq(n,sh,src):        # 답 세기(둘까지)
        A=[[None]*n for _ in range(n)]; cnt=0; t=[0]; cells=[(i,r) for r in range(n) for i in range(n)]; res=[]
        def rec(k):
            nonlocal cnt; t[0]+=1
            if cnt>1 or t[0]>60000: return
            if k==len(cells):
                S={src}; Q=[src]
                while Q:
                    i,r=Q.pop()
                    for d,(a,b) in enumerate(D4):
                        if A[i][r]>>d&1 and (i+a,r+b) not in S: S.add((i+a,r+b)); Q.append((i+a,r+b))
                if len(S)==n*n: cnt+=1; res.append([q[:] for q in A])
                return
            i,r=cells[k]
            for m in {ROT(sh[i][r],q) for q in range(4)}:
                if (r==0 and m>>2&1) or (i==0 and m>>3&1) or (r==n-1 and m&1) or (i==n-1 and m>>1&1): continue
                if r>0 and (m>>2&1)!=(A[i][r-1]&1): continue
                if i>0 and (m>>3&1)!=(A[i-1][r]>>1&1): continue
                A[i][r]=m; rec(k+1)
        rec(0); return cnt if t[0]<=60000 else 9,res
    o=[]
    for n in(4,5,6):
        while True:
            M=[[0]*n for _ in range(n)]; src=(n//2,0); S={src}; E=[(src,d) for d in range(4)]
            while len(S)<n*n:
                (i,r),d=E.pop(random.randrange(len(E))); a,b=i+D4[d][0],r+D4[d][1]
                if 0<=a<n and 0<=b<n and (a,b) not in S and bin(M[i][r]).count('1')<3: M[i][r]|=1<<d; M[a][b]|=1<<((d+2)%4); S.add((a,b)); E+=[((a,b),q) for q in range(4)]
                if not E: break
            if len(S)<n*n: continue
            if n>5 or not more(.8) or uniq(n,M,src)[0]==1: break
        o.append({'n':n,'답':M,'처음':[[ROT(M[i][r],random.choice((1,2,3))) for r in range(n)] for i in range(n)],'샘':src})
    return o
SHP={'F':[(1,0),(2,0),(0,1),(1,1),(1,2)],'P':[(0,0),(1,0),(0,1),(1,1),(0,2)],'S':[(1,0),(2,0),(0,1),(1,1)],'V':[(0,0),(1,0),(2,0),(0,1),(0,2)],'X':[(1,0),(0,1),(1,1),(2,1),(1,2)]}
def trn(s,k,mir=0):
    q=[(-x,y) if mir else (x,y) for x,y in s]
    for _ in range(k): q=[(y,-x) for x,y in q]
    a,b=min(x for x,_ in q),min(y for _,y in q); return sorted((x-a,y-b) for x,y in q)
def g10():       # 별자리: 천장 22×15. 둘째 방은 거울상이 다른 별자리
    o=[]
    for kinds,tot in(([('V',0),('X',0),('P',0),('S',0)],17),([('F',0),('F',1),('P',0),('P',1),('S',0)],21)):
        W,H=22,15
        while True:
            cn=[random.randrange(2,8) for _ in kinds]
            if sum(cn)!=tot or len(set(cn))<len(cn)-1: continue
            occ=set(); st=[]; bad=False
            for k,n in enumerate(cn):
                for _ in range(n):
                    for t in range(400):
                        s=trn(SHP[kinds[k][0]],random.randrange(4),kinds[k][1]); a,b=random.randrange(W-2),random.randrange(H-2); q=[(x+a,y+b) for x,y in s]
                        if all(0<=x<W and 0<=y<H and (x+dx,y+dy) not in occ for x,y in q for dx in(-1,0,1) for dy in(-1,0,1)): occ|=set(q); st+=q; break
                    else: bad=True; break
                if bad: break
            if not bad: break
        o.append({'별':st,'수':cn,'모양':[trn(SHP[a],0,m) for a,m in kinds]})
    return o
def g11():       # 얼음 미끄럼
    def moves(n,B,ex):
        def go(c,d):
            i,r=c
            while True:
                a,b=i+D4[d][0],r+D4[d][1]
                if (a,b)==(ex,n): return 'E'
                if not(0<=a<n and 0<=b<n) or (a,b) in B: return (i,r)
                i,r=a,b
        return go
    o=[]
    for n,k,f in((9,12,.25),(11,18,.55),(12,22,1)):
        best=None
        while more(f):
            s=n//2; B={(random.randrange(n),random.randrange(n)) for _ in range(k)}-{(s,0)}; ex=random.randrange(1,n-1); go=moves(n,B,ex)
            if (ex,n-1) in B: continue
            c0=go((s,-1),0); S={c0:(None,0)}; Q=deque([c0])
            while Q:
                c=Q.popleft()
                if c=='E': break
                for d in range(4):
                    e=go(c,d)
                    if e!=c and e not in S: S[e]=(c,d); Q.append(e)
            if 'E' not in S: continue
            E_={c:[go(c,d) for d in range(4)] for c in S if c!='E'}; back={'E'}; g=1        # 갇히는 자리가 없는 판만
            while g:
                g=0
                for c in E_:
                    if c not in back and any(e in back for e in E_[c]): back.add(c); g=1
            full=set(E_); QQ=list(full)
            while QQ:
                c=QQ.pop()
                for d in range(4):
                    e=go(c,d)
                    if e!='E' and e not in full: full.add(e); QQ.append(e); E_[e]=[go(e,q) for q in range(4)]
            g=1
            while g:
                g=0
                for c in full:
                    if c not in back and any(e in back for e in E_[c]): back.add(c); g=1
            if full-back: continue
            p=[]; c='E'
            while S[c][0] is not None: p.append(S[c][1]); c=S[c][0]
            q=len(p)+len(S)*.05
            if best is None or q>best[0]: best=(q,B,ex,p[::-1],len(S))
        q,B,ex,p,m=best; o.append({'n':n,'벽':[*map(list,B)],'들':n//2,'날':ex,'답':p,'멈출곳':m})
    return o
def g12():       # 얼음덩이: 밀면 벽까지 미끄러짐
    def reach(n,W_,bx,p):
        S={p}; Q=[p]
        while Q:
            i,r=Q.pop()
            for a,b in D4:
                c=(i+a,r+b)
                if 0<=c[0]<n and 0<=c[1]<n and c not in W_ and c not in bx and c not in S: S.add(c); Q.append(c)
        return S
    def solve(n,W_,bx,p,tg):
        s0=(tuple(sorted(bx)),min(reach(n,W_,bx,p))); S={s0:None}; Q=deque([s0])
        while Q and len(S)<25000:
            s=Q.popleft(); b=set(s[0])
            if b==tg:
                o=[]
                while S[s]: o.append(S[s][1]); s=S[s][0]
                return o[::-1],len(S)
            R=reach(n,W_,b,s[1])
            for c in s[0]:
                for d,(x,y) in enumerate(D4):
                    if (c[0]-x,c[1]-y) not in R: continue
                    e=c
                    while 0<=e[0]+x<n and 0<=e[1]+y<n and (e[0]+x,e[1]+y) not in W_ and (e[0]+x,e[1]+y) not in b: e=(e[0]+x,e[1]+y)
                    if e==c: continue
                    B=(b-{c})|{e}; t=(tuple(sorted(B)),min(reach(n,W_,B,(c[0]-x,c[1]-y))))
                    if t not in S: S[t]=(s,[list(c),d]); Q.append(t)
        return None
    o=[]
    for n,k,wl,f in((7,2,8,.2),(8,2,11,.5),(8,3,11,1)):
        best=None
        while more(f):
            cs=[(i,r) for i in range(n) for r in range(n) if r>0 or i!=n//2]; random.shuffle(cs); W_=set(cs[:wl]); bx=set(cs[wl:wl+k]); tg=set(cs[wl+k:wl+2*k]); p=(n//2,0)
            if (n//2,n-1) in W_ or (n//2-1,n-1) in W_: continue
            z=solve(n,W_,bx,p,tg)
            if z and len(z[0])>=3 and (best is None or len(z[0])>len(best[3])): best=(W_,bx,tg,*z)
        W_,bx,tg,a,m=best; o.append({'n':n,'벽':[*map(list,W_)],'덩이':[*map(list,bx)],'목표':[*map(list,tg)],'답':a,'상태':m})
    return o
def g13():       # 물통
    o=[]
    for cap,s0,tg,tap in(((5,3),(0,0),(4,None),1),((8,5,3),(8,0,0),(4,4,0),0),((10,7,3),(10,0,0),(5,5,0),0)):
        n=len(cap); A=[('붓',a,b) for a in range(n) for b in range(n) if a!=b]+([('채',a,a) for a in range(n)]+[('비',a,a) for a in range(n)] if tap else []); S={s0:None}; Q=deque([s0])
        while Q:
            s=Q.popleft()
            if all(t is None or a==t for a,t in zip(s,tg)): break
            for k,(q,a,b) in enumerate(A):
                l=list(s)
                if q=='붓': m=min(l[a],cap[b]-l[b]); l[a]-=m; l[b]+=m
                else: l[a]=cap[a] if q=='채' else 0
                if tuple(l) not in S: S[tuple(l)]=(s,k); Q.append(tuple(l))
        p=[]
        while S[s]: p.append(S[s][1]); s=S[s][0]
        o.append({'통':cap,'처음':s0,'목표':tg,'손잡이':A,'답':p[::-1]})
    return o
def g14():       # 구슬: 같은 색 판은 함께 돎
    def run(W,H,M,st,ho):
        i,r=st; d=0; n=0
        while n<60:
            n+=1
            if (i,r)==ho: return True
            if not(0<=i<W and 0<=r<H): return False
            m=M[i][r]
            if not m>>((d+2)%4)&1: return False
            d=[q for q in range(4) if m>>q&1 and q!=(d+2)%4][0]; i+=D4[d][0]; r+=D4[d][1]
        return False
    o=[]
    for W,H,g,st,f in((4,4,4,[1],.3),(6,5,6,[1,4],1)):
        best=None
        while more(f):
            G=[[random.randrange(g) for _ in range(H)] for _ in range(W)]; M=[[ROT(random.choice((3,3,5)),random.randrange(4)) for r in range(H)] for i in range(W)]; c0=[random.randrange(4) for _ in range(g)]; used=set(); ho=[]
            for a in st:
                p=[(a,0)]; L=random.randrange(H+2,H+7)
                while len(p)<=L:
                    nb=[(p[-1][0]+x,p[-1][1]+y) for x,y in D4]; nb=[q for q in nb if 0<=q[0]<W and 0<=q[1]<=H and q not in p and q not in used]
                    if not nb: break
                    p.append(random.choice(nb))
                    if p[-1][1]==H: break
                if p[-1][1]!=H or len(p)<H+3: break
                q=[(a,-1)]+p
                for u,v,t in zip(q,q[1:],q[2:]): m=sum(1<<D4.index((z[0]-v[0],z[1]-v[1])) for z in(u,t)); M[v[0]][v[1]]=ROT(m,(-c0[G[v[0]][v[1]]])%4)
                used|=set(p); ho.append(p[-1])
            if len(ho)<len(st): continue
            sol=[]
            for c in itertools.product(range(4),repeat=g):
                N=None; ok=True
                for a,h in zip(st,ho):
                    i,r,d,n=a,0,0,0
                    while True:
                        if (i,r)==h: break
                        if not(0<=i<W and 0<=r<H) or n>40: ok=False; break
                        m=ROT(M[i][r],c[G[i][r]])
                        if not m>>((d+2)%4)&1: ok=False; break
                        d=[q for q in range(4) if m>>q&1 and q!=(d+2)%4][0]; i+=D4[d][0]; r+=D4[d][1]; n+=1
                    if not ok: break
                if ok: sol.append(c)
                if len(sol)>16: break
            if sol and len(sol)<=16:
                q=min(sum(1 for v in s if v) for s in sol)*3-len(sol)*.5+min(sum(s) for s in sol)*.1+5*len(set(min(sol,key=sum)))-3*max(min(sol,key=sum).count(v) for v in range(4))
                if best is None or q>best[0]: best=(q,G,M,ho,sol)
        q,G,M,ho,sol=best; o.append({'W':W,'H':H,'무리':G,'처음':M,'샘':st,'구멍':[h[0] for h in ho],'답':list(min(sol,key=sum)),'답수':len(sol),'무리수':g})
    return o
def g15():       # 돌아가는 미로 6×6, 색 셋
    n=6; best=None
    while more():
        h=set(); tur=[]; stat={}      # 벽: ('H',i,j) = i열 위의 가로벽 줄 j(1..5), ('V',i,j)= 세로벽 줄 i(1..5), j행
        for a in range(1,n):
            for b in range(1,n):
                if (a+b)%2==0:
                    if random.random()<.75: tur.append((a,b,random.randrange(3),random.randrange(2)))
                    else:
                        for s in(('H',a-1,b),('H',a,b),('V',a,b-1),('V',a,b)):
                            if random.random()<.5: h.add(s)
                else:
                    for s,edge in((('H',0,b),a==1),(('H',n-1,b),a==n-1),(('V',a,0),b==1),(('V',a,n-1),b==n-1)):
                        if edge and random.random()<.6: h.add(s)
        cs=[(i,j) for i in range(n) for j in range(n)]; st=(random.choice((2,3)),0); ex=(random.choice((2,3)),n-1); pads={}
        for c in range(3):
            for q in random.sample(cs,2):
                if q not in pads and q not in(st,ex): pads[q]=c
        W=[set(h) for _ in range(8)]
        for b in range(8):
            for a_,b_,c,o in tur: W[b]|={('H',a_-1,b_),('H',a_,b_)} if (b>>c&1)^o else {('V',a_,b_-1),('V',a_,b_)}
        S={(st,0):None}; Q=deque([(st,0)]); g=None
        while Q:
            s=Q.popleft(); (i,j),b=s
            if (i,j)==ex: g=s; break
            N=[]
            if (i,j) in pads: N.append(((i,j),b^(1<<pads[(i,j)])))
            for d,(x,y) in enumerate(D4):
                I,J=i+x,j+y
                if 0<=I<n and 0<=J<n and (('H',i,max(j,J)) if y else ('V',max(i,I),j)) not in W[b]: N.append(((I,J),b))
            for t in N:
                if t not in S: S[t]=s; Q.append(t)
        if not g: continue
        p=[g]
        while S[p[-1]]: p.append(S[p[-1]])
        p=p[::-1]; tg=sum(1 for a,b in zip(p,p[1:]) if a[1]!=b[1]); q=tg*4+len(p)
        if best is None or q>best[0]: best=(q,h,tur,pads,st,ex,p,tg)
    q,h,tur,pads,st,ex,p,tg=best; return [{'n':n,'벽':[*map(list,h)],'돌문':tur,'발판':[[*k,c] for k,c in pads.items()],'들':st,'날':ex,'답':p,'발판수':tg}]
def g16(): return [{'길이':[5,7,9]}]
def g17():       # 버섯 등불
    o=[]
    for n,mn in((3,5),(4,6),(5,13)):
        N=n*n; mask=[sum(1<<(b*n+a) for a,b in((i,r),(i+1,r),(i-1,r),(i,r+1),(i,r-1)) if 0<=a<n and 0<=b<n) for r in range(n) for i in range(n)]
        # 비어 있는 해(널공간)
        rows=[(m,1<<k) for k,m in enumerate(mask)]; bas=[]; nul=[]
        for m,c in rows:
            for bm,bc in bas:
                if m^bm<m: m^=bm; c^=bc
            if m: bas.append((m,c)); bas.sort(reverse=True)
            else: nul.append(c)
        while True:
            x=random.getrandbits(N); al=[x]
            for z in nul: al+=[a^z for a in al]
            x=min(al,key=lambda a:bin(a).count('1'))
            if bin(x).count('1')>=mn: break
        off=0
        for k in range(N):
            if x>>k&1: off^=mask[k]
        o.append({'n':n,'꺼짐':[[k%n,k//n] for k in range(N) if off>>k&1],'답':[[k%n,k//n] for k in range(N) if x>>k&1]})
    return o
def g18(): return [{'n':5,'색':2,'거울':0,'겹':0},{'n':5,'색':3,'거울':1,'겹':0},{'n':5,'색':2,'거울':0,'겹':1}]
PIC={'별':['.....#.....','.....#.....','....###....','....###....','###########','.#########.','..#######..','..#######..','.####.####.','.##.....##.','#.........#'],
 '물고기':['...........','....###....','#..#####...','##########.','###########','#######.###','###########','##########.','#..#####...','....###....','...........'],
 '왕관':['...........','#....#....#','#...###...#','##..###..##','###.###.###','###########','###########','###########','...........','###########','###########'],
 '잎':['.........##','......####.','....######.','...#######.','..####.###.','..###.####.','.###.####..','.##.#####..','.#.####....','.#.........','#..........'],
 '달':['...####....','..####.....','.####......','.###.......','####.......','####.......','####.......','.####.....#','.#########.','..#######..','....###....'],
 '열쇠':['...###.....','..#...#....','..#...#....','...###.....','....#......','....#......','....#......','....###....','....#......','....###....','....#......']}
def g19():
    o=[]; nm=list(PIC)
    for k,(d,ps) in enumerate((((15),['별']),((15),['물고기','왕관']),((15),['잎','달','열쇠']))):
        spots=[]; 
        while len(spots)<len(ps):
            e=(random.randrange(-7,8)+.5,random.randrange(1,6)+.5)
            if all(math.dist(e,q)>=4.5 for q in spots): spots.append(e)
        cs={1:[0],2:[-4.5,4.5],3:[-6,0,6]}[len(ps)]; random.shuffle(cs); L=[]
        for e,p,cx in zip(spots,ps,cs):
            px=.5 if len(ps)<3 else .42; C=(cx,4.4,14.6); q=[]
            for y,row in enumerate(PIC[p]):
                for x,c in enumerate(row):
                    if c=='#':
                        t=random.uniform(.42,1.); X,Y,Z=C[0]-(x-5)*px,C[1]+(5-y)*px,C[2]; E=(e[0],1.62,e[1]); q.append([round(E[0]+(X-E[0])*t,4),round(E[1]+(Y-E[1])*t,4),round(E[2]+(Z-E[2])*t,4),round(px*t*1.03,4)])
            L.append({'이름':p,'눈':e,'가운데':C,'점':q})
        o.append(L)
    return o
def g20():       # 한 번만 밟는 다리
    def ham(n,m,H,s,e,lim=200000):
        free={(i,r) for i in range(n) for r in range(m)}-H; N=len(free); cnt=[0,0]; res=[]
        def rec(c,S,p):
            cnt[1]+=1
            if cnt[0]>40 or cnt[1]>lim: return
            if len(p)==N:
                if c==e: cnt[0]+=1; res or res.append(p[:])
                return
            if c==e: return
            nb=[(c[0]+a,c[1]+b) for a,b in D4]; nb=[q for q in nb if q in free and q not in S]
            for q in nb:
                S.add(q); p.append(q); rec(q,S,p); p.pop(); S.discard(q)
        rec(s,{s},[s]); return (cnt[0],res[0]) if res and cnt[1]<=lim else None
    o=[]
    for n,m,k,f in((5,5,3,.2),(6,6,6,.5),(7,7,9,1)):
        best=None
        while more(f):
            s=(random.randrange(n),0); p=[s]
            while True:
                nb=lambda c,ex=():[q for q in((c[0]+x,c[1]+y) for x,y in D4) if 0<=q[0]<n and 0<=q[1]<m and q not in p and q not in ex]
                N=nb(p[-1])
                if not N: break
                p.append(min(N,key=lambda q:len(nb(q))+random.random()*1.6))
            if p[-1][1]!=m-1 or n*m-len(p)>k or n*m-len(p)<2: continue
            e=p[-1]; H={(i,r) for i in range(n) for r in range(m)}-set(p)
            z=ham(n,m,H,s,e,60000)
            if z and (best is None or z[0]<best[0]): best=(z[0],H,s,e,z[1])
            if best and best[0]==1: break
        c,H,s,e,p=best; o.append({'n':n,'m':m,'구멍':[*map(list,H)],'들':s,'날':e,'답':p,'답수':c})
    return o
if __name__=='__main__':
    k=sys.argv[1]; random.seed(2412+int(k)); o=globals()['g'+k](); (OUT/f'{k}.json').write_text(json.dumps(o,ensure_ascii=False),encoding='utf8')
    sm=[{a:(v if isinstance(v,(int,float,str)) else len(v)) for a,v in (q.items() if isinstance(q,dict) else [('그림',len(q))])} for q in o]; print(k,round(time.time()-T0),'초',sm)
