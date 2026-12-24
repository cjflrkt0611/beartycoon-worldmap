import json
from collections import deque
P='C:/Users/처리/Desktop/베어타이쿤 월드맵/CLI작업장/Editing/24-1/판/'; D4=[(0,1),(1,0),(0,-1),(-1,0)]
def go(d,diag):
    n=d['n']; G=d['판']; V=d['거꾸로'] or G; s=(d['들'],0); g=(d['날'],n-1); D={(s,0):None}; Q=deque([(s,0)])
    while Q:
        st=Q.popleft(); c,rv=st
        if c==g:
            w=[]
            while D[st]: w.append((D[st][0][0],D[st][1])); st=D[st][0]
            return w[::-1]
        for v in D4+([(1,1),(1,-1),(-1,1),(-1,-1)] if diag else []):
            x=(c[0]+v[0],c[1]+v[1])
            if not(0<=x[0]<n and 0<=x[1]<n) or G[x[0]][x[1]]<4: continue
            while G[x[0]][x[1]]>=4: q=(V if rv else G)[x[0]][x[1]]-4; x=(x[0]+D4[q][0],x[1]+D4[q][1])
            t=(x,rv^(G[x[0]][x[1]]==3))
            if t not in D: D[t]=(st,v); Q.append(t)
if __name__=='__main__':
    for lv,d in enumerate(json.load(open(P+'24.json',encoding='utf8')),1): print(lv,'그대로',len(go(d,0)),'모서리 넘기 쓰면',len(go(d,1)),go(d,1))
