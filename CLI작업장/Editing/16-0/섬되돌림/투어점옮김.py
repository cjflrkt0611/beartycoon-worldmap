"""points16.py 의 점 가운데 12/11 옮긴 섬 자리(마스크 46칸 둘레)에 든 것을 되돌림 변환으로 옮긴다. 인자: 보기|쓰기"""
import sys, re, json, importlib, shutil, numpy as np
from pathlib import Path
from scipy import ndimage as nd
H = Path(__file__).resolve().parent; sys.path.insert(0, str(H.parent/'섬과높이')); P = importlib.import_module('p0_공통')
IS = P.isl_masks(); R = json.load(open(H.parents[2]/'QA/16-0/섬되돌림_기록.json', encoding='utf8'))
M = []
for r in R:
    a = r['되돌린옮기기']; m, x0, z0 = P.placed_mask(IS[r['섬']], a['k'], a['tx'], a['tz'])
    M.append((r['섬'], nd.binary_dilation(m, iterations=46), x0, z0, r['k'], r['tx'], r['tz']))
def which(x, z):
    hit = [t for t in M if 0 <= x-t[2] < t[1].shape[1] and 0 <= z-t[3] < t[1].shape[0] and t[1][z-t[3], x-t[2]]]
    return hit
F = H.parent/'투어/points16.py'; src = F.read_text(encoding='utf8'); out = []; n = 0
row = re.compile(r"^(\s*\('[^']+', '[^']+', )(-?\d+), (-?\d+), (-?\d+), (None|-?\d+), (.*)$")
for ln in src.split('\n'):
    m = row.match(ln)
    if m:
        x, z = int(m[2]), int(m[4]); h = which(x, z)
        if len(h) > 1: print('겹침', [t[0] for t in h], ln[:90])
        if h:
            nm, _, _, _, k, tx, tz = h[0]; X, Z = P.fwd(k, tx, tz, x, z); X, Z = int(X), int(Z)
            yaw = m[5] if m[5] == 'None' else str((int(m[5])+90*k+180) % 360-180)
            rest = m[6]
            def lk(mm):
                a, b = int(mm[1]), int(mm[2]); hh = which(a, b)
                if not hh: return mm[0]
                A, B = P.fwd(*hh[0][4:], a, b); return f'look={int(A)},{int(B)}'
            rest = re.sub(r'look=(-?\d+),(-?\d+)', lk, rest)
            new = f'{m[1]}{X}, {m[3]}, {Z}, {yaw}, {rest}'; print(nm, ln.strip()[:60], '→', X, Z, yaw); ln = new; n += 1
    out.append(ln)
print('옮긴 점', n)
if sys.argv[1:] == ['쓰기']:
    bk = H.parents[2]/'백업/16-0/points16_섬되돌림전.py'
    if not bk.exists(): shutil.copy2(F, bk)
    F.write_bytes('\n'.join(out).encode('utf8')) if b'\r\n' not in F.read_bytes() else F.write_bytes('\r\n'.join(o.rstrip('\r') for o in out).encode('utf8'))
