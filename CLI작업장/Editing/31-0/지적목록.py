"""독립 검토 지적(고칠것.json)을 정본과 대조해 쓰기 목록 npz로. 정본은 읽기만."""
import sys,json; sys.path[:0]=['../28-0','../26-0']; from 짓기 import *; from 마무리도구 import *; from importlib import import_module; Q_=import_module('공통'); L=Q_.L; Pt=Q_.C.Path if hasattr(Q_.C,'Path') else __import__('pathlib').Path
K=json.load(open('검토/고칠것.json',encoding='utf8')); q=[]
def key(k): n=k.split('[')[0].split(':')[-1]; p=dict(e.split('=') for e in k[:-1].split('[')[1].split(',')) if '[' in k else {}; return io.REG.get(n,**p)
for x,y,z,k in K['되살릴잎']: q.append((x,y,z,key(k),'잎'))
for x,y,z,k in K['지울가지조각']: q.append((x,y,z,AIR,'가지'))
for x,y,z in K['떨어질덩굴']: q.append((x,y,z,AIR,'덩굴'))
for x,y,z,k in K['받침없는풀']: q.append((x,y,z,AIR,'풀'))
bx={}; out=[]; 
def cell(x,y,z):
    k=(x>>5,z>>5)
    if k not in bx: bx[k]=C.load_box(Pt(L.AR),(k[0]<<5),(k[0]<<5)+32,(k[1]<<5),(k[1]<<5)+32,-64,320)
    return bx[k][y+64,z&31,x&31]
T=C.tables(); bad=[]
for x in range(764,767):
    for z in range(2785,2788):
        for y in(-7,-6):
            if NM[cell(x,y,z)]=='dirt' and NM[cell(x,y+1,z)] in('air','short_grass'): q.append((x,y,z,io.REG.get('grass_block',snowy='false'),'흙'))
c=collections.Counter(); seen=set()
for x,y,z,a,t in q:
    b=int(cell(x,y,z)); assert (x,y,z) not in seen; seen.add((x,y,z)); w=NM[b]
    ok={'잎':w=='air','가지':w.endswith(('_fence','_planks')),'덩굴':w=='vine','풀':w not in('air','water'),'흙':w=='dirt'}[t]; c[(t,w,ok)]+=1
    if t=='풀':
        u=NM[cell(x,y-1,z)]; ok=ok and u in('air','water','cave_air') or w=='snow' and u in('air',); 
        if not ok: bad.append((x,y,z,w,u)); continue
        if w=='large_fern' and NM[cell(x,y+1,z)]=='large_fern' and (x,y+1,z) not in seen: out.append((x,y+1,z,int(cell(x,y+1,z)),AIR)); seen.add((x,y+1,z))
    if ok and b!=a: out.append((x,y,z,b,int(a)))
print(c); print('뺀 것',bad)
# 솎은 나무 속에 있던 흙기둥·구멍: 둘레 땅 높이(9칸 가운데값)로
PL_=set(STAND+['vine','pink_petals','large_fern','tall_grass']); done=set((x,z) for x,y,z,b,a in out); ns=0; SPOT=[]
for cx,cz in((1125,2739),(1132,2742),(1155,2914),(1132,2822),(981,3003),(967,2900)):
    R=11; hh=np.zeros((2*R+1,2*R+1),int); wd=np.zeros_like(hh,bool)
    for i in range(2*R+1):
        for j in range(2*R+1):
            x,z=cx-R+j,cz-R+i; y=4
            while True:
                n=NM[cell(x,y,z)]; 
                if n in('grass_block','dirt','podzol','moss_block','coarse_dirt','rooted_dirt','stone','andesite','gravel','mossy_cobblestone','cobblestone','sand','clay','mossy_stone_bricks'): break
                wd[i,j]|=n.endswith(('_log','_wood')); y-=1
            hh[i,j]=y
    md=ND.median_filter(hh,9); nw=ND.binary_dilation(wd,iterations=1); k0=ns
    for i in range(3,2*R-2):
        for j in range(3,2*R-2):
            x,z=cx-R+j,cz-R+i; h,m=int(hh[i,j]),int(md[i,j])
            if nw[i,j] or not(h-m>=2 or m-h>=2 or h-m==1 and (hh[i-1:i+2,j-1:j+2]-m>=2).any()): continue
            top=NM[cell(x,h,z)]; 
            if top not in('grass_block','dirt','podzol','moss_block','coarse_dirt','rooted_dirt'): continue
            for y in range(min(h,m),max(h,m)+3):
                b=int(cell(x,y,z)); n=NM[b]
                a=b if y<min(h,m) else io.REG.get('dirt') if y<m else io.REG.get('grass_block',snowy='false') if y==m else (AIR if (y<=h or n in PL_) else b)
                if a!=b and (x,y,z) not in seen: out.append((x,y,z,b,int(a))); seen.add((x,y,z)); ns+=1
    SPOT.append((cx,cz,ns-k0))
print('흙기둥 고른 칸',ns,SPOT)
o=np.array(out); u,i=np.unique(o[:,3:],return_inverse=True); i=i.reshape(-1,2); np.savez_compressed('합_뜬것2.npz',c=o[:,:3].astype(np.int32),b=i[:,0].astype(np.int32),a=i[:,1].astype(np.int32),keys=np.array([io.REG.keys[k] for k in u])); print('목록',len(o),'리전',sorted({(int(a)>>9,int(b)>>9) for a,_,b in o[:,:3]}))
# 직접 대조: 가지 조각 둘레 26칸에 나무(줄기·잎)가 있는가, 되살릴 잎 둘레에 잎·줄기가 있는가
W=lambda n:n.endswith(('_log','_wood','_leaves')); nb=[(a,b,c_) for a in(-1,0,1) for b in(-1,0,1) for c_ in(-1,0,1) if (a,b,c_)!=(0,0,0)]
g=[p for p in q if p[4]=='가지']; h=[p for p in q if p[4]=='잎']; print('나무에 닿은 가지 조각',sum(any(W(NM[cell(x+a,y+b,z+c_)]) for a,b,c_ in nb) for x,y,z,_,_ in g),'/',len(g),' 잎·줄기에 닿은 되살릴 잎',sum(any(W(NM[cell(x+a,y+b,z+c_)]) for a,b,c_ in nb) for x,y,z,_,_ in h),'/',len(h))
