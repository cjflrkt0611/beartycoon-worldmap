"""구역 칠 8판 핵심 수치를 검토 스크립트(r3·r4)와 다른 방법으로 다시 잼(읽기만).
- 구역 = 바이옴 목록 4×4 칸(설계 ZP 안 씀), 지면 = 새 판독 + 블록 목록 직접 얹기
- 흙 덩어리 4연결·8연결 둘 다, 64창 16칸 걸음, 자갈 조각, 덮개 비율, 나 랜드마크 모음, 가 뼈 모음
python -I -X utf8 k6_구역칠_다른방법.py → k6.json"""
import json, collections, math
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
HERE = Path(__file__).parent; ZO = HERE.parent.parent / '구역칠'
R = np.load(HERE / 'k1_판독.npz'); OX, OZ = [int(v) for v in R['origin']]; H, W = R['gy'].shape
KEYS = [str(k).split('[')[0].split(':')[-1] for k in R['keys']]; KA = np.array(KEYS)
gy = R['gy']; G0 = KA[R['gk']]; U0 = KA[R['u1']]
G1 = G0.copy(); U1 = U0.copy()
for c in json.load(open(ZO / 'plan_구역칠_8.json', encoding='utf8'))['칸']:
    z, x = c['z'] - OZ, c['x'] - OX; n = c['후'].split('[')[0].split(':')[-1]
    if c['y'] == gy[z, x]: G1[z, x] = n
    elif c['y'] == gy[z, x] + 1: U1[z, x] = n
zone = np.full((H, W), '', object)
for c in json.load(open(ZO / '바이옴_구역칠_8.json', encoding='utf8'))['칸']:
    z, x = c['z'] - OZ, c['x'] - OX; zone[z:z + 4, x:x + 4] = {'old_lakebed': '가', 'pale_garden': '나', 'copper': '다'}.get(c['후'].split(':')[-1], '?')
zone = zone.astype(str)
wet = R['f_wat']; tree = R['f_tree']
slr = np.hypot(*np.gradient(gy.astype(float)))         # 날것 경사(흐림 없음)
res = {}
DIRT = ['coarse_dirt', 'gravel']
new = (G1 != G0)
for conn, st in (('4연결', None), ('8연결', np.ones((3, 3)))):
    d1 = np.isin(G1, DIRT) & ~wet
    lab, n = nd.label(d1, structure=st); sz = np.bincount(lab.ravel()); sz[0] = 0
    big = []
    for i in np.nonzero(sz >= 600)[0]:
        m = lab == i
        if (m & new).any(): zs, xs = np.nonzero(m); big.append([int(sz[i]), int((m & new).sum()), round(float(slr[m].mean()), 2), f'/tp @s {int(np.median(xs) + OX)} ~ {int(np.median(zs) + OZ)}'])
    res[f'600칸↑_새칸든_흙덩어리_{conn}'] = big
    # 400–599(경고)
    res[f'400-599칸_새칸든_{conn}'] = int(sum(1 for i in np.nonzero((sz >= 400) & (sz < 600))[0] if (new & (lab == i)).any()))
# 새 흙 무리 안 잔디 구멍(고리·점박이): 무리 채움 - 무리
nd_ = np.isin(G1, DIRT) & new
lab, n = nd.label(nd_, structure=np.ones((3, 3))); holes_tot = 0; worst = 0
for i in range(1, n + 1):
    m = lab == i
    if m.sum() < 50: continue
    zs, xs = np.nonzero(m); sl_ = (slice(zs.min(), zs.max() + 1), slice(xs.min(), xs.max() + 1))
    h = nd.binary_fill_holes(m[sl_]) & ~m[sl_]; hl, hn = nd.label(h); holes_tot += hn; worst = max(worst, hn)
res['새흙무리(50칸↑)_속구멍_합·최대'] = [holes_tot, worst]
# 자갈 조각(4연결)
gv = (G1 == 'gravel') & new; lab, n = nd.label(gv); s = np.bincount(lab.ravel())[1:]
res['새자갈_조각·1to3칸·최대'] = [int(n), int((s <= 3).sum()), int(s.max()) if n else 0]
zs, xs = np.nonzero(np.isin(lab, np.nonzero(s <= 3)[0] + 1)); res['새자갈_1to3칸_예'] = [[int(x + OX), int(z + OZ)] for z, x in list(zip(zs, xs))[:6]]
# 64창(16칸 걸음): 평지(날것 경사 평균<0.3), 바뀐 칸이 있는 창, 전 85↑ → 후 85↓
cnt = collections.Counter(); ex = []
for z in ('가', '나', '다'):
    zm = zone == z
    for a in range(0, H - 63, 16):
        for b in range(0, W - 63, 16):
            sl = (slice(a, a + 64), slice(b, b + 64)); m = ~wet[sl] & (zm[sl] | (np.isin(zone[sl], ['가', '나', '다']) == False))
            if zm[sl].sum() < 2048 or not new[sl].any() or slr[sl][m].mean() >= 0.3: continue
            def top(G): c = collections.Counter(G[sl][m].tolist()); return c.most_common(1)[0][1] / m.sum()
            t0, t1 = top(G0), top(G1)
            cnt[f'{z}_창'] += 1
            if t0 >= 0.85 and t1 < 0.85: cnt[f'{z}_85아래로'] += 1; ex.append([z, round(t0, 3), round(t1, 3), f'/tp @s {b + 32 + OX} ~ {a + 32 + OZ}'])
