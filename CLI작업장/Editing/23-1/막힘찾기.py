"""덧붙임 가운데 예전에 몸이 지나던 칸에 놓인 것: 지붕 밑(실내·현관·계단)과 바깥을 나눠 셈, 지붕 밑 것을 빼면 길이 돌아오는지"""
import sys; from pathlib import Path; sys.path[:0]=[str(Path(__file__).resolve().parents[1]/'22-8/검토')]
import lib; lib.BK=lib.WS/'백업/15-1/23-1_로비단장_전/region'; import c_걷기 as c; from lib import *
no=int(sys.argv[1]); w=World(no,'전'); k,S,F,d=c.run(no,w); body=set()
for x,z,h in S:
    for X in{int(np.floor(x/4-.3)),int(np.floor(x/4+.2999))}:
        for Z in{int(np.floor(z/4-.3)),int(np.floor(z/4+.2999))}:
            for y in range(int(np.floor(h+.01)),int(np.floor(h+1.79))+1): body.add((X,y,Z))
L=[q for q in json.load(open(WS/f'QA/23-1/{no}.json',encoding='utf8')) if q['전'].endswith('air')]; hit=[(q['x'],q['y'],q['z'],q['후'].split('[')[0][10:]) for q in L if (q['x'],q['y'],q['z']) in body]
def roofed(x,y,z): return any(boxes(w.i(x,Y,z)) for Y in range(y+1,w.o[1]+w.sh[0]) if 'leaves' not in w.n(x,Y,z))
ins=[h for h in hit if sum(roofed(h[0]+a,h[1],h[2]+b) for a in(-1,0,1) for b in(-1,0,1))>=9]
w2=World(no,'후'); base=c.lv(c.run(no,World(no,'후'))[1],E[no]['box'])
def without(cs):
    w2.V=World(no,'후').V.copy()
    for h in cs: w2.V[h[1]-w2.o[1],h[2]-w2.o[2],h[0]-w2.o[0]]=io.REG.get('air')
    return c.lv(c.run(no,w2)[1],E[no]['box'])
print(no,E[no]['label'],'덧붙임',len(L),'몸 지나던 칸',len(hit),'지붕 밑',len(ins),collections.Counter(h[1] for h in ins)); print('  지붕 밑 뺀 뒤',without(ins)); print('  겹친 것 모두 뺀 뒤',without(hit)); print('  예',ins[:8])
