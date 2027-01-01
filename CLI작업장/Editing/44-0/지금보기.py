"""정본 지금 모습을 한 자리에서 둘러봄. python 지금보기.py <저장> x,z,보는x,보는z,바이옴 …"""
import sys,os; H44=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[H44,H44+'/../39-0',H44+'/../37-1']
from 눈그림 import *; from multiprocessing import Pool
def w(a):
    from 공용 import TT; from 놓기 import rdw
    x,z,lx,lz=map(int,a.split(',')[:4]); b=a.split(',')[4]; O=(x-130,-50,z-130); V=rdw(x-130,x+130,z-130,z+130,-50,70); c=V[:,130,130]; so=~(TT['air'][c]|TT['plant'][c]|TT['tree'][c]); y=int(np.nonzero(so)[0].max())-50+1; b=바이옴판(O,V.shape) if b=='칸' else b; return 그림(V,O,(x+.5,y+1.62,z+.5),(lx+.5,y+1,lz+.5),75,(900,560),1,b,sun=(-.45,.62,.6),far=100)
if __name__=='__main__':
    with Pool(4) as p: R=p.map(w,sys.argv[2:],chunksize=1)
    I=Image.new('RGB',(1806,563*-(-len(R)//2))); [I.paste(o,(i%2*903,i//2*563)) for i,o in enumerate(R)]; I.save(sys.argv[1],quality=88)
