"""재검토6 ⑤: 구역 칠 9판 Z1–Z3 다시 재기(읽기만, k1_판독.npz = 이번에 새로 읽은 정본).
Z1 구역 속 구멍(4×4 바이옴 목록으로 만든 구역 마스크), Z2 가 새 거친 흙 뼈 거리별 비율, Z3 자갈 4연결 1–3칸 조각(정본 지면 자갈 + 새 자갈)
python -I -X utf8 r5_구역9.py → r5_구역10.json"""
import sys, json, collections
sys.dont_write_bytecode = True
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
HERE = Path(__file__).parent; ZO = HERE.parent.parent.parent / '구역칠'
R = np.load(HERE / 'k1_판독.npz'); OX, OZ = [int(v) for v in R['origin']]; H, W = R['gy'].shape
KEYS = [str(k) for k in R['keys']]; nm = lambda s: s.split('[')[0].split(':')[-1]
KN = np.array([nm(k) for k in KEYS])
BL = json.load(open(ZO / '바이옴_구역칠_10.json', encoding='utf8'))['칸']
ZP = json.load(open(ZO / 'plan_구역칠_10.json', encoding='utf8'))['칸']
res = {}
# Z1
zm = np.full((H // 4, W // 4), '', object)
for c in BL:
    i, j = (c['z'] - OZ) // 4, (c['x'] - OX) // 4
    if 0 <= i < H // 4 and 0 <= j < W // 4: zm[i, j] = c.get('구역', '')
z1 = {}
for z in ('가', '나', '다'):
    m = zm == z; holes = nd.binary_fill_holes(m) & ~m; lab, n = nd.label(holes); sz = np.bincount(lab.ravel())[1:] * 16
    lst = []
    for k in np.argsort(-sz)[:8]:
        ii, jj = np.nonzero(lab == k + 1); lst.append([int(sz[k]), f'/tp @s {int(np.median(jj) * 4 + OX)} ~ {int(np.median(ii) * 4 + OZ)}'])
    lab2, n2 = nd.label(m); z1[z] = dict(조각=int(n2), 구멍수=int(n), 구멍_칸=lst)
res['Z1_구멍'] = z1
# Z3: 자갈
gk = KN[R['gk']]; grav = gk == 'gravel'; newg = np.zeros((H, W), bool); remg = np.zeros((H, W), bool)
coarse_new = np.zeros((H, W), bool); ground_cells = np.zeros((H, W), bool); zone_of = np.full((H, W), '', object)
for c in ZP:
    i, j = c['z'] - OZ, c['x'] - OX
    if not (0 <= i < H and 0 <= j < W): continue
    if c['y'] == int(R['gy'][i, j]):
        ground_cells[i, j] = True; zone_of[i, j] = c['왜'][0]
        if nm(c['후']) == 'gravel': newg[i, j] = True
        elif nm(c['전']) == 'gravel': remg[i, j] = True
        if nm(c['후']) == 'coarse_dirt' and nm(c['전']) != 'coarse_dirt': coarse_new[i, j] = True
g_after = (grav & ~remg) | newg
lab, n = nd.label(g_after); sz = np.bincount(lab.ravel())[1:]
touched = set(np.unique(lab[newg])) - {0}
small = [(int(sz[k - 1]), int(np.median(np.nonzero(lab == k)[1]) + OX), int(np.median(np.nonzero(lab == k)[0]) + OZ)) for k in touched if sz[k - 1] <= 3]
res['Z3_자갈'] = dict(새자갈칸=int(newg.sum()), 새자갈든조각=len(touched), 그중_1to3칸=len(small), 예=small[:10], 최대=int(max(sz[k - 1] for k in touched)) if touched else 0)
# Z2: 가 새 거친 흙 - 뼈 거리
bone = KN[R['tk']] == 'bone_block'
d = nd.distance_transform_edt(~bone)
ga = np.zeros((H, W), bool)
for c in BL:
    if c.get('구역') == '가':
        i, j = (c['z'] - OZ), (c['x'] - OX); ga[max(0, i):i + 4, max(0, j):j + 4] = True
grassish = np.isin(gk, ['grass_block', 'coarse_dirt', 'dirt', 'podzol'])
z2 = {}
for a, b in ((0, 30), (30, 60), (60, 120), (120, 999)):
    m = ga & grassish & (d >= a) & (d < b)
    z2[f'{a}-{b}칸'] = dict(칸=int(m.sum()), 새거친흙비율=round(float((coarse_new & m).sum() / max(1, m.sum())), 3))
res['Z2_가_뼈거리'] = z2
res['뼈칸'] = int(bone.sum())
json.dump(res, open(HERE / 'r5_구역10.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
print(json.dumps(res, ensure_ascii=False))
# 재검토7 더함: 조각 크기 전부, 4×4 칸 1–2개 조각·구멍, 거친 흙 전체(기존+새) 비율
for z in ('가', '나', '다'):
    m = zm == z; lab, n = nd.label(m); sz = np.bincount(lab.ravel())[1:]
    holes = nd.binary_fill_holes(m) & ~m; hl, hn = nd.label(holes); hs = np.bincount(hl.ravel())[1:]
    res['Z1_구멍'][z]['조각_4x4칸수'] = sorted([int(s) for s in sz], reverse=True)[:10]
    res['Z1_구멍'][z]['구멍_4x4칸수'] = sorted([int(s) for s in hs], reverse=True)[:10]
coarse_all = np.zeros((H, W), bool)
coarse_all |= (gk == 'coarse_dirt')
for c in ZP:
    i, j = c['z'] - OZ, c['x'] - OX
    if 0 <= i < H and 0 <= j < W and c['y'] == int(R['gy'][i, j]):
        coarse_all[i, j] = nm(c['후']) == 'coarse_dirt'
for a, b in ((0, 30), (30, 60), (60, 120), (120, 999)):
    m = ga & grassish & (d >= a) & (d < b)
    res['Z2_가_뼈거리'][f'{a}-{b}칸']['거친흙전체비율(지금정본+①)'] = round(float((coarse_all & m).sum() / max(1, m.sum())), 3)
    res['Z2_가_뼈거리'][f'{a}-{b}칸']['정본에이미거친흙'] = round(float(((gk == 'coarse_dirt') & m).sum() / max(1, m.sum())), 3)
json.dump(res, open(HERE / 'r5_구역10.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
print(json.dumps(res, ensure_ascii=False))
