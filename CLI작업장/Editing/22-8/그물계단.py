"""그물 창고(기록 146) 뭍 쪽 난간 트고 계단 2단 + 손잡이 난간. python 그물계단.py → QA/22-8/그물창고.json, 전후 그림, 통행 확인"""
import sys, json, importlib.util; from pathlib import Path; from collections import deque; WS=Path(__file__).resolve().parents[2]; sys.path.insert(0,str(WS/'Source'))
import numpy as np, b31_io as io, b94_lib as L
sp=importlib.util.spec_from_file_location('C',WS/'Source/12-13_공통.py'); C=importlib.util.module_from_spec(sp); sp.loader.exec_module(C)
def fe(**k): return 'minecraft:mangrove_fence['+','.join(f'{s}={str(bool(k.get(s,False))).lower()}' for s in ('east','north','south','waterlogged','west'))+']'
st='minecraft:mangrove_stairs[facing=north,half=bottom,shape=straight,waterlogged=false]'; E={}
for x in (3652,3653,3654):
    E[x,9,4617]='minecraft:air'; E[x,8,4618]=st; E[x,7,4618]='minecraft:mangrove_planks'; E[x,7,4619]=st; E[x,6,4618]=E[x,6,4619]='minecraft:dirt'
E[3651,9,4617]=fe(north=1,west=1,south=1); E[3655,9,4617]=fe(north=1,east=1,south=1)
T1={'east':1}; T2={'west':1}
for x,s in ((3651,T1),(3655,T2)):
    E[x,7,4618]=fe(south=1,**({'north':1} if x==3651 else {}),**s); E[x,8,4618]=fe(north=1,south=1); E[x,9,4618]=fe(north=1); E[x,7,4619]=fe(north=1); E[x,8,4619]=fe(north=1); E[x,6,4619]='minecraft:grass_block[snowy=false]'
B=(3644,3680,4600,4634,0,22); V=C.load_box(L.AR,*B); N=V.copy(); out=[]
def gid(k): n=k.split('[')[0].split(':')[1]; return io.REG.get(n,**(dict(q.split('=') for q in k[:-1].split('[')[1].split(',')) if '[' in k else {}))
for (x,y,z),k in E.items():
    q=(y-B[4],z-B[2],x-B[0]); N[q]=gid(k); assert io.REG.keys[N[q]]==k,k
    if N[q]!=V[q]: out.append(dict(x=x,y=y,z=z,전=io.REG.keys[V[q]],후=k))
json.dump(out,open(WS/'QA/22-8/그물창고.json','w',encoding='utf8'),ensure_ascii=False); print('칸',len(out))
for o in out: print(o['x'],o['y'],o['z'],o['전'][10:50],'→',o['후'][10:40])
# 통행: 한 칸씩 오르내림(반 칸 높이 계산), 문은 열 수 있음
def surf(k):
    n=k.split(':')[1].split('[')[0]
    if n in('air','cave_air','lantern') or 'pressure' in n or 'trapdoor' in n or n.endswith('_door') or n in ('short_grass','fern','tall_grass','poppy','dandelion'): return 0
    if 'fence' in n or 'wall' in n: return 1.5
    if 'stairs' in n: return .75
    if n=='cobweb' or n=='water': return 9
    return .5 if 'slab' in n and 'type=bottom' in k else 1
def reach(A):
    t={i:surf(io.REG.keys[i]) for i in np.unique(A)}; F=np.vectorize(t.get)(A).astype(float); go=lambda y,z,x:0<y<A.shape[0]-1 and F[y,z,x]<=.75 and F[y+1,z,x]==0 and (F[y,z,x]>0 or F[y-1,z,x] in (1,))
    s=(7,4620-B[2],3649-B[0]); assert go(*s); D={s}; Q=deque([s])
    while Q:
        y,z,x=Q.popleft()
        for dz,dx in ((1,0),(-1,0),(0,1),(0,-1)):
            for dy in (0,1,-1):
                n=(y+dy,z+dz,x+dx)
                if not(0<=n[1]<A.shape[1] and 0<=n[2]<A.shape[2]) or n in D or not go(*n): continue
                h=lambda c:c[0]+F[c]; 
                if h(n)-h((y,z,x))>.8 and F[n]==0 and F[y,z,x]==0 and 0: continue
                D.add(n); Q.append(n)
    return D
for t,A in (('전',V),('후',N)): D=reach(A); print(t,'길에서 문 앞(3665 9 4609)',(9,9,21) in D,'방 안(3666 9 4613)',(9,13,22) in D,'갑판 칸',sum(1 for c in D if c[0]==9 and c[1]<18))
from PIL import Image
r=[]
for e,l in (((3645.5,9.6,4629.5),(3655,8.5,4615)),((3653.5,9,4624.5),(3653.5,8.5,4615))):
    r.append([C.eye_img(A,(B[0],B[4],B[2]),e,l,size=(620,400),fov=75,maxd=60,step=.05) for A in (V,N)])
im=Image.new('RGB',(1246,804),'white'); [im.paste(q,(626*j,404*i)) for i,w in enumerate(r) for j,q in enumerate(w)]; im.save(WS/'Preview/22-8_그물창고_전후.png')
