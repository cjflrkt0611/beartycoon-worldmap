"""15-0 가운데 들 설치 보정 3(12/07): 기계 9곳 몸통 속 바닥(설계도가 바닥 3칸을 파 두고 깔지 않아 상자가 떠 있던 것) → 맨 위 광택 심층암, 아래 심층암.
그리고 자리마다 바뀐 칸 둘레에서 공기 위에 걸린 모래·자갈 → 사암·돌. 실행: python -I -X utf8 CLI작업장/Source/15-0_가운데들보정3.py plan|write"""
import sys, json, subprocess, math, importlib.util
from pathlib import Path
import numpy as np
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
import b31_io as io, b94_lib as L
MODE = sys.argv[1] if len(sys.argv) > 1 else 'plan'
if MODE == 'write' and 'javaw.exe' in subprocess.run(['tasklist'], capture_output=True, text=True, errors='replace').stdout.lower(): sys.exit('게임이 켜져 있음')
R = json.load(open(WS/'QA/15-0/가운데들설치.json', encoding='utf8'))
PD = io.REG.get('polished_deepslate'); DS = io.REG.get('deepslate'); SST = io.REG.get('sandstone'); RSST = io.REG.get('red_sandstone'); ST = io.REG.get('stone')
out = []
for rec in R['자리']:
    tag = rec['자리']
    if not tag.startswith('cen_machine'): continue
    cx, cz = rec['x'], rec['z']; foot = rec['발Y'] + 64
    V, (X0, Z0) = L.read_box(cx - 30, cz - 30, cx + 30, cz + 30); V0 = V.copy()
    nm = [n.split('[')[0].replace('minecraft:', '') for n in io.REG.names]; air = np.array([n in ('air', 'cave_air') for n in nm])
    ox, oz = cx - X0, cz - Z0; fl = 0
    for dx in range(-9, 10):
        for dz in range(-9, 10):
            for dy in (-3, -2, -1):
                if math.hypot(dx, (dy - 2) * 1.25, dz) <= 8 and air[V[foot + dy, oz + dz, ox + dx]]:
                    V[foot + dy, oz + dz, ox + dx] = PD if dy == -1 else DS; fl += 1
    fall = np.array([n in ('sand', 'red_sand', 'gravel', 'suspicious_sand', 'suspicious_gravel') for n in nm])
    D = (V != V0) | (V0 != V0)  # 자리
    fm = fall[V].copy(); fm[1:] &= air[V][:-1]; fm[0] = False
    fs = 0
    for y, i, j in zip(*np.nonzero(fm)):
        n = nm[V[y, i, j]]; V[y, i, j] = RSST if n == 'red_sand' else (SST if 'sand' in n else ST); fs += 1
    r = dict(자리=tag, 바닥칸=fl, 모래받침=fs); out.append(r); print(json.dumps(r, ensure_ascii=False), flush=True)
    if MODE == 'write': L.write_box(V, V0, (X0, Z0), log=lambda *a: None)
json.dump(out, open(WS/f"QA/15-0/가운데들보정3{'' if MODE == 'write' else '_시험'}.json", 'w', encoding='utf8'), ensure_ascii=False, indent=1)
