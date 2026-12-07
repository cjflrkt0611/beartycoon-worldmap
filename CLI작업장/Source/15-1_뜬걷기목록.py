"""15-1 E1 뜬 덩어리 → 걷을 칸 목록(읽기만). 전체 검사 E1 목록에서 고를 무리를 다시 읽어 칸 단위로 펼친다.
python -I -X utf8 15-1_뜬걷기목록.py <태그> <출력.json> [최대칸=200] [곳=자연]
- 고르는 것: 곳이 '자연'(건물·설치 상자와 인공 3칸 밖), 종류가 잎만·나무·풀·꽃만·땅·돌, 칸 수 ≤ 최대칸.
- 다시 읽어 같은 자리에서 6방 이웃으로 여전히 떠 있는지(무리가 둘레 상자에 안 닿음) 확인한 칸만 넣는다.
- 출력: {"칸":[{x,y,z,전,후:"air"}], "무리":[...]}"""
import os, sys, json, collections, pathlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from scipy import ndimage as ndi
import scan151, b31_io as io, b94_lib as L
WS = pathlib.Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장')
tag, outp = sys.argv[1], sys.argv[2]; MAXN = int(sys.argv[3]) if len(sys.argv) > 3 else 200
WHERE = sys.argv[4].split(',') if len(sys.argv) > 4 else ['자연']
KINDS = ('잎만', '나무(줄기 포함)', '풀·꽃만', '땅·돌')
E1 = json.load(open(WS/f'QA/15-1/전체_{tag}_E1.json', encoding='utf8'))
sel = [e for e in E1 if e['곳'] in WHERE and e['종류'] in KINDS and e['n'] <= MAXN]
print('고른 무리', len(sel), '칸', sum(e['n'] for e in sel))
by = collections.defaultdict(list)
for e in sel: by[(e['x'] >> 6, e['z'] >> 6)].append(e)
cells = []; groups = []; skip = 0
for (bx, bz), es in sorted(by.items()):
    x0 = bx*64-16; z0 = bz*64-16; w = 96
    V, B, have = scan151.load(str(L.AR), x0, z0, w)
    T = scan151.tables(); air = T['air'][V]; plant = T['plant'][V]
    lab, n = ndi.label(~air & ~plant, np.ones((3, 3, 3)))      # 26방(대각선 닿음도 붙은 것), 풀·꽃·눈 덮개는 받침으로 안 침
    edge = np.zeros(n+1, bool)
    for s in (lab[:, 0], lab[:, -1], lab[:, :, 0], lab[:, :, -1], lab[0]): edge[np.unique(s)] = True
    seen = set()
    for e in es:
        c = lab[e['y']+64, e['z']-z0, e['x']-x0]
        if c == 0:                                             # 풀·꽃만 뜬 무리: 6방 무리 그대로
            m = np.zeros(V.shape, bool); m[e['y']+64, e['z']-z0, e['x']-x0] = True
        else:
            if edge[c]: skip += 1; continue
            if c in seen: continue
            seen.add(c); m = lab == c
        k = int(m.sum())
        if k > MAXN: skip += 1; continue
        up = np.zeros_like(m); up[1:] = m[:-1]; m = m | (up & plant)   # 걷는 칸 위에 얹힌 풀·눈도 같이
        k = int(m.sum())
        iy, iz, ix = np.nonzero(m)
        for a, b, d in zip(iy, iz, ix):
            cells.append(dict(x=int(x0+d), y=int(a-64), z=int(z0+b), 전=io.REG.keys[V[a, b, d]], 후='minecraft:air'))
        groups.append(dict(x=e['x'], y=e['y'], z=e['z'], n=k, 종류=e['종류'], blk=e['blk']))
json.dump({'칸': cells, '무리': groups}, open(outp, 'w', encoding='utf8'), ensure_ascii=False)
print('걷을 무리', len(groups), '칸', len(cells), '건너뜀', skip, '종류', dict(collections.Counter(g['종류'] for g in groups)))
