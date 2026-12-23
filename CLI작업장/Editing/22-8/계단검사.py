"""쓰기 전 검사: 매달림·받침 잃은 것, 하늘이 새로 보이는 칸, 비정상 블록 상태, 컨테이너·침대·문 변경 → 합친 목록 Editing/22-8/계단_목록.json"""
import json,sys; from pathlib import Path; WS=Path(__file__).resolve().parents[2]; import numpy as np
allc={}; nb=0
for f in sorted((WS/'QA/22-8/계단').glob('*.npz'),key=lambda p:int(p.stem)):
    d=np.load(f); K=[str(k) for k in d['keys']]; n=[k.split('[')[0][10:] for k in K]; V,A,o=d['v'],d['a'],d['o']; air=np.array([q.endswith('air') for q in n]); w=[]
    X=lambda y,z,x:(int(x+o[0]),int(y+o[1]),int(z+o[2]))
    near=np.zeros(A.shape,bool)
    for c in np.argwhere(A!=V): y,z,x=c; near[max(y-1,0):y+2,max(z-1,0):z+2,max(x-1,0):x+2]=True
    for y,z,x in np.argwhere(near&~air[A]):
        k=K[A[y,z,x]]; q=n[A[y,z,x]]; up=n[A[y+1,z,x]] if y+1<A.shape[0] else 'x'; dn=n[A[y-1,z,x]] if y else 'x'
        if 'lantern' in q and 'hanging=true' in k and up.endswith('air'): w.append(('뜬 등',X(y,z,x)))
        if ('lantern' in q and 'hanging=false' in k or 'carpet' in q or 'pressure' in q or 'candle' in q or 'potted' in q or q=='flower_pot') and dn.endswith('air'): w.append(('받침 없음',q,X(y,z,x)))
        if 'wall_torch' in q or q=='ladder':
            a={'north':(1,0),'south':(-1,0),'east':(0,-1),'west':(0,1)}[k.split('facing=')[1].split(',')[0].rstrip(']')]
            if n[A[y,z+a[0],x+a[1]]].endswith('air'): w.append(('벽 없음',q,X(y,z,x)))
    sky=lambda B:np.cumsum(~air[B][::-1],0)[::-1]==0
    s=sky(A)&~sky(V); s=np.argwhere(s.any(0)); 
    if len(s): w.append(('하늘 새로 보이는 열',len(s),[(int(b+o[0]),int(a+o[2])) for a,b in s][:8]))
    for c in np.argwhere(A!=V):
        q=n[V[tuple(c)]]
        if any(t in q for t in('chest','barrel','bed','_door','furnace','sign','banner','brewing','lectern','shelf')): w.append(('중요 블록',q,X(*c)))
        if 'slab' in q: w.append(('없앤 반블록',q,X(*c)))
        k=K[A[tuple(c)]]
        if '=1' in k or '=0' in k or 'None' in k: w.append(('상태',k))
        p=X(*c); r=dict(x=p[0],y=p[1],z=p[2],전=K[V[tuple(c)]],후=k)
        if p in allc and allc[p]!=r: w.append(('겹침',p))
        allc[p]=r
    print(f.stem,int((A!=V).sum()),w)
json.dump(list(allc.values()),open(WS/'Editing/22-8/계단_목록.json','w',encoding='utf8'),ensure_ascii=False); print('합',len(allc))
