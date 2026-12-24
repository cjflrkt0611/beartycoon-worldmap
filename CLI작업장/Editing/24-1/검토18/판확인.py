import json,itertools,sys
from pathlib import Path; H=Path(__file__).resolve().parent.parent; J=lambda k:json.load(open(H/f'판/{k}.json',encoding='utf8'))
D4=[(0,1),(1,0),(0,-1),(-1,0)]; ROT=lambda m,k=1:((m<<k)|(m>>(4-k)))&15
import re
# 3
N=['붉은 불','푸른 불','흰 불','초록 불','보라 불']
def f(g,p):
    a=[(g.index(n),i) for i,n in enumerate(N) if n in g]; a.sort(); a=[i for _,i in a]; x=p[a[0]]; y=p[a[1]] if len(a)>1 else None
    if '처음이 아니다' in g: return x!=0
    if '마지막이 아니다' in g: return x!=4
    if '홀수' in g: return x%2==0
    if '짝수' in g: return x%2==1
    if '먼저' in g: return x<y
    if '잇따르지' in g: return abs(x-y)!=1
    if '잇따라' in g: return abs(x-y)==1
    if '사이에' in g: return abs(x-y)==2
    raise Exception(g)
for k,d in enumerate(J(3),1):
    n=len(d['글'])-(k==3); print(3,k,'답',[p for p in itertools.permutations(range(5)) if sum(f(g,p) for g in d['글'])==n],d['차례'])
# 5
for d in J(5):
    W,Hh=d['W'],d['H']; M={tuple(c):n for n,c in enumerate(d['거울'])}; gem={tuple(c) for c in d['보석']}; wall={tuple(c) for c in d['벽']}; k=len(M); sol=[]
    for b in range(1<<k):
        o=[b>>n&1 for n in range(k)]; i,r,q=W//2,-1,0; s=set(); u=0
        while 1:
            i+=D4[q][0]; r+=D4[q][1]
            if not(0<=i<W and 0<=r<Hh) or (i,r) in wall: break
            if (i,r) in gem: s.add((i,r))
            if (i,r) in M: q=([1,0,3,2] if o[M[i,r]]==0 else [3,2,1,0])[q]
        if s==gem: sol.append(o)
    print(5,'답 수',len(sol),'거울',k,sol[:3])
for d in J(7):
    w=d['무게']; s=sum(w); q=[b for b in range(1<<len(w)-1) if sum(w[i] for i in range(len(w)) if b>>i&1)*2==s]; print(7,w,'나누는 법',len(q))
# 9 유일성: 가장자리/이웃 맞춤 + 연결
def cnt(d,lim=3,cap=3000000):
    n=d['n']; A=[[0]*n for _ in range(n)]; src=tuple(d['샘']); c=[0,0]; cells=[(i,r) for r in range(n) for i in range(n)]
    def rec(k):
        c[1]+=1
        if c[0]>=lim or c[1]>cap: return
        if k==len(cells):
            S={src};Q=[src]
            while Q:
                i,r=Q.pop()
                for q,(a,b) in enumerate(D4):
                    e=(i+a,r+b)
                    if A[i][r]>>q&1 and 0<=e[0]<n and 0<=e[1]<n and A[e[0]][e[1]]>>((q+2)%4)&1 and e not in S: S.add(e);Q.append(e)
            c[0]+=len(S)==n*n; return
        i,r=cells[k]
        for m in {ROT(d['처음'][i][r],q) for q in range(4)}:
            if (r==0 and m>>2&1)or(i==0 and m>>3&1)or(r==n-1 and m&1)or(i==n-1 and m>>1&1): continue
            if r and (m>>2&1)!=(A[i][r-1]&1): continue
            if i and (m>>3&1)!=(A[i-1][r]>>1&1): continue
            A[i][r]=m; rec(k+1)
    rec(0); return c
for d in J(9): print(9,d['n'],'맞물린 답 수',cnt(d))
# 10
for k,d in enumerate(J(10),1):
    st={tuple(s) for s in d['별']}; comp=[]; L=set(st)
    while L:
        q=[L.pop()]; C=set(q)
        while q:
            x,y=q.pop()
            for a in(-1,0,1):
                for b in(-1,0,1):
                    if (x+a,y+b) in L: L.discard((x+a,y+b)); C.add((x+a,y+b)); q.append((x+a,y+b))
        comp.append(C)
    def nz(s): a=min(x for x,_ in s);b=min(y for _,y in s); return frozenset((x-a,y-b) for x,y in s)
    def rt(s): return nz([(y,-x) for x,y in s])
    def rots(s): o=[nz(s)]; [o.append(rt(o[-1])) for _ in range(3)]; return set(o)
    print(10,k,'덩이',len(comp),'세어 본 수',[sum(nz(c) in rots(s) for c in comp) for s in d['모양']],'답',d['수'],'겹치는 모양',[(i,j) for i in range(len(d['모양'])) for j in range(i) if rots(d['모양'][i])&rots(d['모양'][j])],'어디에도 안 맞는 덩이',sum(all(nz(c) not in rots(s) for s in d['모양']) for c in comp))
