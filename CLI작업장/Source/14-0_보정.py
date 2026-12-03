"""14-0 보정(12/03): 적용 뒤 검사에서 나온 것
 1) 새로 심은 나무(14-0_) 중 수관이 설치 건물 상자 안에 들어간 나무 → 통째 걷음(원기둥 반지름 7 안의 나무 칸 중 백업과 다른 칸 → 백업 블록)
 2) 그래도 상자 안에 남은 나무 칸(분수 나무 자리 빼고) → 백업 블록
 3) 로비 창 떠 있는 잎 지움
실행: python -I CLI작업장/Source/14-0_보정.py [plan|write]"""
import sys, json, gzip, subprocess, collections
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
import b31_io as io, b94_lib as L
MODE = sys.argv[1] if len(sys.argv) > 1 else 'plan'
if MODE == 'write' and 'javaw.exe' in subprocess.run(['tasklist'], capture_output=True, text=True, errors='replace').stdout.lower(): sys.exit('게임이 켜져 있음')
BK = WS/'백업/14-0/정본_조경전/region'
R = np.load(WS/'Editing/14-0/길.npz'); RX0, RZ0 = [int(v) for v in R['origin']]; SZ, SX = R['ROAD'].shape
_, root = io.parse(gzip.decompress((L.AW/'data/bt_place/command_storage.dat').read_bytes()))
BOX = [(e['label'][1], {k: io.gint(e['box'][1], k) for k in ('x1', 'y1', 'z1', 'x2', 'y2', 'z2')}) for e in root['data'][1]['contents'][1]['s'][1]['log'][1][1] if 'box' in e]
FOUNT = [(3095, 3197), (3139, 3197), (3095, 3241), (3139, 3241)]
PLF = WS/'Editing/09-4/샘플나무목록.json'; PL = json.load(open(PLF))
st = collections.Counter(); drop = set()
def inbox(x, y, z):
    for lab, b in BOX:
        if b['x1'] <= x <= b['x2'] and b['z1'] <= z <= b['z2'] and b['y1'] <= y <= b['y2']: return lab
    return None
for tz in range(RZ0, RZ0+SZ, 512):
    for tx in range(RX0, RX0+SX, 512):
        x1, z1 = min(tx+511, RX0+SX-1), min(tz+511, RZ0+SZ-1)
        X0r, Z0r, X1r, Z1r = max(tx-16, RX0), max(tz-16, RZ0), min(x1+16, RX0+SX-1), min(z1+16, RZ0+SZ-1)
        V, (X0, Z0) = L.read_box(X0r, Z0r, X1r, Z1r); B, _ = L.read_box(X0r, Z0r, X1r, Z1r, base=BK); V0 = V.copy()
        N = io.REG.names
        tre = np.array([n.endswith('_leaves') or (n.endswith(('_log', '_wood', '_fence')) and not n.startswith('stripped')) for n in N])
        BM = np.zeros(V.shape, bool)
        for lab, b in BOX:
            if b['x2'] < X0 or b['x1'] > X0+V.shape[2]-1 or b['z2'] < Z0 or b['z1'] > Z0+V.shape[1]-1: continue
            BM[b['y1']+64:b['y2']+65, max(b['z1'], Z0)-Z0:min(b['z2'], Z0+V.shape[1]-1)-Z0+1, max(b['x1'], X0)-X0:min(b['x2'], X0+V.shape[2]-1)-X0+1] = True
        for fx, fz in FOUNT:
            if X0 <= fx < X0+V.shape[2] and Z0 <= fz < Z0+V.shape[1]: BM[:, max(fz-7-Z0, 0):fz+8-Z0, max(fx-7-X0, 0):fx+8-X0] = False
        bad = BM & (V != B) & tre[V]
        # 1) 새 나무 통째 걷기
        for k, p in enumerate(PL):
            if not str(p.get('kind', '')).startswith('14-0_'): continue
            if not (tx <= p['x'] <= x1 and tz <= p['z'] <= z1): continue
            i, kk = p['x'] - X0, p['z'] - Z0
            z0_, z1_, x0_, x1_ = max(0, kk-8), min(V.shape[1], kk+9), max(0, i-8), min(V.shape[2], i+9)
            y0_, y1_ = p['y']+64-4, p['y']+64+p['h']+4
            if not bad[y0_:y1_, z0_:z1_, x0_:x1_].any(): continue
            zz, xx = np.mgrid[z0_:z1_, x0_:x1_]; cyl = (np.hypot(zz-kk, xx-i) <= 8.2)[None]
            sub, subB = V[y0_:y1_, z0_:z1_, x0_:x1_], B[y0_:y1_, z0_:z1_, x0_:x1_]
            m = tre[sub] & (sub != subB) & cyl
            sub[m] = subB[m]; drop.add(k); st['걷은새나무'] += 1; st['걷은새나무칸'] += int(m.sum())
        # 2) 남은 상자 안 나무 칸
        bad = BM & (V != B) & tre[V]
        core = np.zeros(V.shape[1:], bool); core[tz-Z0:z1-Z0+1, tx-X0:x1-X0+1] = True
        bad &= core[None]
        V[bad] = B[bad]; st['상자안_남은나무칸_되돌림'] += int(bad.sum())
        # 3) 떠 있는 잎
        N = io.REG.names
        leaf = np.array([n.endswith('_leaves') for n in N])[V]; lg = np.array([n.endswith(('_log', '_wood', '_fence')) for n in N])[V]
        op = np.array([n in ('air', 'cave_air', 'water', 'short_grass', 'tall_grass', 'fern', 'bush', 'vine', 'glow_lichen') for n in N])[V]
        lab_, n_ = nd.label(leaf, np.ones((3, 3, 3)))
        if n_:
            sup = nd.binary_dilation(lg | (~op & ~leaf), nd.generate_binary_structure(3, 1)) & leaf
            ok = np.zeros(n_+1, bool); ok[np.unique(lab_[sup])] = True
            f_ = leaf & ~ok[lab_] & core[None]
            V[f_] = io.AIR; st['떠있는잎_지움'] += int(f_.sum())
        if MODE == 'write' and (V != V0).any(): L.write_box(V, V0, (X0, Z0), log=lambda *a: None)
        st['바뀐칸'] += int((V != V0).sum())
if MODE == 'write':
    json.dump([p for k, p in enumerate(PL) if k not in drop], open(PLF, 'w'), indent=0)
st['나무목록_후'] = len(PL) - len(drop)
print(dict(st), MODE)
json.dump(dict(st), open(WS/f'QA/14-0/보정_통계{"" if MODE == "write" else "_시험"}.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
