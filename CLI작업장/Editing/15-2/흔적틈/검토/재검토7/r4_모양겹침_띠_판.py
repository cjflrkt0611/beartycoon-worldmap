"""재검토6 ④: 같은 종류 흔적 모양 겹침 최대값(종류별), 틈 깊이 ~ 테두리 거리 맞춤(동심 계단 띠), '후=전' 칸, 확대 그림.
python -I -X utf8 r4_모양겹침_띠.py → r4.json, 확대_틈1.png, 확대_틈3.png"""
import sys, json, collections
sys.dont_write_bytecode = True
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
from PIL import Image
V_, ZV_ = sys.argv[1], sys.argv[2]
HERE = Path(__file__).parent; TT = HERE.parent.parent
TP = json.load(open(TT / f'plan_흔적틈_{V_}.json', encoding='utf8'))['칸']
PL = json.load(open(TT / f'자리_{V_}.json', encoding='utf8'))
nm = lambda s: s.split('[')[0].split(':')[-1]
res = {}
# 1) 모양 겹침(k2와 같은 정의: 땅 기준 상대 좌표 + 이름, 4회전 최대 Jaccard) + 이름 무시판
shapes = collections.defaultdict(list)
for t in PL['흔적']:
    cl = [c for c in TP if c['왜'].startswith(f"흔적 {t['번호']} ") and nm(c['후']) != 'air' and not c['왜'].endswith('정리')]
    shapes[t['종류']].append((t['번호'], frozenset((c['x'] - t['x'], c['y'] - t['땅'], c['z'] - t['z'], nm(c['후'])) for c in cl)))
def rots(s, keep):
    out = []
    for r in range(4):
        q = set()
        for dx, dy, dz, n in s:
            for _ in range(r): dx, dz = -dz, dx
            q.add((dx, dy, dz, n) if keep else (dx, dy, dz))
        for fx in (1, -1):
            out.append(frozenset((a * fx, b, c, *d) for a, b, c, *d in q))
    return out
mx = {}
for k, lst in shapes.items():
    best = (0, None); best2 = (0, None)
    for i in range(len(lst)):
        for j in range(i + 1, len(lst)):
            b = max(len(a & lst[j][1]) / max(1, len(a | lst[j][1])) for a in rots(lst[i][1], True))
            sj = frozenset(p[:3] for p in lst[j][1])
            b2 = max(len(a & sj) / max(1, len(a | sj)) for a in rots(lst[i][1], False))
            if b > best[0]: best = (round(b, 2), [lst[i][0], lst[j][0]])
            if b2 > best2[0]: best2 = (round(b2, 2), [lst[i][0], lst[j][0]])
    mx[k] = dict(개수=len(lst), 최대겹침_이름포함_회전거울=best, 최대겹침_모양만=best2)
res['같은종류_겹침'] = mx
# 2) 자리 격자
res['흔적좌표_3나머지'] = dict(collections.Counter(f"{t['x'] % 3},{t['z'] % 3}" for t in PL['흔적']))
# 3) 깊이 ~ 테두리 거리
r3 = json.load(open(HERE / f'r3_틈벽_{V_}.json', encoding='utf8'))
M = np.load(TT / f'틈_{V_}.npz')
fit = {}
for k, ci in enumerate(PL['틈']):
    m = M[f'm{k}']; x0, y0, z0 = [int(v) for v in M['origins'][k]]
    fp = m.any(0); lowest = np.where(fp, y0 + np.argmax(m, 0) - 1, 0)
    d = nd.distance_transform_edt(fp)
    g = np.median([v for v in lowest[fp]])
    gl = [l for l in lowest[fp]]
    dep = (lowest.max() * 0 + 0)
    # 지면(파기 전)은 판 위 끝 근사: m 위 끝 - 3
    topc = np.where(fp, y0 + m.shape[0] - 1 - np.argmax(m[::-1], 0) - 3, 0)
    depth = (topc - lowest)[fp]; dist = d[fp]
    sel = dist <= np.percentile(dist, 70)
    A = np.polyfit(dist[sel], depth[sel], 1); pred = np.polyval(A, dist[sel])
    r2 = 1 - ((depth[sel] - pred) ** 2).sum() / ((depth[sel] - depth[sel].mean()) ** 2).sum()
    # 테두리 거리 1칸마다 깊이 증가 분포
    inc = collections.Counter()
    for dd in range(1, 8):
        a = depth[(dist >= dd) & (dist < dd + 1)]; b = depth[(dist >= dd + 1) & (dist < dd + 2)]
        if len(a) and len(b): inc[dd] = round(float(np.median(b) - np.median(a)), 1)
    fit[ci['이름']] = dict(기울기=round(float(A[0]), 2), R2_가장자리70퍼=round(float(r2), 2), 거리별_깊이증가_중앙=dict(inc))
res['깊이_테두리거리_맞춤'] = fit
res['후=전_칸'] = [[c['x'], c['y'], c['z'], c['전'], c['후'], c['왜']] for c in TP if c['전'] == c['후'] or (('[' not in c['전'] or '[' not in c['후']) and nm(c['전']) == nm(c['후']))]
json.dump(res, open(HERE / f'r4_{V_}.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1, default=str)
print(json.dumps(res, ensure_ascii=False, default=str))
# 4) 확대 그림(기존 시안 그림의 '후' 쪽을 2배)
PV = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Preview\15-2')
for n, box in (('틈1', (648, 120, 1288, 330)), ('틈3', (648, 150, 1288, 380))):
    im = Image.open(PV / f'흔적틈_{V_}_{n}.png').crop(box); im = im.resize((im.width * 2, im.height * 2), Image.NEAREST); im.save(HERE / f'확대_{V_}_{n}.png')
