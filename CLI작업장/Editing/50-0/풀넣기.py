"""소품·곰 둘레 풀을 걷음(바뀐 칸만, 백업·잠금은 15-1_고침). python 풀넣기.py <plan|write> <첫 번호> <끝 번호> <백업 이름>"""
import sys,json,os,importlib.util,pathlib; m,a,b,tag=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]; H=pathlib.Path(__file__).resolve().parent; sys.path[:0]=[str(H/'../48-0')]; sys.argv=sys.argv[:1]
from 자리잡기 import rdw,io
D=json.load(open(H/'본/걷을풀.json',encoding='utf8')); L={(x,y,z):n for i,k in D.items() if a<=int(i)<=b for x,y,z,n in k}
for (x,y,z),n in list(L.items()):   # 두 칸짜리는 짝도 함께
    if n in('tall_grass','large_fern','lilac','sunflower','peony','rose_bush','tall_dry_grass' if 0 else 'tall_grass','tall_seagrass','small_dripleaf','pitcher_plant'):
        V=rdw(x,x+1,z,z+1,y-1,y+2); nm=lambda i:str(io.REG.names[int(i)]).split(':')[-1]; half=str(io.REG.keys[int(V[1,0,0])]); dy=1 if 'half=lower' in half else -1
        if nm(V[1+dy,0,0])==n: L[x,y+dy,z]=n
F=[dict(x=x,y=y,z=z,전='minecraft:'+n,후='minecraft:air') for (x,y,z),n in sorted(L.items())]; sp=importlib.util.spec_from_file_location('고침',H.parents[1]/'Source/15-1_고침.py'); T=importlib.util.module_from_spec(sp); sp.loader.exec_module(T)
print('게임 켜짐',T.game_on()); r=T.apply(F,tag,m); print({k:(len(v) if k in('다름',) else v) for k,v in r.items()} if r else '', r['다름'][:5] if r else '')
