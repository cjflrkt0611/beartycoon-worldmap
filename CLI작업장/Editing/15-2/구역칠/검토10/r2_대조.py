"""목록 대조(읽기만): 블록 목록 '전'·바이옴 목록 '전' ↔ 새로 읽은 정본, 바뀌는 칸 옆 길·물·나무·인공·설치 상자.
python -I -X utf8 r2_대조.py → r2_대조.json"""
import sys, json, gzip, os, collections
sys.dont_write_bytecode = True
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
SRC = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Source'); sys.path.insert(0, str(SRC))
import b31_io as io, b94_lib as L
HERE = Path(__file__).parent; Z = HERE.parent
R = np.load(HERE.parent / '검토' / 'r1_판독.npz'); OX, OZ = [int(v) for v in R['origin']]
KEYS = [str(k) for k in R['keys']]; BN = [str(b) for b in R['bionames']]
nm = lambda i: KEYS[i].split('[')[0].split(':')[-1]
gy, gk, u1 = R['gy'], R['gk'], R['u1']
H, W = gy.shape
res = {}
# ---- 블록 목록 대조: 정본에서 그 칸을 직접 읽음(청크 단위)
cells = json.load(open(Z / 'plan_구역칠_10.json', encoding='utf8'))['칸']
res['블록칸'] = len(cells)
by = collections.defaultdict(list)
for c in cells: by[(c['x'] >> 9, c['z'] >> 9)].append(c)
mis = []; ok = 0; dup = collections.Counter((c['x'], c['y'], c['z']) for c in cells)
for (a, b), cl in sorted(by.items()):
    raw = (L.AR / f'r.{a}.{b}.mca').read_bytes(); cache = {}
    for c in cl:
        i = ((c['z'] & 511) >> 4) * 32 + ((c['x'] & 511) >> 4)
        if i not in cache: cache[i] = io.chunk_volume(io.parse(io.payload(raw, i))[1])
        k = io.REG.keys[cache[i][c['y'] + 64, c['z'] & 15, c['x'] & 15]]
        if k == c['전']: ok += 1
        else: mis.append(dict(c, 지금=k))
res['블록_전일치'] = ok; res['블록_전불일치'] = len(mis); res['블록_불일치예'] = mis[:10]; res['같은칸_두번'] = sum(1 for v in dup.values() if v > 1)
res['리전'] = sorted(f'r.{a}.{b}' for a, b in by)
# 칸 종류: 지면칸이면 y==gy, 덮개칸이면 y==gy+1
kind = collections.Counter(); bad_y = []
for c in cells:
    zi, xi = c['z'] - OZ, c['x'] - OX
    if c['왜'].endswith('지면'):
        kind['지면'] += 1
        if c['y'] != gy[zi, xi]: bad_y.append(c)
    else:
        kind['덮개'] += 1
        if c['y'] != gy[zi, xi] + 1: bad_y.append(c)
res['종류'] = dict(kind); res['높이안맞음'] = len(bad_y)
res['전후쌍'] = collections.Counter(f"{c['전'].split('[')[0].split(':')[-1]}→{c['후'].split('[')[0].split(':')[-1]}" for c in cells).most_common(30)
res['후_상태'] = collections.Counter(c['후'] for c in cells if '[' in c['후']).most_common(20)
# ---- 바뀌는 칸 둘레(가로 1칸·2칸·3칸) 표식
chg = np.zeros((H, W), bool)
for c in cells: chg[c['z'] - OZ, c['x'] - OX] = True
pathd = nd.distance_transform_edt(~R['f_path']); watd = nd.distance_transform_edt(~R['f_wat'])
treed = nd.distance_transform_edt(~R['f_tree']); artd = nd.distance_transform_edt(~R['f_art'])
near = {}
for nmx, dd in (('길', pathd), ('물', watd), ('나무', treed), ('인공', artd)):
    near[nmx] = {f'{r}칸안': int((chg & (dd <= r)).sum()) for r in (0, 1, 2, 3)}
