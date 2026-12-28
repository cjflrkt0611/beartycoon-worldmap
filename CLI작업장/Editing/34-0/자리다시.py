"""게임확인_목록.md 의 /tp 자리가 설 수 있는지: 발·머리 칸이 비고 발밑이 단단한지"""
from 공 import *
import re,pathlib
t=(pathlib.Path(__file__).resolve().parents[3]/'handoff/인계_Claude_월드맵_20261229_v2/docs/게임확인_목록.md').read_text('utf8') if (pathlib.Path(__file__).resolve().parents[3]/'handoff').exists() else open(sys.argv[1],encoding='utf8').read()
L=sorted({tuple(map(int,m)) for m in re.findall(r'/tp (-?\d+) (-?\d+) (-?\d+)',t)}); bad=0
for x,y,z in L:
    V=rdw(x-1,x+2,z-1,z+2,y-3,y+4); c=V[:,1,1]; e=(TT['air']|TT['plant'])[c]; f=TT['fluid'][c]
    if not(e[3] and e[4] and not e[2] and not f[2]): bad+=1; print('못 섬',(x,y,z),[nx(k) for k in c])
print('자리',len(L),'못 서는 곳',bad)
