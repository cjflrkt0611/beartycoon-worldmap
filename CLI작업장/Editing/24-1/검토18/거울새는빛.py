import json; from pathlib import Path
D4=[(0,1),(1,0),(0,-1),(-1,0)]
for n,d in enumerate(json.load(open(Path(__file__).resolve().parent.parent/'판/5.json',encoding='utf8')),1):
    W,H=d['W'],d['H'];M={tuple(c):i for i,c in enumerate(d['거울'])};wall={tuple(c) for c in d['벽']};k=len(M);c=0
    def out(o):
        i,r,q=W//2,-1,0
        while 1:
            i+=D4[q][0];r+=D4[q][1]
            if (i,r) in wall: return None
            if not(0<=i<W and 0<=r<H): return (i,r)
            if (i,r) in M:q=([1,0,3,2] if o[M[i,r]]==0 else [3,2,1,0])[q]
    f=lambda x:x is not None and x[1]==H and 3*x[0]-3*(W-1)//2 in(-2,-1,0,1)
    print(n,'문 통로로 빛이 새는 거울 배치',sum(f(out([b>>j&1 for j in range(k)])) for b in range(1<<k)),'/',1<<k,'처음',f(out(d['처음'])),'답',f(out(d['답'][0])))
