r"""3·4호 판독(정본 읽기만): 정본 리전 → <N>/기준월드 복사 → <N>/판독.npz(V, X0, Z0), names.json. python -I -X utf8 판독34.py"""
import sys, json, shutil, subprocess, os
import numpy as np
from pathlib import Path
HERE = Path(__file__).resolve().parent; WS = HERE.parents[2]
sys.path.insert(0, str(WS / 'Source'))
import b31_io as io, b94_lib as L
if b'javaw.exe' in subprocess.run(['tasklist', '/FI', 'IMAGENAME eq javaw.exe', '/NH'], capture_output=True).stdout.lower(): sys.exit('게임 켜짐')
SAVE = Path(os.path.expandvars(r'%APPDATA%\.minecraft\saves\BearTycoon_W07_건축배치\dimensions\minecraft\overworld'))
J = {'3': (['7.1'], (3744, 680, 3847, 783)), '4': (['3.8'], (1776, 4344, 1871, 4431))}
for n, (regs, box) in J.items():
    for s in ('region', 'entities'):
        R = HERE / n / '기준월드' / s; R.mkdir(parents=True, exist_ok=True)
        for r in regs:
            if (SAVE / s / f'r.{r}.mca').exists(): shutil.copyfile(SAVE / s / f'r.{r}.mca', R / f'r.{r}.mca')
    V, (X0, Z0) = L.read_box(*box, base=HERE / n / '기준월드/region')
    np.savez_compressed(HERE / n / '판독.npz', V=V, X0=X0, Z0=Z0)
    json.dump([str(k) for k in io.REG.keys], open(HERE / n / 'names.json', 'w', encoding='utf8'))
    print(n, X0, Z0, V.shape)
