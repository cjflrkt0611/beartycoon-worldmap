"""후보 자리의 지금 모습(정본 읽기): 높이 칸표·바이옴·땅 블록·지은 것·나무. python 자리재기.py x,z …"""
import sys,collections; import 들도구 as D; from 들도구 import *; from concurrent.futures import ProcessPoolExecutor
def 재(q):
    x,z=q; P=열기(x,z,1,-64,200); s=np.s_[60:240,60:240]; hh=P.h+P.O[1]; o=[f'## {x} {z} 지은{int(P.art[s].sum())} 나무{int(P.trunk[s].sum())} 물{int(P.wet[s].sum())}']
    o.append(str(collections.Counter(P.g(a,int(hh[b-P.O[2],a-P.O[0]]),b) for a in range(x-88,x+89,6) for b in range(z-88,z+89,6)).most_common(6)))
    o.append(str(collections.Counter(P.g(a,int(hh[b-P.O[2],a-P.O[0]])+1,b) for a in range(x-88,x+89,6) for b in range(z-88,z+89,6)).most_common(6)))
    for b in range(z-88,z+89,22): o.append(f'{b:5d} '+' '.join(f'{hh[b-P.O[2],a-P.O[0]]:4d}'+('~' if P.wet[b-P.O[2],a-P.O[0]] else '#' if P.art[b-P.O[2],a-P.O[0]] else ' ') for a in range(x-88,x+89,16)))
    return '\n'.join(o)
if __name__=='__main__':
    with ProcessPoolExecutor(5) as e:
        for r in e.map(재,[tuple(map(int,q.split(','))) for q in sys.argv[1:]]): print(r,flush=True)
