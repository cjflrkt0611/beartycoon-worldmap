"""22-6 독립검토 3: 분수 상자 전체 물 상태 — 단단한 블록 위 흐르는 물, 물줄기 바닥, 물받이 둘레"""
import sys, json, collections
from pathlib import Path
WS = Path(__file__).resolve().parents[3]; sys.path.insert(0, str(WS/'Source'))
import b94_lib as L, b31_io as io
base = WS/sys.argv[1] if len(sys.argv) > 1 else None
x0, x1, z0, z1 = 3083, 3151, 3185, 3253
V, (ox, oz) = L.read_box(x0-2, z0-2, x1+2, z1+2, base=base); K = io.REG.keys
def s(x, y, z): return K[V[y+64, z-oz, x-ox]]
def W(t): return t.startswith('minecraft:water')
def lv(t): return int(t.split('level=')[1].split(']')[0].split(',')[0]) if W(t) else -1
def solid(t): return not (W(t) or t.endswith(':air') or 'waterlogged=true' in t) 
def soft(t): return t.endswith(':air') or any(k in t for k in ('vine','torch','flower','grass','fern','carpet','button','rail','sign','banner','lantern'))
spread = []; bottoms = []; wl = []
for x in range(x0, x1+1):
    for z in range(z0, z1+1):
        for y in range(86, 130):
            t = s(x, y, z)
            if 'waterlogged=true' in t and y >= 89: wl.append((x, y, z, t[10:]))
            if not W(t): continue
            b = s(x, y-1, z); l = lv(t)
            if 1 <= l <= 7 and y >= 90 and not W(b) and not b.endswith(':air'): spread.append((x, y, z, l, b[10:]))
            if l >= 8 and not W(b): bottoms.append((x, y, z, b[10:]))
print('단단한 블록 위 y90+ 흐르는 물(1-7):', len(spread))
for e in spread: print('  ', e)
print('물줄기(8) 바닥이 물 아님:', len(bottoms))
for e in bottoms: print('  ', e)
print('물 잠긴 블록 y89+:', len(wl))
for e in wl[:30]: print('  ', e)
# 물받이 둘레
F = json.load(open(WS/'QA/22-6/물고침.json', encoding='utf8'))
for e in F:
    if e['후'].startswith('minecraft:water') and e['x'] < 3200:
        x, y, z = e['x'], e['y'], e['z']
        nb = {d: s(x+a, y+b_, z+c)[10:] for d, (a, b_, c) in dict(동=(1,0,0), 서=(-1,0,0), 남=(0,0,1), 북=(0,0,-1), 아래=(0,-1,0), 위=(0,1,0)).items()}
        leak = [d for d, t in nb.items() if d != '위' and (t == 'air' or t.startswith('water[level=') and not t.startswith('water[level=0'))]
        print((x, y, z), s(x,y,z)[10:], '열림:', leak or '-', {d: t[:22] for d, t in nb.items()})
