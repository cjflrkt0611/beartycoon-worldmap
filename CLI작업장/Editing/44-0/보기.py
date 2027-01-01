"""눈높이 그림 여러 장. python 보기.py <저장> <후|전> [자리…]"""
import sys,os; H44=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[H44,H44+'/../39-0',H44+'/../37-1']
from 눈그림 import *; from multiprocessing import Pool
자리={'서':((2283,3473),(2326,6,3458),75),'못':((2312,3470),(2294,0,3444),75),'집':((2333,3503),(2344,8,3484),68),'언덕':((2338,3462),(2360,20,3446),75),'위':((2352,3462),(2338,5,3486),75),'바위':((2307,3462),(2328,8,3450),75),'숲':((2316,3440),(2294,4,3424),75),'들':((2292,3491),(2330,7,3460),72),'남':((2322,3512),(2344,10,3474),72),'길':((2262,3470),(2325,7,3456),62),'새':((2290,3510),(2338,5,3462),62)}
def one(a):
    k,how=a; d=np.load(H44+'/본/_꾸밈.npz',allow_pickle=True); V=GD.ids([str(q) for q in d['keys']])[d['V' if how=='후' else 'A']]; O=[int(v) for v in d['O']]; (x,z),L,f=자리[k]
    from 공용 import TT
    c=V[:,z-O[2],x-O[0]]; so=~(TT['air'][c]|TT['plant'][c]|TT['tree'][c]); y=int(np.nonzero(so)[0].max())+O[1]+1+1.62+(26 if k=='새' else 0); m=110; cz,cx=z-O[2],x-O[0]
    return 그림(V,O,(x+.5,y,z+.5),(L[0]+.5,L[1],L[2]+.5),f,(900,560),2,sun=(-.45,.62,.6))
if __name__=='__main__':
    ks=sys.argv[3:] or list(자리)
    with Pool(4) as p: R=p.map(one,[(k,sys.argv[2]) for k in ks],chunksize=1)
    c=2 if len(R)>1 else 1; I=Image.new('RGB',(c*903,-(-len(R)//c)*563)); [I.paste(o,(i%c*903,i//c*563)) for i,o in enumerate(R)]; I.save(sys.argv[1],quality=90)
