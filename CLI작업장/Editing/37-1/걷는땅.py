"""37-12 마을마다 걸어 닿는 땅·지붕 밑·지은 곳을 재고 사람 자리를 겹쳐 그림(읽기만). python 걷는땅.py <저장 폴더> [마을…]"""
from 공용 import *; from 후보자리 import grid; import scipy.ndimage as ND; from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components as CCs; from multiprocessing import Pool
BOX={'새벽녘마을':(2960,3330,3010,3330,60,150),'매마린마을':(5080,5330,2970,3220,-20,40),'모락모락마을':(940,1170,1000,1250,30,110),'재투성이마을':(880,1110,1410,1680,-30,40),'소곤잎새마을':(1330,1490,2690,2840,-20,40),'그믐달마을':(1940,2140,4080,4370,-20,30),'휘파람마을':(4960,5560,1420,1880,60,320),'잠긴종마을':(1520,1710,4130,4320,-20,30),'삐거덕마을':(2850,3280,4310,4680,-20,60),'뭉게굴뚝단지':(2910,3380,4890,5290,0,70),
 '휘파람남동':(5300,5560,1980,2280,120,190),'휘파람남':(4960,5200,2100,2320,110,170),'휘파람서':(4380,4640,1790,2070,120,180),'휘파람북동':(5290,5540,1340,1600,130,190),'휘파람북서':(4590,4850,1350,1610,140,200),'하늘제단':(4980,5150,1700,1890,170,240)}
def read(b): V=rdw(*b[:4],*b[4:]); nm=np.array(io.REG.names).astype(str); return V,nm
def walk(V,nm):
    """걸을 수 있는 칸(발)과 덩이 번호. 문은 지나가고 한 칸은 오르내림, 사다리는 위아래로 이음"""
    air,sol,st=grid(V,nm); has=lambda *w:np.array([any(k.endswith(q) if q[0]=='_' else k==q for q in w) for k in nm]+[False])[V]; wat=TT['fluid'][V]; lad=has('ladder','vine','scaffolding')
    pas=(air|lad|has('_door','_fence_gate','_carpet','_banner','_sign','lantern','snow','_button','_pressure_plate','torch','wall_torch','light'))&~wat; hard=~air&~wat&~lad&~has('_fence','_wall','_pane','iron_bars','_door','_banner','_sign','torch','wall_torch','lantern','light','_carpet','_button')
    half=has('_slab','_stairs','_path','farmland','campfire','_bed','snow','_carpet'); up=np.zeros_like(pas); up[:-1]=pas[1:]; ok=np.zeros_like(pas); ok[1:]=((pas&up)[1:])&(hard[:-1]|lad[1:]|lad[:-1]); ok|=half&up
    I=np.full(ok.shape,-1,np.int32); I[ok]=np.arange(ok.sum()); A=[];B=[]
    for ax in(1,2):
        for dy in(-1,0,1):
            a=[slice(None)]*3; b=[slice(None)]*3; a[ax]=slice(None,-1); b[ax]=slice(1,None)
            if dy==1: a[0]=slice(None,-1); b[0]=slice(1,None)
            if dy==-1: a[0]=slice(1,None); b[0]=slice(None,-1)
            p,q=I[tuple(a)],I[tuple(b)]; m=(p>=0)&(q>=0); A.append(p[m]); B.append(q[m])
    p,q=I[:-1],I[1:]; m=(p>=0)&(q>=0)&(lad[:-1]|lad[1:]); A.append(p[m]); B.append(q[m]); A=np.concatenate(A); B=np.concatenate(B); n=int(ok.sum()); k,l=CCs(coo_matrix((np.ones(len(A),np.int8),(A,B)),shape=(n,n)),directed=False); L=np.full(ok.shape,-1,np.int32); L[ok]=l; return air,sol,st,ok,L
def one(a):
    v,out=a; from 카드 import G,M; b=BOX[v]; V,nm=read(b); O=(b[0],b[4],b[2]); air,sol,st,ok,L=walk(V,nm); sky=~np.flip(np.maximum.accumulate(np.flip(~air,0),0),0); c=np.bincount(L[ok&sky] if (ok&sky).any() else L[ok]); big=np.argmax(c); W=L==big
    np.savez_compressed(f'{out}/{v}.npz',V=V,O=O,names=nm,W=W,st=st,sky=sky); P=[(g['번호'],M[k]['이름'],p) for g in G for k,p in g['사람'].items() if b[0]<=p[0]<b[1] and b[2]<=p[2]<b[3]]; r=[]
    s=4 if max(b[1]-b[0],b[3]-b[2])<300 else 3; topmap(V,O,Path(out).resolve()/f'{v}.png',scale=s,grid=50); I=Image.open(f'{out}/{v}.png').convert('RGB'); d=ImageDraw.Draw(I); F=ImageFont.truetype('malgunbd.ttf',15)
    for n,m,p in P:
        x,y,z=int(p[0]//1)-O[0],int(p[1]//1)-O[1],int(p[2]//1)-O[2]; o=bool(sky[min(y+1,sky.shape[0]-1),z,x]); near=W[max(0,y-2):y+3,max(0,z-2):z+3,max(0,x-2):x+3].any(); r.append((n,m,'밖' if o else '안','' if near else '안닿음')); u,w=(p[0]-O[0])*s,(p[2]-O[2])*s; d.ellipse([u-6,w-6,u+6,w+6],fill=(255,60,60) if o else (60,120,255),outline=(255,255,255)); d.text((u+7,w-9),str(n),font=F,fill=(255,255,255),stroke_width=2,stroke_fill=(0,0,0))
    I.save(f'{out}/{v}.png'); return v,len(P),sum(q[2]=='밖' for q in r),r,int(W.sum()),int((W&sky).sum())
if __name__=='__main__':
    ks=sys.argv[2:] or list(BOX)
    with Pool(5) as p:
        for v,n,o,r,w,ws in p.imap(one,[(k,sys.argv[1]) for k in ks]): print(v,f'{n}명, 하늘 보이는 곳 {o}명, 걷는 칸 {w}, 그중 하늘 밑 {ws}'); print('   ',' '.join(f'{a}{b}:{c}{d}' for a,b,c,d in r),flush=True)
