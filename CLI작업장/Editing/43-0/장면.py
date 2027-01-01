"""땅곰 열둘을 실제 정본 땅에 세워 봄(읽기만). 한 곰에 두 장(숨은 모습·나온 모습). python 장면.py <저장> [번호…] (37-1에서)"""
import sys,os; sys.path[:0]=[os.path.dirname(os.path.abspath(__file__)),os.getcwd()]
from multiprocessing import Pool; from 사람그림 import *; from 땅곰 import *; import json
S={11:(3838,1054),12:(881,860),13:(5310,3770),14:(4185,2734),15:(2710,1688),16:(1415,2884),17:(2030,4534),18:(4938,1938),19:(3908,4314),20:(3865,5040),21:(3039,4909),22:(2401,2580)}
OKG=('grass_block','sand','dirt','coarse_dirt','podzol','gravel','snow_block','red_sand','mud','moss_block','rooted_dirt','terracotta','orange_terracotta','basalt','blackstone','tuff','stone','andesite','sandstone','smooth_basalt','mycelium','packed_mud','dirt_path','snow','deepslate','ash','gray_concrete_powder')
색={'amber':('ac9957','e8ae43'),'maple':('a68d54','de792c'),'olive':('95975a','9b993d'),'russet':('8d844d','a54836'),'copper':('a48a4c','c15d32'),'old_lakebed':('bc9c55','ce9148'),'pale_garden':('778272','878d76'),'swamp':('6a7039','6a7039'),'meadow':('83bb6d','63a948'),'sparse_jungle':('64c73f','3eb80f'),'forest':('79c05a','59ae30'),'dark_forest':('507a32','59ae30'),'snowy_plains':('80b497','60a17b'),'plains':('91bd59','77ab2f'),'badlands':('90814d','9e814d'),'flower_forest':('79c05a','59ae30'),'windswept_hills':('8ab689','6da36b')}   # 바이옴 풀·잎 색(가을 숲은 정본 데이터팩 값)
import 그림도구 as GD; 옛=GD.alb; 지금=[None]
def alb(nm,top):
    t=옛(nm,top); c=지금[0]
    if c and ((nm=='grass_block' and top) or nm in('oak_leaves','jungle_leaves','acacia_leaves','dark_oak_leaves','mangrove_leaves')): t=np.asarray(t,np.float32); v=t.mean(-1,keepdims=True); return (v/max(float(v.mean()),1)*np.array([int(c[0 if nm=='grass_block' else 1][k:k+2],16) for k in(0,2,4)],np.float32)*(.82 if nm=='grass_block' else .7)).clip(0,255)
    return t
GD.alb=alb
def nmof(v): return str(io.REG.names[v]).split('[')[0].split(':')[-1]
def one(i):
    n,nm,de,f=땅샘플[i-11]; x,z=S[i]; R=44; V=rdw(x-R,x+R,z-R,z+R,-64,250); V0=np.array(V); Q=np.load('../35-0/판독_전체_20261229.npz',allow_pickle=True); bn=str(Q['biomes'][Q['biome'][z,x]]); 지금[0]=색.get(bn); N=[str(q).split('[')[0].split(':')[-1] for q in io.REG.names]
    A=np.isin(V0,[k for k,q in enumerate(N) if q in('air','cave_air','light','short_grass','tall_grass','fern','leaf_litter','short_dry_grass','tall_dry_grass','snow','wildflowers','pink_petals','dead_bush','dandelion','bush')]); G=np.isin(V0,[k for k,q in enumerate(N) if q in OKG]); best=None
    top=np.where(~A.all(0),A.shape[0]-1-np.argmax(~A[::-1],0),0)
    C=[]
    for dz in range(-26,27):
        for dx in range(-26,27):
            k=top[R+dz,R+dx]; w=top[R+dz-2:R+dz+3,R+dx-2:R+dx+3]
            if G[k,R+dz,R+dx] and w.max()-w.min()<=0: C.append((dx*dx+dz*dz,dx,k,dz))
    for _,dx,k,dz in sorted(C)[:160]:
        X,Y,Z=x+dx,k-63,z+dz; sn=nmof(V0[k+1,R+dz,R+dx])=='snow'; Y+=.125*sn; H=[]
        for a in range(0,360,15):
            t=np.radians(a); D=5.6; ok=all(0<=(iy:=int(np.floor(Y+.6+1.9*q))+64)<A.shape[0] and A[iy,int(np.floor(Z+.5+np.cos(t)*D*q))-z+R,int(np.floor(X+.5+np.sin(t)*D*q))-x+R] for q in np.linspace(.2,1.15,24))
            if ok: H.append((0 if 60<=(a+20)%360<=250 else 1,a))
        if H: best=(X,Y,Z,sorted(H)[len(H)//3][1]); break
    if not best: return i,None,None,len(C)
    X,Y,Z,a=best; out=[]
    for p,D,up in(('숨',5.6,2.5),('서',5.6,2.3)):
        t=np.radians(a); e=(X+.5+np.sin(t)*D,Y+up,Z+.5+np.cos(t)*D); yaw=-np.degrees(np.arctan2(e[0]-X-.5,e[2]-Z-.5)); out.append(draw(V,(x-R,-64,z-R),f(포즈=p).world(X+.5,Y,Z+.5,yaw-16,1.),e,(X+.5,Y+.75,Z+.5),58,(470,340),feet=[(X+.5,Y,Z+.5,.5)],ss=2))
    return i,out,best,(len(C),bn)
if __name__=='__main__':
    N=[int(a) for a in sys.argv[2:]] or list(S); D0=json.load(open('../43-0/장면자리.json')) if os.path.exists('../43-0/장면자리.json') else {}
    with Pool(4) as P: R=P.map(one,N,chunksize=1)
    os.makedirs('../43-0/본',exist_ok=True)
    for i,o,b,c in R:
        print(i,땅샘플[i-11][1],b,c); D0[str(i)]=b
        if o: [q.convert('RGB').save(f'../43-0/본/_{i}_{k}.png') for k,q in enumerate(o)]
    json.dump(D0,open('../43-0/장면자리.json','w'))
    fb=lambda s:ImageFont.truetype('malgunbd.ttf',s); I=Image.new('RGB',(1930,6*400+10),(247,246,240)); d=ImageDraw.Draw(I)
    for i in S:
        j=i-11; x,y=10+(j%2)*960,8+(j//2)*400; n,nm,de,_=땅샘플[j]; d.text((x+2,y),f'{n}. {nm}',font=fb(28),fill=(44,40,34)); d.text((x+200,y+9),f'{de}  ·  왼쪽 숨은 모습, 오른쪽 나온 모습',font=fb(18),fill=(110,100,86))
        for k in(0,1):
            q=f'../43-0/본/_{i}_{k}.png'; os.path.exists(q) and I.paste(Image.open(q),(x+k*475,y+44))
    I.save(sys.argv[1],quality=91)
