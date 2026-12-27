"""29-2 전후 그림. 그림.py <상자> <보기,…> [출처,…]"""
import sys; sys.argv0=sys.argv; sys.path[:0]=['../29-0','../28-0','../26-0']
from 눈그림 import *; BM=np.load('바이옴_새.npz'); bo=BM['o']; bns=BM['bn'].astype(str); PV=Path('../../Preview/29-2')
VW={'서끝':[('바깥 서쪽 하늘에서',(1975,95,1500),(2085,15,1640),82),('바깥에서 숲을 봄',(2030,None,1700),(2090,18,1765),85),('바깥 하늘에서 북쪽',(1975,95,1180),(2085,15,1040),82)],
 '남끝':[('바깥 남쪽 하늘에서',(2350,95,2055),(2200,12,1940),82),('바깥에서 숲을 봄',(2440,None,1985),(2370,15,1925),85),('바깥 하늘에서 동쪽',(2560,100,2055),(2760,12,1935),82)],
 '호수':[('야영지 앞 호숫가',(2738,3,1570),(2800,2,1532),85),('호수 하늘에서',(2650,80,1630),(2850,0,1470),82),('구덩이 하늘에서',(2790,75,1690),(2890,-5,1610),80),('마른 구덩이 바닥',(2858,-4,1600),(2882,-20,1609),85),('별지기 야영지',(2726,12,1610),(2742,-3,1584),80)]}
def view(f,new,n,ks,CUT=None):
    d=np.load(f); V=ids(d['keys'])[d['v']]; O=tuple(int(q) for q in d['o'])
    if CUT: a,b,c,e=CUT; V=V[:,c-O[2]:e-O[2],a-O[0]:b-O[0]].copy(); O=(a,O[1],c)
    H,Z,X=V.shape; B=BM['new' if new else 'old']; zi=(np.arange(Z)+O[2]-bo[1])//4; xi=(np.arange(X)+O[0]-bo[0])//4; g=(zi>=0)&(zi<B.shape[0]); b=np.full((Z,X),-1); xg=(xi>=0)&(xi<B.shape[1]); b[np.ix_(g,xg)]=B[np.ix_(zi[g],xi[xg])]; nms=np.array(io.REG.names+['?']).astype(str); m=int(V.max())+1; isl=np.isin(nms,['oak_leaves','dark_oak_leaves'])[V]; isg=(nms=='grass_block')[V]; NMf=None
    top=None
    for i in np.unique(b):
        q=bns[i] if i>=0 else ''
        if 'beartycoon' not in q: continue
        q=q.split(':')[1]; w=np.broadcast_to(b==i,V.shape); V[isl&w]=io.REG.get(f'tintl.{q}.oak_leaves'); V[isg&w]=io.REG.get(f'tintg.{q}.grass_block')
    lt=(np.array(io.REG.names+['?'])=='leaf_litter')[V]; u=np.zeros_like(lt); u[:-1]=lt[1:]; V[u&(V!=AIR)]=ids(['minecraft:podzol[snowy=false]'])[0]; S=Sc(V,O)
    for k in ks:
        t,e,l,fv=VW[n][k]
        if e[1] is None:
            c=V[:,e[2]-O[2],e[0]-O[0]]; y=[j for j in range(1,H-3) if c[j-1]!=AIR and c[j]==AIR and c[j+1]==AIR and full(c[j-1]) and not io.REG.names[c[j-1]].startswith('tintl')]; e=(e[0]+.5,min(y)+O[1]+1.8 if y else 40,e[2]+.5)
        pic(S,e,l,fv,size=(960,600),title=('시안' if new else '지금')+' · '+t).save(PV/f'_v_{n}_{"후" if new else "전"}_{k}.png')
from 짓기 import AIR; from 마무리도구 import full
if __name__=='__main__':
    n=sys.argv[1]; ks=[int(q) for q in sys.argv[2].split(',')]; new=sys.argv[3]=='후'; CT={'서끝':{0:(1970,2190,1440,1800),1:(1970,2190,1600,1850),2:(1970,2190,960,1260)},'호수':{3:(2830,2930,1560,1660),4:(2690,2830,1510,1640)},'남끝':{0:(2060,2380,1880,2060),1:(2250,2520,1880,2060),2:(2540,2880,1880,2060)}}
    for k in ks: view(('안_' if new else '지금_')+n+'.npz',new,n,[k],CT.get(n,{}).get(k))
