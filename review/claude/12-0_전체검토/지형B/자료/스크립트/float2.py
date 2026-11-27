import sys,json,collections; sys.path.insert(0,r'C:\Users\처리\AppData\Local\Temp\claude\38cc650df89c5242\a7603fd1-8044-47b4-aaf4-68e87003ad76\scratchpad\agent4')
from box import *
from common import REG, load, A
from floating import isterr
from scipy import ndimage as nd
nb=json.load(open(A/'floating_nb.json',encoding='utf8'))
g=load('ground',False); top=load('top',False)
def reg(c):
    for k,(x0,z0,x1,z1) in REG.items():
        if x0<=c['x']<x1 and z0<=c['z']<z1: return k
    return '기타'
out=[]
for c in nb:
    if not (0<=c['x']<6000 and 0<=c['z']<6000): continue
    w=c['폭']; x0,y0,z0=c['x']-1,c['y']-40,c['z']-1
    V=load_box(x0,y0,z0,c['x']+w[0]+1,c['y']+w[1]+1,c['z']+w[2]+1)
    T=np.array([isterr(n) for n in names])[V]
    lab,_=nd.label(T); 
    # 덩어리 = 원래 위치의 칸들
    sub=lab[40:40+w[1],1:1+w[2],1:1+w[0]]
    ids=[i for i in np.unique(sub) if i]
    if not ids: continue
    i=collections.Counter(sub[sub>0].ravel()).most_common(1)[0][0]
    m=lab==i
    ys,zs,xs=np.nonzero(m)
    blk=collections.Counter(names[V[y,z,x]] for y,z,x in zip(ys,zs,xs)).most_common(3)
    # 아래 낙차: 덩어리 바닥 아래 공기 칸 수 (가장 작은 값)
    drops=[]
    for y,z,x in zip(ys,zs,xs):
        if y>0 and m[y-1,z,x]: continue
        d=0; yy=y-1
        while yy>=0 and not T[yy,z,x]: d+=1; yy-=1
        drops.append(d)
    surf=any((y+y0)>=g[z+z0,x+x0] for y,z,x in zip(ys,zs,xs))   # 지표 최상단에 드러남
    sky=all(True for _ in [0]) and any((y+y0)>=top[z+z0,x+x0]-0 for y,z,x in zip(ys,zs,xs))
    out.append(dict(c, 지역=reg(c), 블록=blk, 낙차=int(min(drops) if drops else 0), 지표=bool(surf), 하늘=bool(sky)))
json.dump(out,open(A/'floating_cls.json','w',encoding='utf8'),ensure_ascii=False)
art=('brick','cobble','tuff','polished','concrete','glazed','terracotta','bone','sandstone','smooth')
def isart(b): return any(k in b[0][0] for k in art)
cnt=collections.Counter(); 
for o in out:
    kind='구조물조각' if isart(o['블록']) else '자연재질'
    pos='지표(공중)' if o['지표'] and o['낙차']>=1 else ('지하/동굴' if not o['지표'] else '지표(붙음)')
    cnt[(o['지역'],kind,pos)]+=1
for k,v in sorted(cnt.items()): print(k,v)
print('자연재질·지표·낙차>=1:')
for o in out:
    if not isart(o['블록']) and o['지표'] and o['낙차']>=1: print(o['x'],o['y'],o['z'],o['칸'],o['블록'],o['낙차'],o['지역'])
