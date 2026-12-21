"""22-0 고침3 계획 검사(읽기만): 쓰기 전 땅 + 산장2 목표로 최종 지표 높이를 만들어 1차와 비교.
- 이웃 열 높이차 4칸↑ 이어진 벽(바뀐 열 둘레), 처마 밑 골, 토템 구덩이, 뜬 눈 겹. 그림: 높이 음영 전/1차/2차."""
import sys, json
from pathlib import Path
import numpy as np
WS = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(WS/'Source'))
import b94_lib as L, b31_io as io, scan151
from PIL import Image
OUT = WS/'QA/22-0'
BX0, BZ0, BX1, BZ1 = 3694, 321, 3818, 423
L.AR = WS/'백업/15-1/22-0_설산산장_전/region'
V, (ox, oz) = L.read_box(BX0, BZ0, BX1, BZ1); T = scan151.tables(); lab = io.REG.keys
solid0 = ~(T['air'] | T['plant'] | T['fluid'] | T['leaf'])
isl = np.array([k.startswith('minecraft:snow[') for k in lab] + [False] * (len(T['air']) - len(lab)))
def top(lst):
    W = V.copy()
    idx = {k: i for i, k in enumerate(lab)}
    for e in lst:
        s = e['후']
        if s not in idx:
            io.REG.get(s.split('[')[0].replace('minecraft:', '')) if False else None
            idx[s] = idx.get(s, idx['minecraft:stone'])
        W[e['y'] + 64, e['z'] - oz, e['x'] - ox] = idx[s]
    TER = {'snow_block', 'dirt', 'stone', 'andesite', 'cobblestone', 'mossy_cobblestone', 'tuff', 'coarse_dirt', 'gravel'}
    keep_ = np.zeros(W.shape, bool)
    for e in lst:   # 건물 칸(지형 재료 아님)은 지표에서 뺌
        if e['후'].split('[')[0].replace('minecraft:', '') not in TER:
            keep_[e['y'] + 64, e['z'] - oz, e['x'] - ox] = True
    S = solid0[W] & ~isl[W] & ~keep_
    h = S.shape[0] - 1 - np.argmax(S[::-1], axis=0) - 64
    return h, W
h0, _ = top([])
h1, _ = top(json.load(open(OUT/'산장.json', encoding='utf8')))
L2 = json.load(open(OUT/'산장2.json', encoding='utf8'))
h2, W2 = top(L2)
ch = np.zeros_like(h0, bool)
for e in L2: ch[e['z'] - oz, e['x'] - ox] = True
def walls(h, mask):
    """바뀐 열과 그 이웃에서 이웃 높이차 ≥4 인 변 수, 그런 변이 곧게 5개↑ 이어진 줄 수."""
    n = 0; runs = 0
    for ax in (0, 1):
        d = np.abs(np.diff(h, axis=ax)) >= 4
        m = (mask[:-1] | mask[1:]) if ax == 0 else (mask[:, :-1] | mask[:, 1:])
        d &= m; n += int(d.sum())
        r = d if ax == 1 else d.T
        for row in (r.T if ax == 1 else r.T):
            c = 0
            for v in row:
                c = c + 1 if v else 0
                if c == 5: runs += 1
    return n, runs
m1 = np.zeros_like(ch)
for e in json.load(open(OUT/'산장.json', encoding='utf8')): m1[e['z'] - oz, e['x'] - ox] = True
print('높이차4↑ 변/곧은5칸 줄  1차', walls(h1, m1 | ch), ' 2차', walls(h2, m1 | ch), ' 원래', walls(h0, m1 | ch))
for nm, (x0, z0, x1, z1) in {'헛간 처마 x3774': (3774, 390, 3774, 395), '훈제막 처마 x3712': (3712, 399, 3712, 406), '토템 구덩이': (3797, 338, 3799, 341), '곰굴 서쪽 x3776': (3775, 351, 3777, 368), '곰굴 동쪽 끝 x3808–3809': (3806, 337, 3810, 362)}.items():
    s1 = h1[z0 - oz:z1 - oz + 1, x0 - ox:x1 - ox + 1]; s2 = h2[z0 - oz:z1 - oz + 1, x0 - ox:x1 - ox + 1]
    print(nm, '1차', s1.min(), '–', s1.max(), ' 2차', s2.min(), '–', s2.max())
# 그림: 높이 음영 3장
def shade(h):
    gy, gx = np.gradient(h.astype(float)); l = np.clip(0.6 - 0.25 * gx - 0.25 * gy, 0, 1)
    c = (h - 120) / 50.0
    rgb = np.stack([l * 235, l * (200 + 30 * c), l * 255], -1)
    return Image.fromarray(np.clip(rgb, 0, 255).astype('uint8')).resize((h.shape[1] * 5, h.shape[0] * 5), Image.NEAREST)
ims = [shade(h0), shade(h1), shade(h2)]
sh = Image.new('RGB', (sum(i.width for i in ims) + 20, ims[0].height), 'white'); x = 0
for i in ims: sh.paste(i, (x, 0)); x += i.width + 10
sh.save('계획_높이음영_원래_1차_2차.png'); print('그림 저장')
print('토템 둘레 2차 (z행, x3795–3801)')
for z in range(336, 344): print(z, list(h2[z - oz, 3795 - ox:3802 - ox]))
print('곰굴 동쪽 2차 (z행, x3800–3814)')
for z in range(334, 366, 3): print(z, list(h2[z - oz, 3800 - ox:3815 - ox]), ' 원래', list(h0[z - oz, 3806 - ox:3815 - ox]))
d = np.abs(np.diff(h2, axis=1)) >= 4; d0 = np.abs(np.diff(h0, axis=1)) >= 4
e = np.abs(np.diff(h2, axis=0)) >= 4; e0 = np.abs(np.diff(h0, axis=0)) >= 4
new = [(int(x + ox), int(z + oz), 'x') for z, x in np.argwhere(d & ~d0 & (ch[:, :-1] | ch[:, 1:]))] + [(int(x + ox), int(z + oz), 'z') for z, x in np.argwhere(e & ~e0 & (ch[:-1] | ch[1:]))]
print('새로 생긴 4칸↑ 턱', len(new)); import collections
print(collections.Counter((p[0] // 8 * 8, p[1] // 8 * 8) for p in new).most_common(10))
print('돌탑 북쪽 (z행 340–352, x3724–3746) 2차 / 원래')
for z in range(338, 354, 2): print(z, [int(v) for v in h2[z - oz, 3724 - ox:3747 - ox:2]], [int(v) for v in h0[z - oz, 3724 - ox:3747 - ox:2]])
print('오두막 둘레 (z390–394, x3734–3750) 2차/원래')
for z in range(388, 396, 2): print(z, [int(v) for v in h2[z - oz, 3734 - ox:3751 - ox]], [int(v) for v in h0[z - oz, 3734 - ox:3751 - ox]])
print('곰굴 서쪽 (z행, x3768–3784) 2차 / 1차')
for z in range(350, 370, 2): print(z, [int(v) for v in h2[z - oz, 3768 - ox:3785 - ox]], [int(v) for v in h1[z - oz, 3768 - ox:3785 - ox]])
