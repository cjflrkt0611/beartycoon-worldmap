"""python 판눈.py <저장> <이름> 전|후 'x,y,z>x,y,z' …  / 위: 'top:x0,x1,z0,z1'"""
from 놓기 import *; from multiprocessing import Pool
def one(a):
    n,w,q=a; z=np.load(H39/f'_{n}.npz',allow_pickle=True); import 사람그림 as SG; m=SG.GT.ids([str(k) for k in z['keys']]); O=[int(i) for i in z['O']]; F=z['A' if w=='전' else 'V']
    if q.startswith('top:'): x0,x1,z0,z1=map(int,q[4:].split(',')); o=(x0,O[1],z0); I=topmap(m[F[:,z0-O[2]:z1-O[2],x0-O[0]:x1-O[0]]],o,Path(f'{sys.argv[1]}_t{w}.png').resolve(),scale=max(1,800//(x1-x0)),grid=10); return I.convert('RGB')
    e,l=[list(map(float,t.split(','))) for t in q.split('>')]; P=[(int(min(e[i],l[i]))-42-O[i],int(max(e[i],l[i]))+42-O[i]) for i in(0,2)]; a0,b0=max(0,P[0][0]),max(0,P[1][0]); W=m[F[:,b0:P[1][1],a0:P[0][1]]]; return pic(Sc(W,(a0+O[0],O[1],b0+O[2])),e,l,72,size=(800,480),ss=1,title=w+' '+q)
if __name__=='__main__':
    o,n,w=sys.argv[1:4]; L=[(n,k,q) for q in sys.argv[4:] for k in (w if w!='전후' else '전후')]
    with Pool(min(6,len(L))) as p: R=p.map(one,L,chunksize=1)
    h=max(r.height for r in R); I=Image.new('RGB',(1600,h*-(-len(R)//2))); [I.paste(m,(800*(i%2),h*(i//2))) for i,m in enumerate(R)]; I.save(o)
