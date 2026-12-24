import json,itertools,sys
from collections import deque
P='C:/Users/처리/Desktop/베어타이쿤 월드맵/CLI작업장/Editing/24-1/판/'; J=lambda k:json.load(open(P+f'{k}.json',encoding='utf8')); D4=[(0,1),(1,0),(0,-1),(-1,0)]
print('--24')
for lv,d in enumerate(J(24),1):
    n=d['n']; G=d['판']; V=d['거꾸로'] or G; s=(d['들'],0); g=(d['날'],n-1); sp=[(i,r) for i in range(n) for r in range(n) if G[i][r] in(2,3)]
    def ride(c,k,rv,same):
        x=(c[0]+D4[k][0],c[1]+D4[k][1])
        if not(0<=x[0]<n and 0<=x[1]<n) or G[x[0]][x[1]] in(1,): return None
        if G[x[0]][x[1]] in(2,3): e=x
        else:
            e=x; q=0
            while G[e[0]][e[1]]>=4:
                a=(V if rv else G)[e[0]][e[1]]-4; e=(e[0]+D4[a][0],e[1]+D4[a][1]); q+=1
                if q>300 or not(0<=e[0]<n and 0<=e[1]<n) or G[e[0]][e[1]]==1: return 'BAD'
        f=G[e[0]][e[1]]==3 and (same or e!=c)
        return (e,rv^f)
    for same in(1,0):
        def reach(S):
            Q=deque(S); D={x:0 for x in S}
            while Q:
                st=Q.popleft()
                for k in range(4):
                    t=ride(st[0],k,st[1],same)
                    if t=='BAD': print('  나쁜 길',st,k); continue
                    if t and t not in D: D[t]=D[st]+1; Q.append(t)
            return D
        R=reach([(s,0)]); dg=min((v for (c,_),v in R.items() if c==g),default=None); dead=[st for st in R if not any(c==g for c,_ in reach([st]))]
        allst=[(c,rv) for c in sp for rv in((0,1) if d['거꾸로'] else (0,))]; da=[st for st in allst if not any(c==g for c,_ in reach([st]))]
        st=(s,0); same_used=0
        for k in d['답']:
            t=ride(st[0],k,st[1],same); same_used+=t[0]==st[0]; st=t
        print(lv,'같은 푸른칸 다시 셈' if same else '실제 규칙','닿는 상태',len(R),'막힌',len(dead),'최단',dg,'답 끝',st[0]==g,'제자리로 되돌아온 답 걸음',same_used,'(둘이 뒤집을 때)전체 상태 중 막힌',da,'자리',len(sp),'못 가는 자리',[c for c in sp if all((c,r) not in R for r in(0,1))])
print('--30'); 
for lv,d in enumerate(J(30),1):
    R=d['R']; I={(c[0],c[1]):c[2:] for c in d['쪽']}
    def fire(c,k):
        i,r=c
        while 1:
            i+=D4[k][0]; r+=D4[k][1]
            if (i,r) in I: return (i,r)
            if r==R: return '끝'
            if not(0<=i<3 and 0<=r<R): return None
    s0=next((d['들'],r) for r in range(R) if (d['들'],r) in I)
    def nx(st):
        c,t=st; q,red,sw=I[c]; x=fire(c,(q+t*red)%4); o=[('쏨',(x,t))] if x else []
        return o+([('돌림',(c,(t+1)%4))] if sw else [])
    def sol(st):
        D={st:0}; Q=deque([st])
        while Q:
            u=Q.popleft()
            if u[0]=='끝': return D[u]
            for _,v in nx(u):
                if v not in D: D[v]=D[u]+1; Q.append(v)
    print(lv,'첫 섬',s0,'처음 화살 상태별 최단',[sol((s0,t)) for t in range(4)],'답 길이',len(d['답']),'첫 섬 빨강',I[s0]); print('   막힌 상태(쏘면 떨어질 뿐)',[(c,t) for c in I for t in range(4) if sol((c,t)) is None])
print('--22')
for lv,d in enumerate(J(22),1):
    n=d['색수']; S=[]
    for v in range(1<<n):
        W={tuple(d['샘'])}; ch=1
        while ch:
            ch=0
            for a,b,g,inv in d['이음']:
                a,b=tuple(a),tuple(b)
                if g is None or (v>>g&1)^bool(inv):
                    if (a in W)!=(b in W): W|={a,b}; ch=1
        if all(tuple(q) in W for q in d['그릇']) and not any(tuple(q) in W for q in d['구멍']): S.append([j for j in range(n) if v>>j&1])
    print(lv,'푸는 조합',S,'적힌 답',d['답'],'가지',1<<n)
print('--13')
for lv,d in enumerate(J(13),1):
    A=d['손잡이']; s=tuple(d['처음']); T=tuple(d['목표']); D={s:0}; Q=deque([s])
    while Q:
        u=Q.popleft()
        for v in A:
            t=tuple(a+b for a,b in zip(u,v))
            if all(0<=q<=c for q,c in zip(t,d['통'])) and t not in D: D[t]=D[u]+1; Q.append(t)
    print(lv,'최단',D[T],'답',len(d['답']),'상태',len(D),'처음',s,'목표',T,'손잡이',A)
