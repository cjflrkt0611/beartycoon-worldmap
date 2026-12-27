import sys; sys.path[:0]=['../29-0','../28-0','../26-0']
from 짓기 import *; import 눈그림 as E_; from 눈그림 import *; import json; PV=Path('../../Preview/29-4')
FC={'short_grass':(104,160,66),'tall_grass':(126,172,74),'fern':(84,136,60),'dandelion':(236,206,60),'azure_bluet':(225,230,214),'oxeye_daisy':(236,236,226),'cornflower':(92,120,220),'allium':(186,120,214),'bush':(92,140,58)}
a0,b0=T.alb,T.boxes
def alb(nm,top): return np.ones((16,16,3),np.float32)*np.array(FC[nm],np.float32)*np.random.default_rng(3).uniform(.82,1.08,(16,16,1)) if nm in FC else a0(nm,top)
def boxes(i): 
    n_=io.REG.names[i]
    if n_ in FC: h=.95 if n_=='tall_grass' else .62; return [(.44,0,.08,.56,h,.92),(.08,0,.44,.92,h,.56)]
    return b0(i)
T.alb=alb; T.boxes=boxes
n=sys.argv[1]; src=sys.argv[2]; J_=json.load(open(f'_{n}.json')); d=np.load(f'{src}_{n}.npz'); V=ids(d['keys'])[d['v']]; O=tuple(int(q) for q in d['o']); s=J_['seat']; H,Z,X=V.shape
VA=ids(np.load(f'안_{n}.npz')['keys'])[np.load(f'안_{n}.npz')['v']] if src!='안' else V
def pick(t,dist,up,off=0):
    best=None
    for a in range(12):
        th=a*np.pi/6+off; e=np.array([t[0]+dist*np.cos(th),t[1]+up,t[2]+dist*np.sin(th)]); c=0
        for q in np.linspace(0,.93,60):
            p=e+(np.array(t)-e)*q; i=(int(p[1])-O[1],int(p[2])-O[2],int(p[0])-O[0])
            if not(0<=i[0]<H and 0<=i[1]<Z and 0<=i[2]<X): c+=.5; continue
            c+=(VA[i]!=AIR)*(3 if q<.3 else 1); 
        if best is None or c<best[0]: best=(c,e)
    return tuple(float(v) for v in best[1])
W=[]; S=Sc(V,O)
if s: m=np.mean([[a,b,c] for a,b,c in s[:3]],0); m[1]+=1; W+=[('천막 무리',pick(m,40,17),tuple(m),62)]
if n in('북동',): q=[v for v in s if (np.array(v)==np.array(s[-3])).all()][0]; m=(q[0],q[1]+1,q[2]); W+=[('곳간',pick(m,22,7),m,70)]
if n in('남',): m=(5060,143,2170); W+=[('장터',pick(m,30,11),m,66)]
if n in('북서',): m=(4722,171,1478); W+=[('회의 자리',pick(m,24,9),m,66)]
x,z=J_['tree'][0]; c=VA[:,z-O[2],x-O[0]]; y=int(np.nonzero(np.isin(c,[i for i,k in enumerate(io.REG.names) if k=='oak_wood']))[0].min())+O[1]; m=(x+3,y+5,z+2); W+=[('벼랑 끝 누운 나무',pick(m,17,1),m,72)]
C_=dict(서=(4470,150,1880),북서=(4720,166,1545),북동=(5430,157,1520),남동=(5440,146,2110),남=(5060,142,2190),가운데=(4880,170,1880))[n]; W+=[('바람결 풀밭',pick(C_,46,20,.2),C_,72)]
for k,(t,e,l,f) in enumerate(W):
    if len(sys.argv)>3 and str(k) not in sys.argv[3]: continue
    r=130; a,b=max(0,int(e[0]-O[0]-r)),int(e[0]-O[0]+r); c,g=max(0,int(e[2]-O[2]-r)),int(e[2]-O[2]+r); S=Sc(V[:,c:g,a:b],(O[0]+a,O[1],O[2]+c)); pic(S,e,l,f,size=(800,500),title=('지금' if src=='지금' else '시안')+f' · {n} · {t}').save(PV/f'_v_{n}_{"전" if src=="지금" else "후"}_{k}.png')
