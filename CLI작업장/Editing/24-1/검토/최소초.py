"""초 수가 정말 최소인지: 정수계획과 무관한 줄 훑기(이어짐 상태) 계산. 칸마다 비움·빨강·파랑, 붉은 칸과 푸른 칸은 맞닿지 못함, 색마다 한 덩어리"""
import json,pathlib,time,sys; H=pathlib.Path(__file__).resolve().parent
def go(b,cap):
    W,HH=b['W'],b['H']; bad=set(map(tuple,b['막힘'])); K=len(b['나무']); fix={}
    for k,t in enumerate(b['나무']): fix[tuple(t['샘'])]=k; fix.update({tuple(c):k for c in t['목표']})
    left=[max(i[1]*W+i[0] for i,k in fix.items() if k==q) for q in range(K)]       # 색마다 마지막 고정 칸
    # 상태: 칸마다 0 또는 (색+1, 덩어리번호) , closed: 끝난 색
    S={((0,)*W,(0,)*W,(0,)*K):0}; mx=0
    for i in range(W*HH):
        x,y=i%W,i//W; c=(x,y); N={}
        for (col,cmp_,cl),v in S.items():
            opts=[0] if c in bad else [fix[c]+1] if c in fix else [0]+[k+1 for k in range(K)]
            for o in opts:
                w=v+(1 if o and c not in fix else 0)
                if w>cap: continue
                up,lf=col[x],col[x-1] if x else 0
                if o:
                    if cl[o-1] or (up and up!=o) or (lf and lf!=o): continue
                C=list(col); G=list(cmp_); g0=G[x]; z=list(cl)
                if o:
                    if up==o: g=g0
                    elif lf==o: g=G[x-1]
                    else: g=99
                    if up==o and lf==o and G[x-1]!=g0:
                        a=G[x-1]; G=[g0 if q==a else q for q in G]; g=g0
                    C[x]=o; G[x]=g
                else:
                    C[x]=0; G[x]=0
                    if up and g0 not in G:            # 위 덩어리가 끊김 → 그 색은 이것으로 끝이어야 함
                        if up in C or i<=left[up-1]: continue
                        z[up-1]=1
                m={0:0}; G=tuple(m.setdefault(q,len(m)) for q in G); key=(tuple(C),G,tuple(z))
                if N.get(key,999)>w: N[key]=w
        S=N; mx=max(mx,len(S))
    r=[v for (col,cmp_,cl),v in S.items() if all(len({cmp_[j] for j in range(W) if col[j]==k+1})+cl[k]==1 for k in range(K))]
    return min(r) if r else None,mx
def chk(b):   # 파일의 풀이가 놀이 규칙으로 실제 켜지는지
    from collections import deque
    ok=[]
    for t,p in zip(b['나무'],b['풀이']):
        cells={tuple(c) for c in p}|{tuple(c) for c in t['목표']}|{tuple(t['샘'])}; q=deque([tuple(t['샘'])]); see=set(q)
        while q:
            c=q.popleft()
            for d in((1,0),(-1,0),(0,1),(0,-1)):
                n=(c[0]+d[0],c[1]+d[1])
                if n in cells and n not in see: see.add(n); q.append(n)
        ok.append(see==cells)
    return ok,sum(map(len,b['풀이']))
for n in sys.argv[1:] or('1_1','2_2','3_2'):
    b=json.load(open(H.parent/f'촛불판_{n}.json',encoding='utf8')); t=time.time(); print(n,'파일의 초',b['초'],'풀이 이어짐',chk(b),'따로 구한 최소, 최대 상태 수',go(b,b['초']),round(time.time()-t),'초',flush=True)