res['64창_16걸음'] = dict(cnt); res['64창_예'] = ex[:8]
# 덮개(잔디 위 식물) 비율: 구역 안 잔디·지면, 나무·물 밖
PL = {'short_grass', 'fern', 'bush', 'leaf_litter', 'short_dry_grass', 'tall_dry_grass', 'dead_bush', 'pale_moss_carpet', 'dandelion', 'poppy', 'cornflower', 'orange_tulip', 'red_tulip',
      'wildflowers', 'tall_grass', 'large_fern', 'oxeye_daisy', 'azure_bluet', 'allium', 'pink_tulip', 'white_tulip', 'lily_of_the_valley', 'pink_petals', 'firefly_bush', 'moss_carpet',
      'sunflower', 'lilac', 'rose_bush', 'peony', 'sweet_berry_bush'}
FL = {'dandelion', 'poppy', 'cornflower', 'orange_tulip', 'red_tulip', 'wildflowers', 'oxeye_daisy', 'azure_bluet', 'allium', 'pink_tulip', 'white_tulip', 'lily_of_the_valley', 'sunflower', 'lilac', 'rose_bush', 'peony'}
cov = {}
for z in ('가', '나', '다'):
    m = (zone == z) & np.isin(G0, ['grass_block', 'podzol', 'coarse_dirt', 'dirt', 'rooted_dirt', 'moss_block']) & ~wet & ~tree
    cov[z] = dict(덮개_전=round(float(np.isin(U0[m], list(PL)).mean()), 3), 덮개_후=round(float(np.isin(U1[m], list(PL)).mean()), 3),
                  꽃_전=round(float(np.isin(U0[m], list(FL)).mean()), 3), 꽃_후=round(float(np.isin(U1[m], list(FL)).mean()), 3),
                  맨잔디_전=round(float(((U0[m] == 'air') & (G0[m] == 'grass_block')).mean()), 3), 맨잔디_후=round(float(((U1[m] == 'air') & (G1[m] == 'grass_block')).mean()), 3))
res['덮개'] = cov
# 나 랜드마크 150칸 안/밖: 새 거친 흙·이끼 깔개 비율(잔디 중)
LM = {'성문': (2401, 2557), '영묘': (2134, 2722), '거상': (1421, 2633), '그루터기': (1848, 2348)}
ZZ, XX = np.mgrid[OZ:OZ + H, OX:OX + W]
lmd = np.min([np.hypot(XX - a, ZZ - b) for a, b in LM.values()], axis=0)
m = (zone == '나') & (G0 == 'grass_block') & ~wet & ~tree
newcd = (G1 == 'coarse_dirt') & (G0 != 'coarse_dirt'); newmo = (U1 == 'pale_moss_carpet') & (U0 != 'pale_moss_carpet')
o = {}
for k, (a, b) in {'0-150': (0, 150), '150+': (150, 1e9)}.items():
    mm = m & (lmd >= a) & (lmd < b)
    o[k] = dict(칸=int(mm.sum()), 새거친흙=round(float(newcd[mm].mean()), 4), 새이끼=round(float(newmo[mm].mean()), 4))
o['안/밖_배율'] = dict(거친흙=round(o['0-150']['새거친흙'] / max(o['150+']['새거친흙'], 1e-9), 2), 이끼=round(o['0-150']['새이끼'] / max(o['150+']['새이끼'], 1e-9), 2))
res['나_랜드마크150'] = o
# 가 뼈 60칸 안/밖: 새 거친 흙 비율
bone = (KA[R['tk']] == 'bone_block') | (G0 == 'bone_block'); bd = nd.distance_transform_edt(~bone)
m = (zone == '가') & (G0 == 'grass_block') & ~wet & ~tree
o = {}
for k, (a, b) in {'0-60': (0, 60), '60-120': (60, 120), '120+': (120, 1e9)}.items():
    mm = m & (bd >= a) & (bd < b); o[k] = dict(칸=int(mm.sum()), 새거친흙=round(float(newcd[mm].mean()), 4), 새마른풀=round(float(np.isin(U1[mm], ['short_dry_grass', 'tall_dry_grass']).mean() - np.isin(U0[mm], ['short_dry_grass', 'tall_dry_grass']).mean()), 3))
res['가_뼈거리'] = o
# 다와 화산 둘레·로비 바이옴 거리(바이옴 지표 4×4, 새 판독)
BN = [str(b).split(':')[-1] for b in R['bionames']]; bs = R['bsurf']
B = np.array(BN)[bs]
for z in ('다',):
    zm4 = zone[::4, ::4] == z
    for b_ in ('windswept_hills', 'pale_garden', 'meadow', 'stony_peaks', 'windswept_gravelly_hills'):
        bm = (B == b_) & ~zm4
        if bm.any(): res[f'다↔{b_}_최소거리(칸)'] = round(float(nd.distance_transform_edt(~bm)[zm4].min() * 4), 1)
json.dump(res, open(HERE / 'k6.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
print(json.dumps(res, ensure_ascii=False))
