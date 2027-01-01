"""자리마다 곰·소품이 가장 많이 보이는 서는 자리를 찾음(읽기만). python 보는곳.py [자리…]"""
import sys,os; H=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[H]; os.chdir(H+'/../37-1'); from 읽기 import *; from 팩 import 자리읽기; 자=자리읽기(); from multiprocessing import Pool
def props(s):
    P=[(*s['곰자리'][:3],.5)]; t=s['퍼즐']
    if t=='돌': P+=[(s['가운데'][0]+2.35*math.cos(k*math.pi/4),s['가운데'][1],s['가운데'][2]+2.35*math.sin(k*math.pi/4),.4) for k in range(8)]+[(*s['돌'],.4)]
    if t=='배달': P+=[(*s['물건'],.4)]
    if t=='등불': P+=[(*p[:3],.5) for p in s['등']]
    if t=='꽃': P+=[(*p[:3],1.) for p in s['꽃'][:2]]
    if t=='무늬': P+=[(*s[k][:3],.1) for k in('본','판') for _ in(0,1)]
    return P
def 본(i):
    s=자[i]; P=props(s); x,y,z=s['곰자리'][:3]; R=14; G=땅(int(x)-R-8,int(x)+R+9,int(z)-R-8,int(z)+R+9,int(y)-8,int(y)+12); ox,oy,oz=G.o; C=[c for c in np.argwhere(G.W&G.fre) if abs(c[0]+oy-y)<=3 and 2.5<math.dist((c[2]+ox+.5,c[1]+oz+.5),(x,z))<R]
    def see(c,p):
        e=np.array((c[2]+ox+.5,c[0]+oy+1.62,c[1]+oz+.5)); q=np.array((p[0],p[1]+p[3],p[2])); n=int(np.linalg.norm(q-e)*6)+2; L=e+(q-e)*np.linspace(0,1,n)[:-3,None]; k=np.floor(L-[ox,oy,oz]).astype(int); return all(G.fre[a[1],a[2],a[0]] if 0<=a[1]<G.fre.shape[0] and 0<=a[2]<G.fre.shape[1] and 0<=a[0]<G.fre.shape[2] else True for a in k)
    def score(c): d=math.dist((c[2]+ox+.5,c[1]+oz+.5),np.mean([(p[0],p[2]) for p in P],0)); return sum(see(c,p) for p in P)-abs(d-5)*.12
    b=max(C,key=score); return i,len(P),sum(see(b,p) for p in P),(float(b[2]+ox)+.5,int(b[0]+oy),float(b[1]+oz)+.5),s['보기']
if __name__=='__main__':
    with Pool(6) as p: [print(*r) for r in p.map(본,[int(a) for a in sys.argv[1:]] or list(자),chunksize=1)]
