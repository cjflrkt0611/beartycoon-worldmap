"""12호 동선: 입구에서 걸어 들어가 닿을 수 있는 모든 상태에서 ① 답의 설 자리가 걸어서 닿나 ② 갇히는(노란 판으로 못 돌아가는) 상태가 있나 ③ 푼 뒤 출구로 나가지나"""
import json,sys; from collections import deque; from pathlib import Path
D4=[(0,1),(1,0),(0,-1),(-1,0)]; D=json.load(open(Path(__file__).parent/'판/12.json',encoding='utf8'))
for lv,d in enumerate(D,1):
    n=d['n']; h=n//2; W={tuple(c) for c in d['벽']}; T={tuple(c) for c in d['목표']}; IN={(h+q,0) for q in(-2,-1,0,1)}; OUT={(h+q,n-1) for q in(-2,-1,0,1)}
    def reach(b,P):
        S={p for p in P if p not in W and p not in b}; Q=list(S)
        while Q:
            i,r=Q.pop()
            for u,v in D4:
                c=(i+u,r+v)
                if 0<=c[0]<n and 0<=c[1]<n and c not in W and c not in b and c not in S: S.add(c); Q.append(c)
        return frozenset(S)
    def grow(b,S):          # 입구나 출구에 닿으면 방 둘레로 돌아 양쪽 모두 다시 들어올 수 있음
        S=reach(b,S)
        return reach(b,S|IN|OUT) if S&(IN|OUT) else S
    def slide(b,c,q):
        x,z=D4[q]; e=c
        while 0<=e[0]+x<n and 0<=e[1]+z<n and (e[0]+x,e[1]+z) not in W and (e[0]+x,e[1]+z) not in b: e=(e[0]+x,e[1]+z)
        return e
    b0=frozenset(map(tuple,d['덩이'])); s0=(b0,grow(b0,IN|OUT)); print(f'{lv}번 방: 들어갈 수 있는 입구 칸',sorted(IN-W-b0),'나가는 칸',sorted(OUT-W-b0))
    b,S=s0; ok=[]
    for c,q in d['답']:
        c=tuple(c); x,z=D4[q]; bh=(c[0]-x,c[1]-z); ok.append(bh in S and c in b); e=slide(b,c,q); b=(b-{c})|{e}; S=grow(b,{bh})
    print('  답 설 자리 닿음',ok,'다 맞음',b==T,'푼 뒤 출구',bool(S&OUT))
    P={s0:None}; Q=deque([s0]); trap=[]; win=0
    while Q:
        s=Q.popleft(); b,S=s
        if b==T: win+=1; (S&OUT) or print('  푼 상태인데 출구로 못 나감',s); continue
        if not S&(IN|OUT): trap.append(s)
        for c in b:
            for q,(x,z) in enumerate(D4):
                if (c[0]-x,c[1]-z) in S:
                    e=slide(b,c,q)
                    if e!=c: B=(b-{c})|{e}; t=(B,grow(B,{(c[0]-x,c[1]-z)})); t in P or (P.__setitem__(t,(s,c,q)),Q.append(t))
    # 갇힌 상태에서 스스로 풀려날 수 있나
    def free(s):
        V={s}; R=[s]
        while R:
            b,S=R.pop()
            if S&(IN|OUT): return True
            for c in b:
                for q,(x,z) in enumerate(D4):
                    if (c[0]-x,c[1]-z) in S:
                        e=slide(b,c,q)
                        if e!=c: B=(b-{c})|{e}; t=(B,grow(B,{(c[0]-x,c[1]-z)})); t in V or (V.add(t),R.append(t))
        return False
    stuck=[s for s in trap if not free(s)]; print('  모든 상태',len(P),'푼 상태',win,'잠깐 갇힘',len(trap),'영영 갇힘',len(stuck))
    if stuck:
        def way(s):
            w=[]
            while P[s]: w.append((P[s][1],P[s][2])); s=P[s][0]
            return w[::-1]
        w=min((way(s) for s in stuck),key=len); print('  가장 빨리 갇히는 차례',w)
