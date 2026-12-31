"""방 이름과 칸 자리: 실내를 넣기 전 백업에서 설계를 다시 풀어 얻음(지금 정본과 같은 방) → 방자리.json {건물:[[y,쓰임,[[x,z]…]]…]}"""
import json; from 설계 import *; import 도구 as _T; from pathlib import Path
B=Path('../../백업/15-1/38-0_새벽녘실내_전/region')
def f(i):
    _T.AR=B; n,c,R=만들기(i); return i,c,[(int(a[0]),a[1],a[5]) for a in R if len(a)>5]
if __name__=='__main__':
    with Pool(5) as p: L=p.map(f,list(안),chunksize=1)
    print([(i,c,len(r)) for i,c,r in L]); json.dump({i:r for i,c,r in L},open('../38-0/방자리.json','w',encoding='utf8'),ensure_ascii=False)
