"""14-0 검사(읽기만): 저장한 정본을 백업(정본_조경전)과 비교.
건물 상자 안 변경(분수 나무 칸·t367 겹침 따로 셈), 물·용암 변경, 계단밭·오두막 변경, 떠 있는 잎, 자작, 길 높이 턱(이웃 길 칸 높이 차 2↑), 스폰, 나무 수.
실행: python -I CLI작업장/Source/14-0_검사.py → QA/14-0/검사.json"""
import sys, json, gzip, struct, collections
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
import b31_io as io, b94_lib as L
BK = WS/'백업/14-0'/(sys.argv[1] if len(sys.argv) > 1 else '정본_조경전')/'region'
R = np.load(WS/'Editing/14-0/길.npz'); RX0, RZ0 = [int(v) for v in R['origin']]; ROAD, RH = R['ROAD'], R['RH']; SZ, SX = ROAD.shape
_, root = io.parse(gzip.decompress((L.AW/'data/bt_place/command_storage.dat').read_bytes()))
BOX = []
for e in root['data'][1]['contents'][1]['s'][1]['log'][1][1]:
    if 'box' in e: BOX.append((e['label'][1], {k: io.gint(e['box'][1], k) for k in ('x1', 'y1', 'z1', 'x2', 'y2', 'z2')}))
st = collections.Counter(); boxch = collections.Counter()
FOUNT = [(3095, 3197), (3139, 3197), (3095, 3241), (3139, 3241)]
for tz in range(RZ0, RZ0+SZ, 512):
    for tx in range(RX0, RX0+SX, 512):
        x1, z1 = min(tx+511, RX0+SX-1), min(tz+511, RZ0+SZ-1)
        V, (X0, Z0) = L.read_box(tx, tz, x1, z1); B, _ = L.read_box(tx, tz, x1, z1, base=BK); N = io.REG.names
        D = V != B
        fl = np.array([n in ('water', 'lava') for n in N])
        st['물용암_바뀐칸'] += int((fl[V] != fl[B]).sum())
        st['자작블록'] += int(np.array([n.startswith('birch_') and n.endswith(('_log', '_leaves', '_wood')) for n in N])[V].sum())
        for lab, b in BOX:
            if b['x2'] < X0 or b['x1'] > X0+V.shape[2]-1 or b['z2'] < Z0 or b['z1'] > Z0+V.shape[1]-1: continue
            sl = (slice(b['y1']+64, b['y2']+65), slice(max(b['z1'], Z0)-Z0, min(b['z2'], Z0+V.shape[1]-1)-Z0+1), slice(max(b['x1'], X0)-X0, min(b['x2'], X0+V.shape[2]-1)-X0+1))
            d = D[sl]
            if not d.any(): continue
            ys, zs, xs = np.nonzero(d)
            for y, z, x in zip(ys, zs, xs):
                wx, wz = x + sl[2].start + X0, z + sl[1].start + Z0
                nb, nv = N[B[sl][y, z, x]], N[V[sl][y, z, x]]
                tree_like = lambda n: n.endswith(('_leaves', '_log', '_wood')) or n in ('air', 'pink_wool', 'pink_terracotta', 'pink_stained_glass', 'white_terracotta', 'green_terracotta', 'glowstone')
                if lab == '광장 분수' and any(abs(wx-fx) <= 7 and abs(wz-fz) <= 7 for fx, fz in FOUNT) and tree_like(nb) and tree_like(nv): boxch['분수 나무 칸(허용)'] += 1
                elif tree_like(nv) and tree_like(nb): boxch[f'{lab}: 나무 칸(t367 등)'] += 1
                else: boxch[f'{lab}: {nb}→{nv}'] += 1
        # 계단밭(x 3220–3458, z 2769–2994)·오두막(3207–3228, 2990–3012)
        for nm, (ax, az, bx, bz) in (('계단밭', (3220, 2769, 3458, 2994)), ('오두막', (3207, 2990, 3228, 3012))):
            a1, a2 = max(ax, X0)-X0, min(bx, X0+V.shape[2]-1)-X0; c1, c2 = max(az, Z0)-Z0, min(bz, Z0+V.shape[1]-1)-Z0
            if a1 <= a2 and c1 <= c2: st[f'{nm}_바뀐칸'] += int(D[:, c1:c2+1, a1:a2+1].sum())
        leaf = np.array([n.endswith('_leaves') for n in N])[V]; lg = np.array([n.endswith(('_log', '_wood', '_fence')) for n in N])[V]
        op = np.array([n in ('air', 'cave_air', 'water', 'short_grass', 'tall_grass', 'fern', 'bush', 'vine', 'glow_lichen') for n in N])[V]
        lab_, n_ = nd.label(leaf, np.ones((3, 3, 3)))
        if n_:
            sup = nd.binary_dilation(lg | (~op & ~leaf), nd.generate_binary_structure(3, 1)) & leaf
            ok = np.zeros(n_+1, bool); ok[np.unique(lab_[sup])] = True
            f_ = leaf & ~ok[lab_]; f_[:, :2] = f_[:, -2:] = False; f_[:, :, :2] = f_[:, :, -2:] = False
            st['떠있는잎'] += int(f_.sum())
        del V, B
# 길 턱: 이웃 길 칸 높이 차 2 이상
dz = np.abs(np.diff(RH, axis=0)) * (ROAD[1:] & ROAD[:-1]); dx = np.abs(np.diff(RH, axis=1)) * (ROAD[:, 1:] & ROAD[:, :-1])
st['길_높이차2이상_이웃쌍'] = int((dz >= 2).sum() + (dx >= 2).sum())
lab, n = nd.label(ROAD, np.ones((3, 3))); st['길_덩어리수'] = int(n)
_, lv = io.parse(gzip.decompress((L.AW/'level.dat').read_bytes()))
sp = lv['Data'][1]['spawn'][1]; st['스폰'] = list(struct.unpack('>3i', sp['pos'][1])); st['스폰_yaw'] = struct.unpack('>f', sp['yaw'][1])[0]
st['나무목록_수'] = len(json.load(open(WS/'Editing/09-4/샘플나무목록.json')))
out = dict(통계=dict(st), 건물상자_변경=dict(boxch))
json.dump(out, open(WS/f'QA/14-0/검사_{BK.parent.name}.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
print(json.dumps(out, ensure_ascii=False)[:2500])
