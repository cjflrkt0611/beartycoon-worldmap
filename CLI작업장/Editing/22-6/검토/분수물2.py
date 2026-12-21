"""22-6 독립검토 3b: 분수 상자 전체 — (가) 단단한 블록(가마솥 포함) 위 y90+ 흐르는 물, (나) 물줄기 바닥이 물 아님, (다) 먹여 줄 물이 없는 흐르는 물(고아)"""
import sys
from pathlib import Path
WS = Path(__file__).resolve().parents[3]; sys.path.insert(0, str(WS/'Source'))
import b94_lib as L, b31_io as io
base = WS/sys.argv[1] if len(sys.argv) > 1 else None
x0, x1, z0, z1 = 3083, 3151, 3185, 3253
V, (ox, oz) = L.read_box(x0-2, z0-2, x1+2, z1+2, base=base); K = io.REG.keys
def s(x, y, z): return K[V[y+64, z-oz, x-ox]]
def W(t): return t.startswith('minecraft:water[')
def lv(t): return int(t.split('level=')[1].split(']')[0]) if W(t) else -1
A, B, C = [], [], []
for x in range(x0, x1+1):
    for z in range(z0, z1+1):
        for y in range(85, 140):
            t = s(x, y, z)
            if not W(t): continue
            b = s(x, y-1, z); l = lv(t)
            if 1 <= l <= 7 and y >= 90 and not W(b) and not b.endswith(':air'): A.append((x, y, z, l, b[10:]))
            if l >= 8 and not W(b): B.append((x, y, z, b[10:]))
            if 1 <= l <= 7:
                fed = W(s(x, y+1, z))
                for a, c in ((1,0),(-1,0),(0,1),(0,-1)):
                    n = s(x+a, y, z+c); nb = s(x+a, y-1, z+c)
                    if W(n) and (lv(n) < l or lv(n) >= 8) and not (W(nb) and lv(n) != 0 and lv(n) < 8) : fed = True
                    if W(n) and lv(n) >= 8 and not W(nb): fed = True
                    if W(n) and lv(n) == 0: fed = True
                if not fed: C.append((x, y, z, l, b[10:]))
print('(가) 단단한 블록 위 y90+ 흐르는 물', len(A)); [print('  ', e) for e in A]
print('(나) 물줄기 바닥이 물 아님', len(B)); [print('  ', e) for e in B]
print('(다) 먹여 줄 물 없는 흐르는 물', len(C)); [print('  ', e) for e in C]
