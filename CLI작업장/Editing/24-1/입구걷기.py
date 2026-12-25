"""정본에서 읽음: 문 앞 45칸 밖에서 돌아올 자리를 거쳐 원판까지 한 칸 턱·두 칸 머리 공간으로 걸어갈 수 있나, 둘레 어느 쪽에서 닿나"""
from 입구쓰기 import *; from collections import deque
for k in SITE:
    sx,sy,sz,p=SITE[k]; R0=46; V=C.load_box(L.AR,sx-R0,sx+R0+1,sz-R0,sz+R0+1,sy-34,sy+30); n=np.array([q.split(':')[-1] for q in io.REG.names]); soft=np.array([q.endswith(('air','_carpet','_tulip')) or q in('fern','large_fern','bush','short_grass','tall_grass','short_dry_grass','tall_dry_grass','dead_bush','lilac','dandelion','vine','leaf_litter','oxeye_daisy','azure_bluet','cornflower','poppy','snow','pink_petals','wildflowers','firefly_bush','allium','sweet_berry_bush','rose_bush','peony','sunflower','brown_mushroom','red_mushroom') for q in n])[V]; wat=np.isin(n,('water','lava'))[V]
    st=~soft[:-2]&~wat[:-2]&soft[1:-1]&soft[2:]; a=자리(k); f=lambda x,y,z:(int(np.floor(y))-1-sy+34,int(np.floor(z))-sz+R0,int(np.floor(x))-sx+R0); s=f(*a[3:6]); e=f(*a[:3]); ok0=bool(st[s]); Q=deque([s]); see={s}; side=set()
    while Q:
        y,z,x=Q.popleft()
        for dz,dx in((1,0),(-1,0),(0,1),(0,-1)):
            j,i=z+dz,x+dx
            if not(0<=j<2*R0+1 and 0<=i<2*R0+1): side.add({(1,0):'남',(-1,0):'북',(0,1):'동',(0,-1):'서'}[dz,dx]); continue
            for q in(y+1,y,y-1):
                if 0<=q<len(st) and st[q,j,i] and (q,j,i) not in see: see.add((q,j,i)); Q.append((q,j,i)); break
    # 돌아온 자리에서 원판까지 똑바로 3칸 너비: 머리 위(발밑+4까지)가 비고 턱은 한 칸 안쪽
    bad=0; dz=1 if e[1]>s[1] else -1; full=~soft&~wat
    for w in(-1,0,1):
        y=s[0]
        for j in range(s[1],e[1]+dz,dz):
            i=s[2]+w; c=[q for q in(y+1,y,y-1) if full[q,j,i] and soft[q+1:q+4,j,i].all()]
            if not c: bad+=1; break
            y=c[0]
    print('곧장' if not bad else f'곧장 막힘 {bad}줄',end=' '); print(k,'돌아올 자리 설 수 있음' if ok0 else '돌아올 자리 못 섬','원판까지' if e in see else '원판 못 감','밖에서 닿는 쪽',''.join(sorted(side)),flush=True)
