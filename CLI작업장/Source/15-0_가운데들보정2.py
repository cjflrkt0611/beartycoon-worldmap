"""15-0 가운데 들 설치 보정 2(12/07): 땅 고르기로 한 칸 높아진 흙이 설계도의 빈칸(구멍 입구·계단 입구·입·속 방)을 덮은 곳을 걷음.
설계도에서 'air'·'cave_air'인 칸(설계도 공기 칸은 만들 때 빠지므로 구멍 위·묻은 기계 몸통 속도 따로)인데 지금 자연 블록(흙·돌·잔디·풀·잎)이 있으면 그 칸을 설계도대로 비운다. 설계도 블록 칸은 건드리지 않음.
실행: python -I -X utf8 CLI작업장/Source/15-0_가운데들보정2.py plan|write"""
import sys, json, subprocess, importlib.util
from pathlib import Path
import numpy as np
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
import b31_io as io, b94_lib as L
MODE = sys.argv[1] if len(sys.argv) > 1 else 'plan'
if MODE == 'write' and 'javaw.exe' in subprocess.run(['tasklist'], capture_output=True, text=True, errors='replace').stdout.lower(): sys.exit('게임이 켜져 있음')
spec = importlib.util.spec_from_file_location('inst', WS/'Source/15-0_가운데들설치.py')
argv = sys.argv; sys.argv = ['x', 'none', '__nothing__']; inst = importlib.util.module_from_spec(spec); spec.loader.exec_module(inst); sys.argv = argv
R = json.load(open(WS/'QA/15-0/가운데들설치.json', encoding='utf8'))
out = []
for rec in R['자리']:
    tag = rec['자리']; key = tag.rsplit('_', 1)[0] if tag[-1].isdigit() else tag
    cells = inst.design(key, rec['돌림']); cx, cz = rec['x'], rec['z']; foot = rec['발Y'] + 64
    xs = [c[0] for c in cells]; zs = [c[2] for c in cells]
    V, (X0, Z0) = L.read_box(cx + min(xs) - 2, cz + min(zs) - 2, cx + max(xs) + 2, cz + max(zs) + 2); V0 = V.copy()
    T = inst.tables(); soft = T['nat'] | T['thin'] | T['leaf']
    ox, oz = cx - X0, cz - Z0; n_ = 0
    for (dx, dy, dz, n, v) in cells:
        if n not in ('air', 'cave_air'): continue
        y, i, j = foot + dy, oz + dz, ox + dx
        if soft[V[y, i, j]]: V[y, i, j] = v; n_ += 1
    # 이렇게 열린 구멍 위(설계도 밖) 같은 열에 덮인 흙 한 겹도: 설계도 cave_air가 땅 윗면(dy=-1)인 열의 발 높이~+3
    ca_top = {(dx, dz) for (dx, dy, dz, n, v) in cells if n == 'cave_air' and dy == -1}
    des = {(dx, dy, dz) for (dx, dy, dz, n, v) in cells}
    m_ = 0
    for (dx, dz) in ca_top:
        for dy in range(0, 4 + int(rec.get('묻힘', 0))):
            if (dx, dy, dz) in des: continue
            y, i, j = foot + dy, oz + dz, ox + dx
            if soft[V[y, i, j]]: V[y, i, j] = io.AIR; m_ += 1
    if key == 'cen_machine':                                                              # 묻은 기계 몸통 속(껍데기 안쪽 = 설계도 d <= 12-1.7) 흙 비움
        import math
        for dx in range(-11, 12):
            for dz in range(-11, 12):
                for dy in range(0, 15):
                    if math.hypot(dx, (dy - 2) * 1.25, dz) <= 12 - 1.7 and (dx, dy, dz) not in des:
                        y, i, j = foot + dy, oz + dz, ox + dx
                        if soft[V[y, i, j]]: V[y, i, j] = inst.CAVE; m_ += 1
    r = dict(자리=tag, 설계도빈칸_비움=n_, 입구위_덮개걷음=m_); out.append(r); print(json.dumps(r, ensure_ascii=False), flush=True)
    if MODE == 'write' and (V != V0).any(): L.write_box(V, V0, (X0, Z0), log=lambda *a: None)
json.dump(out, open(WS/f"QA/15-0/가운데들보정2{'' if MODE == 'write' else '_시험'}.json", 'w', encoding='utf8'), ensure_ascii=False, indent=1)
