"""새벽녘 눈높이 그림. python 눈.py <저장.png> 'x,y,z>x,y,z' … (y 는 0이면 땅+1.6)"""
import sys,os; out=os.path.abspath(sys.argv[1]); os.chdir(os.path.dirname(os.path.abspath(__file__))+'/../37-1'); sys.path[:0]=['.']; from 공용 import *; from multiprocessing import Pool
def one(a):
    e,l=[list(map(float,q.split(','))) for q in a.split('>')]; x0,x1=int(min(e[0],l[0]))-40,int(max(e[0],l[0]))+40; z0,z1=int(min(e[2],l[2]))-40,int(max(e[2],l[2]))+40; V=rdw(x0,x1,z0,z1,60,150); O=(x0,60,z0); h=hmap(V,O)
    for q in(e,l):
        if q[1]==0: q[1]=h[int(q[2])-z0,int(q[0])-x0]+2.6
    return pic(Sc(V,O),e,l,75,size=(800,480),ss=1,title=a)
if __name__=='__main__':
    L=sys.argv[2:]
    with Pool(min(5,len(L))) as p: R=p.map(one,L,chunksize=1)
    I=Image.new('RGB',(1600,480*-(-len(R)//2))); [I.paste(m,(800*(i%2),480*(i//2))) for i,m in enumerate(R)]; I.save(out)
