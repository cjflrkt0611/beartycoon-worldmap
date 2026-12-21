"""22-6 독립검토 9: 설치 기록 179곳 전체 — 건물 상자(±2) 안 물 넘침 후보
(가) 단단한 블록 위 흐르는 물(1-7)  (나) 물줄기(8) 바닥이 물·공기 아님  (다) 상자 바닥(y1) 아래로 샌 흐르는/떨어지는 물"""
import sys, collections
from pathlib import Path
WS = Path(__file__).resolve().parents[3]; sys.path.insert(0, str(WS/'Source')); sys.path.insert(0, str(WS/'Editing/22-0'))
import 건물대조 as G, b94_lib as L, b31_io as io
E = G.log_entries(); out = []
for i, d in enumerate(E):
    b = d['box']; x1, x2 = sorted((b['x1'], b['x2'])); z1, z2 = sorted((b['z1'], b['z2'])); y1, y2 = b['y1'], b['y2']
    try: V, (ox, oz) = L.read_box(x1-2, z1-2, x2+2, z2+2)
    except Exception as ex: print(i, '읽기 실패', ex); continue
    K = io.REG.keys
    A = []; B = []; C = []
    for x in range(x1-2, x2+3):
        for z in range(z1-2, z2+3):
            for y in range(max(y1-30, -63), y2+3):
                t = K[V[y+64, z-oz, x-ox]]
                if not t.startswith('minecraft:water['): continue
                l = int(t.split('level=')[1].split(']')[0]); bt = K[V[y+63, z-oz, x-ox]]
                bw = bt.startswith('minecraft:water['); ba = bt.endswith(':air')
                if y >= y1 and 1 <= l <= 7 and not bw and not ba: A.append((x, y, z, l, bt[10:30]))
                if y >= y1 and l >= 8 and not bw and not ba: B.append((x, y, z, bt[10:30]))
                if y < y1 and l >= 1 and x1 <= x <= x2 and z1 <= z <= z2: C.append((x, y, z, l))
    if A or B or C:
        out.append((i, d['label'], len(A), len(B), len(C), A[:4], B[:4], C[:4]))
        print(i, d['label'], (x1, y1, z1, x2, y2, z2), '가', len(A), '나', len(B), '다', len(C)); [print('    가', a) for a in A[:5]]; [print('    나', a) for a in B[:5]]; [print('    다', a) for a in C[:5]]
print('끝, 후보', len(out), '/', len(E))
