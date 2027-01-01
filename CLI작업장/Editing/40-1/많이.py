"""240자리 어림용 팩: 24자리를 열 벌로 늘려 먼 좌표(안 읽힌 땅)에 둠. python 많이.py <폴더>"""
import sys; from 팩 import *; from 소품 import 모형들; 자=자리읽기(); M,K=모형들(); out={}
def sh(v,d):
    if isinstance(v,(list,tuple)):
        if len(v)>=3 and all(isinstance(a,(int,float)) for a in v[:3]): return [v[0]+d,*v[1:]]
        return [sh(a,d) for a in v]
    return v
for r in range(10):
    for i,s in 자.items():
        n=dict(s)
        if r:
            for k,v in s.items():
                if k=='밭': n[k]=[v[0]+900*r,v[1]+900*r,*v[2:]]
                elif k in('시작','구멍'): n[k]=[v[0]+900*r,v[1]]
                elif k not in('둘레',): n[k]=sh(v,900*r)
        out[r*24+i]=n
만들기(pathlib.Path(sys.argv[1])/'bt_hide',out,M,K); print(len(out))
