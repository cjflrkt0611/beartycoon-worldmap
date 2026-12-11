"""16-0 마을길 자기 검사(읽기만). python -I -X utf8 q1_검사.py <마을>
곧은 구간(30칸 창에서 현에서 벗어난 최대 거리 < 1.2칸), 같은 폭 띠, 2단 턱 자리, 지킬 곳 겹침, 가운데 들 소재 18곳 이음 여부, 자작 블록 0"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from scipy import ndimage as nd
import mg_lib as M
from cfg import CFG
VIL = sys.argv[1]; HERE = M.HERE
J = json.load(open(HERE/f'노선_{VIL}.json', encoding='utf8'))
S = np.load(HERE/f'설계2d_{VIL}.npz'); X0, Z0 = [int(v) for v in S['origin']]
BRm = np.load(HERE/f'노선_{VIL}.npz')['BR']
E = np.load(HERE/f'바꿀칸_{VIL}.npz'); KT = [str(k) for k in E['KT']]; A = E['E']
out = {}
# 곧은 구간
worst = []
for r in J['노선']:
    P = np.array(r.get('칸', []), float)
    if len(P) < 30: continue
    run = 0; best = 0
    for i in range(0, len(P)-30, 3):
        a, b = P[i], P[i+30]; v = b-a; L = np.hypot(*v)
        if L < 20: run = 0; continue
        if BRm[(P[i:i+31, 1]-Z0).astype(int), (P[i:i+31, 0]-X0).astype(int)].any(): run = 0; continue   # 다리 위(손대지 않음)는 뺌
        w_ = P[i:i+31]-a; dev = np.abs(v[0]*w_[:, 1]-v[1]*w_[:, 0])/L
        if dev.max() < 1.2: run += 3; best = max(best, run+30)
        else: run = 0
    if best: worst.append((r['이름'], best, r['시작']))
worst.sort(key=lambda t: -t[1])
out['곧은구간'] = worst[:8]
# 2단 턱 자리
STP = np.load(HERE/f'판독_{VIL}.npz')['STEP'].astype(bool) & S['OLDK']
H = S['H'].astype(np.float32)+0.5*(S['SLAB'] | STP); R_ = S['ROAD']; bad = []
for dz, dx in ((1, 0), (0, 1)):
    a = R_ & np.roll(R_, (-dz, -dx), (0, 1)); d_ = np.abs(H-np.roll(H, (-dz, -dx), (0, 1)))
    zz, xx = np.nonzero(a & (d_ > 1.01)); bad += [(int(x+X0), int(z+Z0), float(d_[z, x]), '옛 길' if S['OLDK'][z, x] else '새 길') for z, x in zip(zz, xx)]
out['한칸넘는턱'] = bad[:12]
# 지킬 곳(엘프 폭포) 안 바뀐 칸
xs, zs = A[:, 0], A[:, 2]
out['엘프폭포안'] = int(((xs >= 1271) & (xs <= 1350) & (zs >= 2791) & (zs <= 2854)).sum())
# 가운데 들 소재 18곳(15-0 설치): 설치 기록 이름으로 찾음
recs = M.records(); near = []
for r in recs:
    if '소재' in r['이름'] or r['코드'].startswith('mat'):
        m = (xs >= r['x0']-3) & (xs <= r['x1']+3) & (zs >= r['z0']-3) & (zs <= r['z1']+3)
        if m.any(): near.append((r['i'], r['이름'], int(m.sum())))
out['소재자리근처'] = near
out['자작'] = int(sum(1 for i in set(A[:, 4].tolist()) if 'birch' in KT[i]))
out['후블록'] = {}
for i in A[:, 4]: out['후블록'][KT[i]] = out['후블록'].get(KT[i], 0)+1
out['전블록상위'] = {}
for i in A[:, 3]: out['전블록상위'][KT[i]] = out['전블록상위'].get(KT[i], 0)+1
out['전블록상위'] = dict(sorted(out['전블록상위'].items(), key=lambda t: -t[1])[:12])
json.dump(out, open(HERE/f'검사_{VIL}.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
print(json.dumps(out, ensure_ascii=False))
