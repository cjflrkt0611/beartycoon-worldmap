"""저장본(npz)을 정한 자리에서 그림. python 판보기.py <저장> <npz> <눈x,y,z,보는x,y,z,바이옴> …  (npz 여러 개면 +로 이음)"""
import sys,os; H44=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[H44,H44+'/../39-0',H44+'/../37-1']
from 눈그림 import *; from multiprocessing import Pool
def w(a):
    f,v=a; q=v.split(','); e=list(map(float,q[:6])); d=np.load(f,allow_pickle=True); V=GD.ids([str(k) for k in d['keys']])[d['V']]; return 그림(V,[int(o) for o in d['O']],e[:3],e[3:],75,(900,560),1,q[6],sun=(-.45,.62,.6),far=110)
if __name__=='__main__':
    fs=sys.argv[2].split('+'); J=[(f,v) for v in sys.argv[3:] for f in fs]
    with Pool(4) as p: R=p.map(w,J,chunksize=1)
    n=len(fs); I=Image.new('RGB',(903*n,563*len(sys.argv[3:]))); [I.paste(o,(i%n*903,i//n*563)) for i,o in enumerate(R)]; I.save(sys.argv[1],quality=88)
