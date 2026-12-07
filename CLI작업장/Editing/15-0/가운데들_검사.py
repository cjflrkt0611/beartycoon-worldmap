"""15-0 가운데 들 설치 뒤 정본 다시 읽기 검사(읽기만). QA/15-0/가운데들설치.json 의 자리마다:
설계도 일치(설계도 블록 칸이 그대로 있는 비율), 상자, 물샘 위험(바뀐 칸 근처 공기와 맞닿은 물·용암), 공기 위에 걸린 모래·자갈, 땅에 이어지지 않은 뜬 덩어리(바뀐 칸 안)."""
import sys, json, importlib.util
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
WS = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(WS/'Source'))
spec = importlib.util.spec_from_file_location('inst', WS/'Source/15-0_가운데들설치.py')
import b31_io as io, b94_lib as L
sys.argv = ['x', 'none', '__nothing__']; inst = importlib.util.module_from_spec(spec); spec.loader.exec_module(inst)   # 함수·표만 씀(자리 없음)
R = json.load(open(WS/'QA/15-0/가운데들설치.json', encoding='utf8'))
import shutil, tempfile
BK0 = WS/'백업/15-0/가운데들_전/region'; BK = Path(tempfile.mkdtemp(dir=WS/'Editing/15-0'))     # 백업 + 안 바뀐 리전은 지금 정본
def ensure(x0, z0, x1, z1):
    for rx in range(x0 >> 9, (x1 >> 9) + 1):
        for rz in range(z0 >> 9, (z1 >> 9) + 1):
            f = f'r.{rx}.{rz}.mca'
            if not (BK/f).exists(): shutil.copy2(BK0/f if (BK0/f).exists() else L.AR/f, BK/f)
out = []
for rec in R['자리']:
    key = rec['자리'].rsplit('_', 1)[0] if rec['자리'][-1].isdigit() else rec['자리']
    cells = inst.design(key, rec['돌림']); cx, cz = rec['x'], rec['z']; foot = rec['발Y'] + 64
    xs = [c[0] for c in cells]; zs = [c[2] for c in cells]
    x0, x1, z0, z1 = cx + min(xs) - 14, cx + max(xs) + 14, cz + min(zs) - 14, cz + max(zs) + 14
    ensure(x0, z0, x1, z1); V, (X0, Z0) = L.read_box(x0, z0, x1, z1); B, _ = L.read_box(x0, z0, x1, z1, base=BK)
    T = inst.tables(); ox, oz = cx - X0, cz - Z0
    ok = tot = 0
    for (dx, dy, dz, n, v) in cells:
        if n in ('air', 'cave_air'): continue
        tot += 1; ok += V[foot + dy, oz + dz, ox + dx] == v
    chest = sum(1 for (dx, dy, dz, n, v) in cells if n == 'chest' and T['nm'][V[foot + dy, oz + dz, ox + dx]] == 'chest')
    D = V != B; zone = nd.binary_dilation(D, iterations=2)
    air = T['air'][V]; wet = T['wet'][V]
    sideair = np.zeros_like(air)                                                   # 물 칸의 옆·아래가 공기 = 샐 자리
    for a_, s_ in ((1, 1), (1, -1), (2, 1), (2, -1)): sideair |= np.roll(air, s_, a_)
    sideair[1:] |= air[:-1]
    leak = int((wet & sideair & zone).sum())
    leak2 = 0
    fall = int((T['fall'][V] & np.vstack([np.zeros((1,) + air.shape[1:], bool), air[:-1]]) & zone).sum())
    solid = ~(air | T['wet'][V])
    lab, nl = nd.label(solid & zone, structure=np.ones((3, 3, 3)))
    ground = nd.binary_dilation(~zone, structure=np.ones((3, 3, 3))) | (np.arange(384)[:, None, None] < 60)
    keep = np.unique(lab[ground & (lab > 0)])
    fl = np.isin(lab, keep, invert=True) & (lab > 0) & D
    fz, fy_, fx = np.nonzero(fl.transpose(1, 0, 2).transpose(1, 0, 2)) if False else np.nonzero(fl)
    flist = [(int(X0 + c), int(a - 64), int(Z0 + b), T['nm'][V[a, b, c]]) for a, b, c in zip(*np.nonzero(fl))][:8]
    wl = [(int(X0 + c), int(a - 64), int(Z0 + b)) for a, b, c in zip(*np.nonzero(wet & sideair & zone))][:4]
    r = dict(자리=rec['자리'], 설계도일치=round(ok / max(tot, 1), 4), 상자=chest, 물샐자리=leak, 걸린모래=fall, 뜬칸=int(fl.sum()), 뜬것=flist, 샐곳=wl, 확인tp=rec['확인tp'])
    out.append(r); print(json.dumps(r, ensure_ascii=False), flush=True)
shutil.rmtree(BK)
json.dump(out, open(WS/'QA/15-0/가운데들_검사.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
