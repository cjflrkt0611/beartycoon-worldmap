"""15-0 평야 옛 성터(13차, 12/02 정본 배치) 걷기 — 12/07 사용자 "이전에 설치했던 옛 성 터도 제거".
방법: 성터 배치 전 백업(백업/13-2/정본_성터전/r.6.4.mca)과 지금 정본이 다른 열 가운데 성터 덩어리(x3081–3379, z2133–2454)만 백업 값으로 되돌린다.
 그 서쪽 r.6.4 가장자리 덩어리(x3072–3153, 옛 9차 성터 자갈 정리 13-2b)는 성터가 아니므로 그대로.
실행: python -I CLI작업장/Source/15-0_성터걷기.py plan|write → QA/15-0/성터걷기.json, 백업 백업/15-0/성터_전"""
import sys, json, shutil, subprocess
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
import b31_io as io, b94_lib as L
MODE = sys.argv[1] if len(sys.argv) > 1 else 'plan'
if MODE == 'write' and 'javaw.exe' in subprocess.run(['tasklist'], capture_output=True, text=True, errors='replace').stdout.lower(): sys.exit('게임이 켜져 있음')
BK = WS/'백업/13-2/정본_성터전'
V, (X0, Z0) = L.read_box(3072, 2048, 3583, 2559); V0 = V.copy(); B, _ = L.read_box(3072, 2048, 3583, 2559, base=BK)
D = (V != B).any(0)
lab, n = nd.label(nd.binary_dilation(D, iterations=4))
keep = None
for k, s in enumerate(nd.find_objects(lab)):
    if s[1].start + X0 > 3075 and (lab[s] == k + 1).sum() > 5000: keep = k + 1
M = (lab == keep) & D
zi, xi = np.nonzero(M)
V[:, M] = B[:, M]
N = io.REG.names
art = np.array([any(w in n for w in ('brick', 'cobble', 'planks', 'stairs', 'slab', 'lantern', 'fence', 'wall')) for n in N])
st = dict(되돌린_열=int(M.sum()), 범위=[int(xi.min() + X0), int(xi.max() + X0), int(zi.min() + Z0), int(zi.max() + Z0)], 바뀐칸=int((V != V0).sum()),
          남은_석재_성터범위=int(art[V][124:, zi.min():zi.max() + 1, xi.min():xi.max() + 1].sum()), 물칸_전=int((np.array([n == 'water' for n in N])[V0]).sum()),
          물칸_후=int((np.array([n == 'water' for n in N])[V]).sum()))
print(json.dumps(st, ensure_ascii=False))
json.dump(st, open(WS/'QA/15-0/성터걷기.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
if MODE == 'write':
    bk = WS/'백업/15-0/성터_전/region'; bk.mkdir(parents=True, exist_ok=True)
    if not (bk/'r.6.4.mca').exists(): shutil.copy2(L.AR/'r.6.4.mca', bk/'r.6.4.mca')
    L.write_box(V, V0, (X0, Z0), log=lambda *a: None); print('씀 r.6.4')
