"""22-3 반복 건물: 설치 기록마다 구조물과 맞는 세계 칸(건물 칸)을 모음(읽기만).
python -I -X utf8 칸모으기.py → 건물칸.json {기록번호: {이름, 상자, 칸: [[x,y,z,상태],..]}}, 재료표 출력"""
import sys, json, collections
from pathlib import Path
WS = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(WS/'Source')); sys.path.insert(0, str(WS/'Editing/22-0'))
import b94_lib as L, b31_io as io
import 건물대조 as G
LAB = ('무선 전신탑', '발전소', '기술자의 집', '도적 망루', '도적 약탈품 창고', '도적 천막 숙소', '도적 목책 관문', '도적 두목 천막')
keys = io.REG.keys; out = {}
for i, d in enumerate(G.log_entries()):
    if d.get('label') not in LAB or not d.get('box'): continue
    b = d['box']; x1, x2, z1, z2, y1 = min(b['x1'], b['x2']), max(b['x1'], b['x2']), min(b['z1'], b['z2']), max(b['z1'], b['z2']), b['y1']
    item = sorted(G.BYLABEL[d['label']], key=lambda p: p['n'] != d.get('n'))[0]; S = G.load_struct(item)
    W, Lz = item['W'], item['L']; V, (ox, oz) = L.read_box(x1 - 2, z1 - 2, x2 + 2, z2 + 2)
    solid = [(c, s) for c, s in S.items() if not s.endswith(':air') and 'structure_void' not in s]
    best = None
    for k in range(4):
        if ((W, Lz) if k % 2 == 0 else (Lz, W)) != (x2 - x1 + 1, z2 - z1 + 1): continue
        for dy in (0, -1, 1, item.get('bot', 0), -item.get('bot', 0)):
            same = sum(keys[V[y1 + y + dy + 64, z1 + z - oz, x1 + x - ox]].split('[')[0] == s.split('[')[0] for c, s in solid[::5] for (x, y, z) in [G.rot(c, k, W, Lz)] if -64 <= y1 + y + dy < 320)
            if best is None or same > best[0]: best = (same, k, dy)
    _, k, dy = best; cells = []
    for c, s in solid:
        x, y, z = G.rot(c, k, W, Lz); wx, wy, wz = x1 + x, y1 + y + dy, z1 + z
        w = keys[V[wy + 64, wz - oz, wx - ox]]
        if w.split('[')[0] == s.split('[')[0]: cells.append([wx, wy, wz, w])
    out[i] = dict(이름=d['label'], 번호=d.get('n'), 돌림=k, 상자=[x1, y1, z1, x2, b['y2'], z2], 칸=cells, 설계칸=len(solid))
    print(i, d['label'], d.get('n'), (x1, z1), '맞음', len(cells), '/', len(solid))
json.dump(out, open(Path(__file__).parent/'건물칸.json', 'w', encoding='utf8'), ensure_ascii=False)
by = collections.defaultdict(collections.Counter)
for r in out.values():
    for c in r['칸']: by[r['이름'] + ' ' + r['번호']][c[3].split('[')[0].split(':')[-1]] += 1
for k, c in by.items(): print(k, c.most_common(14))
