"""29-0 지금 모습 그림(읽기만). 눈그림.py <이름> — 바이옴 잎·풀 색 반영"""
import sys; sys.path.insert(0,'../28-0'); from 그림도구 import *; import 그림도구 as T; from 위지도 import TINT,load as mload,C,L,Path; 
SC={ # 이름:(지도, 상자, [(제목, 눈, 볼곳, 화각)])  눈 y None = 서서
'매마린':('사막',(5060,5350,2965,3225,-24,50),[('남쪽 하늘에서',(5170,34,3222),(5205,-12,3075),82),('마을 문 앞',(5262,None,3160),(5250,-6,3110),82),('가운데 빈터에서',(5203,None,3128),(5225,-5,3090),85),('물가에서 마을',(5130,None,3095),(5190,-6,3120),85)]),
'사막들':('사막',(4500,4960,3000,3420,-24,110),[('북서 어귀에서 피라미드 쪽',(4585,None,3085),(4900,20,3390),75),('모래 들 한가운데',(4760,None,3240),(4640,-10,3330),82)]),
'사막남':('사막',(5130,5560,3560,3990,-24,70),[('남동쪽 모래 들',(5200,None,3650),(5400,-5,3820),82),('모래 들에서 외벽',(5380,None,3830),(5470,20,3930),82)]),
'사막밖':('사막',(4640,5060,2800,3060,-20,80),[('외벽 위 바깥 바닥',(4700,None,2990),(4850,22,2850),82),('바깥에서 외벽',(4980,None,2830),(4860,25,2900),82)]),
'바람서':('바람',(4340,4680,1790,2090,110,200),[('서 고원 하늘에서',(4350,190,2085),(4490,140,1930),80),('서 고원 천막 앞',(4470,None,1985),(4510,145,1945),85)]),
'바람동':('바람',(5235,5570,1970,2275,110,200),[('남동 고원 하늘에서',(5560,195,2268),(5420,145,2110),80),('남동 고원 모임 마당',(5350,None,2175),(5320,148,2148),85)]),
'바람가운데':('바람',(4760,5200,1740,2040,120,290),[('가운데 고원 남서 들',(4830,None,1985),(5010,205,1800),80),('가운데 고원 하늘에서',(4770,275,2030),(5040,190,1800),75)]),
'황혼호':('황혼',(2640,3040,1340,1640,-30,90),[('사당 앞 호숫가',(2700,None,1530),(2850,2,1470),85),('호수 하늘에서',(2650,80,1630),(2850,0,1470),82)]),
'황혼숲':('황혼',(2420,2760,1560,1880,-30,100),[('숲 속',(2600,None,1700),(2540,8,1650),85),('숲 위에서',(2740,75,1870),(2560,0,1660),80)]),
'황혼끝':('황혼',(2040,2380,1690,2030,-30,120),[('남서쪽 숲 끝',(2180,None,1975),(2110,20,1900),85),('남서쪽 하늘에서',(2360,110,2025),(2130,10,1890),82)]),
'황혼구덩이':('황혼',(2620,2960,1350,1720,-40,90),[('남쪽 마른 구덩이',(2850,None,1590),(2890,0,1640),85),('구덩이 하늘에서',(2790,75,1715),(2890,-5,1610),80)])}
_t0=T.alb; FO={}
def alb(nm,top):
    if nm.startswith('tint'):
        k,b,n=nm.split('.'); g,f=TINT['beartycoon:'+b]; a=tex0(n,top); l=a.mean(-1,keepdims=True)/max(a.mean(),1); return (l*np.array(f if k=='tintl' else g,np.float32)*(.8 if k=='tintl' else .9)).clip(0,255)
    if nm in('leaf_litter',): return np.ones((16,16,3),np.float32)*np.array((150,105,60),np.float32)
    return _t0(nm,top)
from 빛그림 import _t as _tx
def tex0(n,top):
    try: return _tx('grass_block',True)[...,:3] if n=='grass_block' else _tx(n,top)[...,:3]
    except Exception: return np.ones((16,16,3),np.float32)*140
T.alb=alb; _b0=T.boxes
def boxes(i):
    n=io.REG.names[i]
    if n.startswith('tint'): return [(0,0,0,1,1,1)]
    if n in('leaf_litter','pink_petals','wildflowers'): return []
    return _b0(i)
T.boxes=boxes
if __name__=='__main__':
    nm=sys.argv[1]; mp,(x0,x1,z0,z1,y0,y1),VW=SC[nm]; V=C.load_box(Path(L.AR),x0,x1,z0,z1,y0,y1); O=(x0,y0,z0)
    if mp=='황혼':
        M=mload('황혼'); o=M['o']; b=M['bio'][z0-o[1]:z0-o[1]+V.shape[1],x0-o[0]:x0-o[0]+V.shape[2]]; NM=np.array(io.REG.names+['?'])[V]; lf=np.isin(NM,['oak_leaves','dark_oak_leaves']); gr=NM=='grass_block'; ll=NM=='leaf_litter'
        for i in np.unique(b):
            q=str(M['bn'][i])
            if 'beartycoon' not in q: continue
            q=q.split(':')[1]; w=np.broadcast_to(b==i,V.shape)
            for a,k,n in((lf,'tintl','oak_leaves'),(gr,'tintg','grass_block')): V[a&w]=io.REG.get(f'{k}.{q}.{n}')
        AIR_=ids(['minecraft:air'])[0]; V[1:][ll[1:]&gr[:-1]&(np.random.default_rng(0).random(V[1:].shape)<.0)]=AIR_; V[:-1][ll[1:]&gr[:-1]]=ids(['minecraft:podzol[snowy=false]'])[0]
    S=Sc(V,O)
    for j,(t,e,l,f) in enumerate(VW):
        if e[1] is None:
            NMc=np.array(io.REG.names+['?'])[V[:,e[2]-z0,e[0]-x0]]; ok=np.array([n in('air','short_grass','fern','leaf_litter','dead_bush','snow','short_dry_grass','bush','dandelion') for n in NMc]); y=[k for k in range(1,len(ok)-2) if not ok[k-1] and ok[k] and ok[k+1] and not NMc[k-1].endswith('leaves') and not NMc[k-1].startswith('tintl')]; e=(e[0]+.5,y[0]+y0+1.62 if nm.startswith('황혼') else y[-1]+y0+1.62,e[2]+.5)
        pic(S,e,l,f,title='지금 · '+t).save(W/f'Preview/29-0/눈_{nm}_{j}.png'); print(nm,j,[round(float(q),1) for q in e],flush=True)
