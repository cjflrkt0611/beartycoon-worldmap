import json,itertools,re,math
from collections import deque
D='C:/Users/처리/Desktop/베어타이쿤 월드맵/CLI작업장/Editing/24-1/판/'; J=lambda k:json.load(open(D+f'{k}.json',encoding='utf8')); D4=[(0,1),(1,0),(0,-1),(-1,0)]
print('== 32')
for n,d in enumerate(J(32),1):
    L=[set(map(tuple,x)) for x in d['빛']]; c=tuple(d['들']); P=[c]
    for v in d['답']: c=(c[0]+D4[v][0],c[1]+D4[v][1]) if v<4 else c; P.append(c)
    # 글대로: 숫자 하나 = 한 박자(36틱)
    for st in range(1):
        bad=[(i+1,p) for i,p in enumerate(P) if p in L[(i+st)%4]]
        print(n,'글대로(한 박자에 한 숫자) 걸리는 자리',bad[:6],len(bad))
    b3=[(i+1,p) for i,p in enumerate(P) if p in L[(i//3)%4]]; print('  한 박자에 셋:',b3)
    # 한 박자 안에 갈 수 있는 칸 수별 최소 박자
    sol={tuple(q) for q in d['기둥']}|{(i,r) for i,r,_ in d['파수꾼']}
    for sp in(1,2,3,5,7):
        best=None
        for t0 in range(4):
            S={tuple(d['들'])} if tuple(d['들']) not in L[t0] else set(); t=t0
            for b in range(40):
                R=set(S)
                for _ in range(sp): R|={(x+a,y+e) for x,y in R for a,e in D4 if 0<=x+a<d['W'] and 0<=y+e<d['H'] and (x+a,y+e) not in sol|L[t%4]}
                if tuple(d['날']) in R: best=min(best or 99,b+1); break
                S={q for q in R if q not in L[(t+1)%4]}; t+=1
        print('  한 박자',sp,'칸이면 최소',best,'박자')
    # 숫자 옮길 때 1틱 정밀도
print('== 28')
NM=['붉은','푸른','노란','초록','흰']
for n,d in enumerate(J(28),1):
    N=d['n']; Vs=[]
    for v in d['판']:
        def T(s,me,t,L):
            s=s.replace('\n',' ')
            m=re.fullmatch(r'증표는 (\S+) 석상이나 (\S+) 석상에게 있다',s)
            if m: return t in(NM.index(m[1]),NM.index(m[2]))
            if s=='증표는 나에게 없다': return t!=me
            m=re.fullmatch(r'증표는 (\S+) 석상에게 (있|없)다',s)
            if m: return (t==NM.index(m[1]))==(m[2]=='있')
            m=re.fullmatch(r'(\S+) 석상은 (거짓말|참말)을 한다',s); return (NM.index(m[1]) in L)==(m[2]=='거짓말')
        ok=[(t,L) for t in range(N) for L in itertools.combinations(range(N),d['거짓수']) if all(T(s,i,t,L)==(i not in L) for i,s in enumerate(v['말']))]; Vs.append(v['말']); print(n,ok,v['답'],'OK' if len(ok)==1 and ok[0][0]==v['답'] else '!!')
    print('  같은 판',[(i,j) for i in range(5) for j in range(i) if Vs[i]==Vs[j]])
print('== 23')
for n,d in enumerate([J(23)[0],J(23)[2]],1):
    E={}
    for p,q in d['짝']: E.setdefault(p[0],[]).append(q[0]); d['한쪽'] or E.setdefault(q[0],[]).append(p[0])
    def dist(s):
        S={s:0}; Q=deque([s])
        while Q:
            u=Q.popleft()
            for v in E.get(u,[]):
                if v not in S: S[v]=S[u]+1; Q.append(v)
        return S
    print(n,'들',d['들'],'날',d['날'],{b:dist(b).get(d['날']) for b in dist(d['들'])})
print('== 24 대각선')
for n,d in enumerate(J(24),1):
    N=d['n']; G=d['판']; g=(d['날'],N)
    at=lambda i,r:2 if (i,r)==g else 1 if not(0<=i<N and 0<=r<N) else G[i][r]
    def ride(i,r,rot):
        k=None; seen=set()
        while 1:
            v=at(i,r)
            if v>=4: k=(v-4+rot)%4
            elif v in(2,3): return i,r
            if (i,r,k) in seen: return None
            seen.add((i,r,k)); a,b=i+D4[k][0],r+D4[k][1]
            if at(a,b)==1: return i,r
            i,r=a,b
    def solve(diag):
        s=(d['들'],0,0); P={s:0}; Q=deque([s])
        while Q:
            u=Q.popleft(); i,r,rot=u
            if (i,r)==g: return P[u]
            for a in(-1,0,1):
                for b in(-1,0,1):
                    if (a,b)==(0,0) or (a and b and (not diag or at(i+a,r)==1 or at(i,r+b)==1)): continue
                    v=at(i+a,r+b)
                    if v==1: continue
                    t=(i+a,r+b) if v<4 else ride(i+a,r+b,rot)
                    if t is None: continue
                    w=(t[0],t[1],(rot+1)%4 if at(*t)==3 and t!=(i,r) else rot)
                    if w not in P: P[w]=P[u]+1; Q.append(w)
    # 화살을 한 번도 안 타고(대각선만으로) 갈 수 있나
    def noride():
        S={(d['들'],0)}; q=list(S)
        while q:
            i,r=q.pop()
            if (i,r)==g: return True
            for a in(-1,0,1):
                for b in(-1,0,1):
                    t=(i+a,r+b)
                    if t in S or at(*t)==1 or at(*t)>=4 or (a and b and (at(i+a,r)==1 or at(i,r+b)==1)): continue
                    S.add(t); q.append(t)
        return False
    print(n,'정답 길이',len(d['답']),'곧은 걸음',solve(0),'대각선 허용',solve(1),'화살 안 타고 대각선만',noride())
print('== 25 위에서 뛰어내리기')
for n,d in enumerate(J(25),1):
    R=d['R']; h={(i,r):d['높이'][i][r] for i in range(3) for r in range(R)}; h[1,-1]=h[1,R]=2; bt={(i,r):d['단추'][i][r] for i in range(3) for r in range(R)}; bt[1,-1]=d['들단추']; bt[1,R]=None; NB={}
    for a,b in d['이음']: a,b=tuple(a),tuple(b); NB.setdefault(a,[]).append(b); NB.setdefault(b,[]).append(a)
    s=((1,-1),d['처음']); P={s:None}; Q=deque([s])
    while Q:
        u=Q.popleft(); c,L=u
        if c==(1,R): break
        o=[]
        for t in NB[c]:
            if h[c]>=L and h[t]==L: o.append(('걷기/뛰어내림',(t,L)))
        b=bt[c]
        if b is not None and b!=L:
            if h[c]>=b: o.append((f'누름{b}',(c,b)))
            if h[c]>=L: o+=[(f'타기{b}',(t,b)) for t in NB[c] if h[t]==b]
        for m,t in o:
            if t not in P: P[t]=(u,m); Q.append(t)
    w=[]
    while P[u]: w.append((P[u][1],u[0])); u=P[u][0]
    print(n,'정답',len(d['답']),'→',len(w),w[::-1])
