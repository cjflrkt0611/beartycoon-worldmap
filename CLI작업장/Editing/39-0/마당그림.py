"""python 마당그림.py <저장> <이름> [번호…]: 놓은 것마다 앞에서 본 그림"""
from 놓기 import *; from multiprocessing import Pool
def one(a):
    n,t0,q=a; z=np.load(H39/f'_{n}.npz',allow_pickle=True); K=[str(k) for k in z['keys']]; V=z['V']; O=[int(i) for i in z['O']]; import 사람그림 as SG; m=SG.GT.ids(K)
    x,y,Z=q['x'],q['y'],q['z']; a0=max(0,x-O[0]-30); b0=max(0,Z-O[2]-30); c0=max(0,y-O[1]-14); W=m[V[c0:c0+44,b0:b0+62,a0:a0+62]]; o=(a0+O[0],c0+O[1],b0+O[2]); k=q.get('돌림',0); dx,dz=[(0,1),(-1,0),(0,-1),(1,0)][k]; d=q.get('멀',10); up=q.get('위',4.2); ai=TT['air'][W]|TT['plant'][W]; c=np.array([x+dx*1.5+.5,y+1.2,Z+dz*1.5+.5]); best=None
    for t in range(0,360,15):
        for u in(up,up+2.5):
            for f in(1,.75):
                r=math.radians(t); fx,fz=math.sin(r),math.cos(r); e=np.array([x+.5+fx*d*f,y+u,Z+.5+fz*d*f]); n=0
                for s_ in np.linspace(0,.82,40):
                    g=e+(c-e)*s_; i,j,l=int(g[1])-o[1],int(g[2]//1)-o[2],int(g[0]//1)-o[0]; n+=not(0<=i<W.shape[0] and 0<=j<W.shape[1] and 0<=l<W.shape[2] and ai[i,j,l])
                v=-n*1.0+(fx*dx+fz*dz)*2.5-(u!=up)*.6-(f<1)*.8
                if best is None or v>best[0]: best=(v,e)
    return pic(Sc(W,o),best[1],c,62,size=(640,420),ss=1,title=f"{t0+1} {q.get('집','')} {q['것']} {x},{y},{Z}")
if __name__=='__main__':
    o,n=sys.argv[1:3]; L=json.load(open(H39/f'{n}_자리.json',encoding='utf8')); ks=[int(k)-1 for k in sys.argv[3:]] or range(len(L))
    with Pool(6) as p: R=p.map(one,[(n,t,L[t]) for t in ks],chunksize=1)
    c=4; I=Image.new('RGB',(640*c,420*-(-len(R)//c))); [I.paste(q,(640*(i%c),420*(i//c))) for i,q in enumerate(R)]; I.save(o)
