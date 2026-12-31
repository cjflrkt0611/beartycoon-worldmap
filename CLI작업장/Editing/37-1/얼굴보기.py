"""얼굴만 크게. python 얼굴보기.py <저장> <열> id…"""
import sys; from 사람그림 import *; from PIL import Image; from multiprocessing import Pool
def one(k):
    from 전원 import E; u,nm,f,kw,sc=E[k]; b=f(**kw); L=b.world(0,0,0,-8,sc); c=np.mean([q['t'] for q,p in zip(L,b.L) if p.get('p')=='머리'],0); return draw(None,None,L,(c[0]+.35,c[1]+.15,c[2]+3.1),tuple(c),25,(330,300),ss=2)
if __name__=='__main__':
    ks=sys.argv[3:]; n=int(sys.argv[2])
    with Pool(6) as p: I=p.map(one,ks)
    W=Image.new('RGB',(330*n,300*-(-len(ks)//n)))
    for i,m in enumerate(I): W.paste(m if isinstance(m,Image.Image) else Image.fromarray(m),(330*(i%n),300*(i//n)))
    W.save(sys.argv[1])
