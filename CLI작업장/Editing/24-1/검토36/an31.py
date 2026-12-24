import json,sys
from collections import deque
P='C:/Users/처리/Desktop/베어타이쿤 월드맵/CLI작업장/Editing/24-1/판/'; D4=[(0,1),(1,0),(0,-1),(-1,0)]; ROLL=lambda u,q:(u[0],u[2],u[1]) if q%2==0 else (u[1],u[0],u[2])
for lv,d in enumerate(json.load(open(P+'31.json',encoding='utf8')),1):
    W,H=d['W'],d['H']; wa=set(map(tuple,d['벽'])); fl={(i,r):q for i,r,q in d['색칸']}; gl=[((i,r),q) for i,r,q in d['자리']]
    C=[(i,r) for i in range(-1,W+1) for r in range(-1,H+1)]
    def comps(b):
        seen={}; o=[]
        for s in C:
            if s in seen or s in wa or s in b: continue
            S={s}; Q=[s]
            while Q:
                i,r=Q.pop()
                for x,z in D4:
                    t=(i+x,r+z)
                    if -1<=t[0]<=W and -1<=t[1]<=H and t not in wa and t not in b and t not in S: S.add(t); Q.append(t)
            for q in S: seen[q]=len(o)
            o.append(S)
        return o,seen
    s0=(tuple(((i,r),tuple(u)) for i,r,*u in d['주사위']),(-1,-1)); PR={s0:None}; Q=deque([s0]); trap=[]; win=None; cnt=0; LIM=400000
    memo={}
    while Q and len(PR)<LIM:
        st=Q.popleft(); bs,p=st; b=frozenset(c for c,_ in bs)
        if b not in memo: memo[b]=comps(b)
        o,seen=memo[b]; S=o[seen[p]]; out=(-1,-1) in S
        if all(any(c==g and u[1]==k for c,u in bs) for g,k in gl):
            win=win or st; out or print('  푼 자리에서 갇힘',st); continue
        mv=[]
        for j,(c,u) in enumerate(bs):
            for q,(x,z) in enumerate(D4):
                t=(c[0]+x,c[1]+z)
                if (c[0]-x,c[1]-z) not in S or not(0<=t[0]<W and 0<=t[1]<H) or t in wa or t in b: continue
                v=ROLL(u,q)
                if t in fl and fl[t]!=v[1]: continue
                B=bs[:j]+((t,v),)+bs[j+1:]; b2=frozenset(k for k,_ in B)
                if b2 not in memo: memo[b2]=comps(b2)
                o2,s2=memo[b2]; n=(B,min(o2[s2[c]])); mv.append(n)
                if n not in PR: PR[n]=(st,j,q); Q.append(n)
        if not out: trap.append((st,mv))
    # 갇힌 상태에서 빠져나올 수 있는지
    T={st:mv for st,mv in trap}; esc=set()
    ch=1
    while ch:
        ch=0
        for st,mv in T.items():
            if st not in esc and any(m not in T or m in esc for m in mv): esc.add(st); ch=1
    stuck=[st for st in T if st not in esc]
    print(lv,'상태',len(PR),'잠깐 갇힘',len(T),'영영 갇힘',len(stuck),'풀림 있음',bool(win),'둘레 방 여유')
    def way(s):
        w=[]
        while PR[s]: w.append(PR[s][1:]); s=PR[s][0]
        return w[::-1]
    if stuck: w=min((way(s) for s in stuck),key=len); print('  가장 빠른 갇힘',w)
    # 다른 사람 가두기: 사람이 그 칸에 서 있고 다른 사람이 굴려 막는 경우
    pk=set()
    for (bs,p) in list(PR)[:200000]:
        b=frozenset(c for c,_ in bs); o,seen=memo.get(b) or comps(b)
        for S in o:
            if (-1,-1) not in S: pk.add((b,min(S),len(S)))
    print('  둘레와 끊긴 빈칸이 생기는 주사위 배치',len(pk),sorted({q[1:] for q in pk})[:12])
