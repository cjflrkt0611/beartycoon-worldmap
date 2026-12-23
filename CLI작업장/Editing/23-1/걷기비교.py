"""쓰기 전(백업)·후 걷기: 출입문에서 점프 없이 닿는 층별 칸"""
import sys; from pathlib import Path; sys.path[:0]=[str(Path(__file__).resolve().parents[1]/'22-8/검토')]
import lib; lib.BK=lib.WS/'백업/15-1/23-1_로비단장_전/region'; import c_걷기 as c; from lib import *
for no in map(int,sys.argv[1:]):
    r=[]
    for t in('전','후'):
        w=World(no,t); k,S,F,d=c.run(no,w); r.append((c.lv(S,E[no]['box']),len(d),sum(isinstance(q[1],str) and '없음' in q[1] for q in d)))
    print(no,'같음' if r[0]==r[1] else '다름',*r)
