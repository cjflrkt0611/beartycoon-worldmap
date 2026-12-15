"""17-1 곰곰 시작섬: 팀 저장소 agunessuk/beartycoon-gear 의 world/tools/build_sky_island.py(씨앗 고정) 명령을 계산만 해서 블록 목록으로 만든다(서버에 안 보냄).
python -I -X utf8 섬목록만들기.py <build_sky_island.py> <world_plan json> → 시작섬_블록목록.txt (Y는 80 내린 12/15 높이)"""
import sys, collections
from pathlib import Path
src, plan = sys.argv[1], sys.argv[2]
code = Path(src).read_text(encoding='utf8').split('print("SKY_ISLAND"')[0]
g = {'__file__': src, '__name__': 'x'}; sys.argv = [src, plan]; exec(compile(code, src, 'exec'), g)
B = {}
for c in g['cmds']:
    t = c.split(' run ')[-1].split()
    if t[0] == 'setblock': x0, y0, z0 = map(int, t[1:4]); x1, y1, z1 = x0, y0, z0; b = t[4]
    elif t[0] == 'fill': x0, y0, z0, x1, y1, z1 = map(int, t[1:7]); b = t[7]
    else: continue
    for x in range(min(x0, x1), max(x0, x1)+1):
        for y in range(min(y0, y1), max(y0, y1)+1):
            for z in range(min(z0, z1), max(z0, z1)+1):
                if b.endswith(':air'): B.pop((x, y-80, z), None)
                else: B[(x, y-80, z)] = b
ks = list(B); print('중심', g['S']['center'], '블록', len(B), '범위', [(min(k[i] for k in ks), max(k[i] for k in ks)) for i in range(3)])
print(collections.Counter(B.values()).most_common())
for x, z in ((3350, 4050), (3350, 4047)): print((x, z), [B.get((x, y, z), '-') for y in (149, 150, 151, 152, 153)])
out = Path(__file__).with_name('시작섬_블록목록.txt'); out.write_text(''.join(f'{x} {y} {z} {b}\n' for (x, y, z), b in sorted(B.items())), encoding='utf8', newline='\n')
