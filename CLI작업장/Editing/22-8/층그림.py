"""기록 번호 + y → 그 층 평면 글자 그림(읽기만)."""
import sys; from pathlib import Path; WS=Path(__file__).resolve().parents[2]
for p in ('Source','Editing/22-0'): sys.path.insert(0,str(WS/p))
import numpy as np, b31_io as io, b94_lib as L, 건물대조 as G
i=int(sys.argv[1]); b=G.log_entries()[i]['box']; print(i,b); x1,x2=sorted((b['x1'],b['x2'])); z1,z2=sorted((b['z1'],b['z2']))
if len(sys.argv)>3 and ',' in sys.argv[3]: x1,x2,z1,z2=map(int,sys.argv[3].split(','))
V,(ox,oz)=L.read_box(x1,z1,x2,z2); N=io.REG.names
def ch(n): return '.' if n.endswith('air') else 'D' if n.endswith('_door') else 'H' if n=='ladder' else 'o' if 'lantern' in n or 'torch' in n else '~' if n=='water' else 's' if 'stairs' in n else '_' if 'slab' in n else 't' if 'trapdoor' in n else 'f' if 'fence' in n or 'wall' in n else 'c' if n in('chest','barrel') else ',' if 'carpet' in n or n in('short_grass','fern') else '#'
for y in map(int,sys.argv[2].split(',')):
    print('y',y,'x',x1,'z',z1)
    for r in V[y+64]: print(''.join(ch(N[k]) for k in r))