res['둘레'] = near
# 인공 칸 0거리 예
zs, xs = np.nonzero(chg & (artd <= 1)); res['인공1칸안_예'] = [[int(x + OX), int(gy[z, x]), int(z + OZ), nm(gk[z, x])] for z, x in list(zip(zs, xs))[:10]]
zs, xs = np.nonzero(chg & (treed <= 1)); res['나무1칸안_예'] = [[int(x + OX), int(gy[z, x]), int(z + OZ)] for z, x in list(zip(zs, xs))[:10]]
zs, xs = np.nonzero(chg & (watd <= 1)); res['물1칸안_예'] = [[int(x + OX), int(gy[z, x]), int(z + OZ)] for z, x in list(zip(zs, xs))[:10]]
# 설치 기록 상자
W_ = Path(os.environ['APPDATA']) / '.minecraft/saves/BearTycoon_W07_건축배치'
_, root = io.parse(gzip.decompress((W_ / 'data/bt_place/command_storage.dat').read_bytes()))
log = root['data'][1]['contents'][1]['s'][1]['log'][1][1]
boxes = []
for e in log:
    bx = e['box'][1]; x1, z1, x2, z2 = (io.gint(bx, k) for k in ('x1', 'z1', 'x2', 'z2'))
    boxes.append((str(e['label'][1]), min(x1, x2), min(z1, z2), max(x1, x2), max(z1, z2)))
res['설치기록_수'] = len(boxes)
inbox = collections.Counter(); exs = []
for lab, x1, z1, x2, z2 in boxes:
    for m in (0, 3, 8):
        a0, a1 = max(0, z1 - m - OZ), min(H, z2 + m + 1 - OZ); b0, b1 = max(0, x1 - m - OX), min(W, x2 + m + 1 - OX)
        if a0 >= a1 or b0 >= b1: continue
        n = int(chg[a0:a1, b0:b1].sum())
        if n: inbox[f'{m}칸 여유'] += n; exs.append([lab, m, n, x1, z1, x2, z2])
res['설치상자_안·옆_바뀐칸'] = dict(inbox); res['설치상자_예'] = exs[:20]
# ---- 바이옴 목록 대조
bl = json.load(open(Z / '바이옴_구역칠_10.json', encoding='utf8'))['칸']
bs = R['bsurf']; bad = []; okb = 0; offgrid = 0; cnt = collections.Counter(); stackmix = 0; stackex = []; below = collections.Counter()
for c in bl:
    if c['x'] % 4 or c['z'] % 4: offgrid += 1
    I, J = (c['z'] - OZ) // 4, (c['x'] - OX) // 4
    s = BN[bs[I, J]].split(':')[-1]
    if s == c['전']: okb += 1
    else: bad.append(dict(c, 지금=s))
    if R['bnother'][I, J] > 0:
        stackmix += 1
        if len(stackex) < 8: stackex.append([c['x'], c['z'], c['전'], BN[R['bother'][I, J]], int(R['bnother'][I, J])])
    below[BN[R['bbelow'][I, J]].split(':')[-1] if R['bbelow'][I, J] >= 0 else '-'] += 1
res['바이옴칸'] = len(bl); res['바이옴_전일치'] = okb; res['바이옴_전불일치'] = len(bad); res['바이옴_불일치예'] = bad[:10]; res['바이옴_4배수아님'] = offgrid
res['바이옴_세로에_다른바이옴있는칸'] = stackmix; res['세로섞임_예(x,z,전,다른것,4x4x4수)'] = stackex
res['바이옴_칠범위바로아래'] = below.most_common(12)
bx_ = [c['x'] for c in bl]; bz_ = [c['z'] for c in bl]
res['바이옴_범위'] = [min(bx_), min(bz_), max(bx_) + 3, max(bz_) + 3]
res['바이옴_리전'] = sorted({f"r.{c['x'] >> 9}.{c['z'] >> 9}" for c in bl})
r64 = [c for c in bl if c['x'] >> 9 == 6]; res['r6_칸수·x범위'] = [len(r64), min([c['x'] for c in r64] or [0]), max([c['x'] for c in r64] or [0]), collections.Counter(c['구역'] for c in r64)]
json.dump(res, open(HERE / 'r2_대조.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1, default=str)
print(json.dumps(res, ensure_ascii=False, default=str)[:6000])