# 12: 모든 상태에서 되돌림판까지 닿나, 답 확인
from collections import deque
for k,d in enumerate(J(12),1):
    n=d['n'];W={tuple(c) for c in d['벽']}; h=n//2; door={(h-1,0),(h,0),(h-1,n-1),(h,n-1)}
    # 바깥(OUT)도 자리 하나로
    def reach(bx,p):
        S={p};Q=[p]
        while Q:
            c=Q.pop()
            nb=[q for q in door] if c=='O' else [(c[0]+a,c[1]+b) for a,b in D4]+(['O'] if c in door else [])
            for q in nb:
                if q in S or (q!='O' and (not(0<=q[0]<n and 0<=q[1]<n) or q in W or q in bx)): continue
                S.add(q);Q.append(q)
        return S
    s0=(frozenset(map(tuple,d['덩이'])),'O'); key=lambda bx,p:(bx,min(map(str,reach(bx,p)))); tg={tuple(c) for c in d['목표']}
    st={key(*s0):(s0,0)};Q=deque([s0]);trap=[];best=None;dist={key(*s0):0};edges={}
    while Q:
        bx,p=Q.popleft(); K=key(bx,p); R=reach(bx,p)
        if 'O' not in R: trap.append((sorted(bx),sorted(R)[:3],dist[K]))
        if set(bx)==tg: best=best or dist[K]; continue
        for c in bx:
            for q,(a,b) in enumerate(D4):
                if (c[0]-a,c[1]-b) not in R: continue
                e=c
                while 0<=e[0]+a<n and 0<=e[1]+b<n and (e[0]+a,e[1]+b) not in W and (e[0]+a,e[1]+b) not in bx: e=(e[0]+a,e[1]+b)
                if e==c: continue
                B=(bx-{c})|{e}; t=(B,(c[0]-a,c[1]-b)); k2=key(*t)
                if k2 not in dist: dist[k2]=dist[K]+1; Q.append(t)
    print(12,k,'상태',len(dist),'최소 밀기',best,'되돌림판에 못 가는 상태',len(trap),min(trap,key=lambda t:t[2]) if trap else '')
for d in J(14): print(14,d['답수'])
# 15 모든 상태에서 출구 가능? 최단
d=J(15)[0]; n=6; h={tuple(w) for w in d['벽']}; pad={(i,j):c for i,j,c in d['발판']}
W=[set(h) for _ in range(8)]
for b in range(8):
    for i,j,c,o in d['돌문']: W[b]|={('H',i-1,j),('H',i,j)} if (b>>c&1)^o else {('V',i,j-1),('V',i,j)}
s0=(tuple(d['들']),0);S={s0:0};Q=deque([s0]);bk={}
while Q:
    s=Q.popleft();(i,j),b=s; N_=[((i,j),b^(1<<pad[i,j]))] if (i,j) in pad else []
    for a,c in D4:
        I,Jj=i+a,j+c
        if 0<=I<n and 0<=Jj<n and (('H',i,max(j,Jj)) if c else ('V',max(i,I),j)) not in W[b]: N_.append(((I,Jj),b))
    for t in N_:
        bk.setdefault(t,set()).add(s)
        if t not in S: S[t]=S[s]+1;Q.append(t)
ex=[s for s in S if s[0]==tuple(d['날'])]; G=set(ex);q=ex[:]
while q:
    for t in bk.get(q.pop(),()): 
        if t not in G: G.add(t);q.append(t)
print(15,'상태',len(S),'출구 최단',min(S[e] for e in ex),'막다른 상태',len(set(S)-G))
# 11 막다름, 출구 최단
for k,d in enumerate(J(11),1):
    n=d['n'];B={tuple(c) for c in d['벽']}
    def go(c,q):
        i,r=c
        while 1:
            a,b=i+D4[q][0],r+D4[q][1]
            if (a,b)==(d['날'],n): return 'E'
            if (a,b)==(d['들'],-1): return 'S'
            if not(0<=a<n and 0<=b<n) or (a,b) in B: return (i,r)
            i,r=a,b
    S={'S':0};Q=deque(['S'])
    while Q:
        c=Q.popleft()
        if c=='E': continue
        for e in ([go((d['들'],-1),0)] if c=='S' else [go(c,q) for q in range(4)]):
            if e not in S: S[e]=S[c]+1;Q.append(e)
    print(11,k,'멈출 곳',len(S),'최소',S.get('E'))
# 17
for d in J(17):
    n=d['n'];off=sum(1<<(i*n+r) for i,r in d['꺼짐']); mk=[sum(1<<(a*n+b) for a,b in((i,r),(i+1,r),(i-1,r),(i,r+1),(i,r-1)) if 0<=a<n and 0<=b<n) for i in range(n) for r in range(n)]; x=0
    for i,r in d['답']: x^=mk[i*n+r]
    print(17,n,'답 맞음',x==off,'누름',len(d['답']))
