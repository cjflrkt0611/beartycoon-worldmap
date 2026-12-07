"""15-0 3번(12/07 사용자 "아칼라섬에 설치한 건축물이 물 안에 기둥이 있도록 자연스럽게 조정"):
아칼라 호숫가 건물 셋(낚시 산장·그물 창고·어부의 집)의 원목 기둥이 물 표면에서 멈춰 있고, 물 위 마루 밑이 비어 있다.
① 기존 원목 기둥(맨 아래가 물 바로 위인 *_log/*_wood 열)을 물속 바닥까지 같은 원목(세로)으로 늘림.
② 물 위 마루(가장 낮은 건물 블록 아래가 빈칸 1–3칸 뒤 물)에 맹그로브 원목 기둥을 마루 밑에서 물속 바닥까지 새로 세움: 마루 가장자리 칸을 먼저 기존·새 기둥과 4칸 이상(체비셰프) 떨어지게, 그다음 안쪽을 5칸 이상.
바꾸는 칸: 기둥 칸(물·빈칸 → 원목)만. 마루·지붕은 건드리지 않음.
실행: python -I CLI작업장/Source/15-0_아칼라기둥.py [plan|write]"""
import sys, json, subprocess, collections
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
import b31_io as io, b94_lib as L
MODE = sys.argv[1] if len(sys.argv) > 1 else 'plan'
if MODE == 'write' and 'javaw.exe' in subprocess.run(['tasklist'], capture_output=True, text=True, errors='replace').stdout.lower(): sys.exit('게임이 켜져 있음')
B = {'낚시 산장': (3638, 67, 4452, 3668, 81, 4492), '그물 창고': (3644, 83, 4594, 3676, 97, 4624), '어부의 집': (3781, 75, 4469, 3823, 88, 4495)}
NATS = {'grass_block', 'mud', 'dirt', 'coarse_dirt', 'podzol', 'stone', 'andesite', 'diorite', 'granite', 'gravel', 'clay', 'sand', 'sandstone', 'moss_block', 'rooted_dirt', 'tuff', 'deepslate', 'cobblestone', 'red_sand', 'terracotta'}
SOFTW = ('water', 'seagrass', 'tall_seagrass', 'kelp', 'kelp_plant')
st = collections.Counter(); out = {}
for lab, (x1, y1, z1, x2, y2, z2) in B.items():
    V, (X0, Z0) = L.read_box(x1 - 2, z1 - 2, x2 + 2, z2 + 2); V0 = V.copy(); N = io.REG.names
    nm = [n.split('[')[0].split(':')[-1] for n in N]
    LOG = io.REG.get('mangrove_log', axis='y')
    isart = lambda b: nm[b] not in NATS and nm[b] not in ('air', 'cave_air', 'short_grass', 'tall_grass', 'lily_pad') + SOFTW and not nm[b].endswith('_leaves')
    def down(col, y):   # y부터 아래로 물·빈칸·물풀을 기둥으로, 바닥(고체)에 닿으면 멈춤. 바닥 못 찾으면 None
        ys = []
        while y > 64 + 40 and (nm[col[y]] in ('air', 'cave_air') + SOFTW):
            ys.append(y); y -= 1
        return ys if ys and nm[col[y]] not in ('air', 'cave_air') else None
    hz, wx = V.shape[1:]
    deck = np.zeros((hz, wx), bool); posts = np.zeros((hz, wx), bool); lo = np.full((hz, wx), -1)
    for z in range(z1 - Z0, z2 - Z0 + 1):
        for x in range(x1 - X0, x2 - X0 + 1):
            col = V[:, z, x]
            ys = [y for y in range(64 + y1 - 8, 64 + y2 + 1) if isart(col[y])]
            if not ys: continue
            l = min(ys); y = l - 1; k = 0
            while nm[col[y]] in ('air', 'cave_air') and k < 4: y -= 1; k += 1
            if nm[col[y]] != 'water': continue
            lo[z, x] = l
            if k == 0 and nm[col[l]].endswith(('_log', '_wood')): posts[z, x] = True
            else: deck[z, x] = True
    # ① 기존 기둥 늘리기
    for z, x in zip(*np.nonzero(posts)):
        col = V[:, z, x]; ys = down(col, lo[z, x] - 1)
        if ys is None: st[lab + '_기둥_바닥못찾음'] += 1; continue
        b = col[lo[z, x]]
        for y in ys: col[y] = b
        st[lab + '_기존기둥_늘림'] += 1; st[lab + '_늘린칸'] += len(ys)
    # ② 새 기둥: 기존 기둥에서 3칸 넘게, 4칸 격자(엇갈림)
    pts = [tuple(p) for p in np.argwhere(posts)]
    edge = deck & ~nd.binary_erosion(deck | posts, iterations=1)
    cand_l = []
    for m_, md in ((edge, 4), (deck & ~edge, 5)):
        for z, x in sorted(map(tuple, np.argwhere(m_))):
            if all(max(abs(z - a_), abs(x - b_)) >= md for a_, b_ in pts + cand_l): cand_l.append((z, x))
    cand = np.zeros_like(deck)
    for z, x in cand_l: cand[z, x] = True
    for z, x in zip(*np.nonzero(cand)):
        col = V[:, z, x]; ys = down(col, lo[z, x] - 1)
        if ys is None or len(ys) > 14: st[lab + '_새기둥_건너뜀'] += 1; continue
        for y in ys: col[y] = LOG
        st[lab + '_새기둥'] += 1; st[lab + '_새기둥칸'] += len(ys)
    st[lab + '_물위마루열'] = int(deck.sum()); st[lab + '_기존기둥열'] = int(posts.sum())
    ch = V != V0
    st[lab + '_바뀐칸'] = int(ch.sum())
    if MODE == 'write' and ch.any(): L.write_box(V, V0, (X0, Z0), log=lambda *a: None)
print(json.dumps(st, ensure_ascii=False))
(WS/'QA/15-0').mkdir(parents=True, exist_ok=True)
json.dump(st, open(WS/f'QA/15-0/아칼라기둥{"" if MODE == "write" else "_시험"}.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
