# 안4 확정 계산(사용자 12/11 선택): 경계·해안 그대로, 깎기 0. 멜레멜레 ≈(257,3920), 아칼라 ≈(306,4548) 둘레에서
# 본토 받침과 몸통 사이 ≥64, 두 섬 몸통 사이 110–160, 몸통 최소 x ≥ 24(맵 안), 회전 0–3 중 본토 해안에 가장 잘 붙는 자리를 고른다. → 안4_확정.json
import sys, json, numpy as np
from pathlib import Path
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE))
src = (HERE/'p1_서쪽배치계산.py').read_text(encoding='utf8').split('out = dict(GAP=GAP')[0]
ns = {'__file__': str(HERE/'p1_서쪽배치계산.py'), '__name__': 'p1x'}; exec(compile(src, 'p1', 'exec'), ns)
P = ns['P']; IS = ns['IS']; evaluate = ns['evaluate']; best_x_nocarve = ns['best_x_nocarve']
XMIN = 24
def ok(r): return r is not None and r['최소x'] >= XMIN and r['깎을받침칸'] == 0 and r['본토까지'] >= 64
# 멜레멜레: 중심 z 3820–4020 에서 본토 쪽으로 붙인 자리(가장 동쪽 x), 엘프마을에 가까운(북쪽) 것 우선
cM = []
for k in range(4):
    for cz in range(3800, 4041, 10):
        r = best_x_nocarve('멜레멜레', k, cz)
        if ok(r): cM.append(r)
print('멜레멜레 후보', len(cM))
M = sorted(cM, key=lambda r: (r['cz'], -r['cx']))[0]
cA = []
for k in range(4):
    for cz in range(M['z범위'][1]+200, 4801, 10):
        r = best_x_nocarve('아칼라', k, cz)
        if ok(r):
            g = r['z범위'][0]-M['z범위'][1]
            if 110 <= g <= 160: cA.append((abs(r['cz']-4548), r))
print('아칼라 후보', len(cA))
A = sorted(cA, key=lambda t: (t[1]['z범위'][0]-M['z범위'][1], t[0]))[0][1] if cA else None
def mv(name, r):
    cx, cz = P.center(IS[name]); return dict(섬=name, dx=int(round(r['cx']-cx)), dz=int(round(r['cz']-cz)), 회전=r['k']*90, k=r['k'], 중심=[r['cx'], r['cz']],
                                          x범위=r['x범위'], z범위=r['z범위'], 본토까지=r['본토까지'], 맵밖칸=r['맵밖칸'], 깎을받침칸=r['깎을받침칸'])
out = dict(멜레멜레=mv('멜레멜레', M), 아칼라=mv('아칼라', A), 두섬사이_z=A['z범위'][0]-M['z범위'][1])
json.dump(out, open(HERE/'안4_확정.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
print(json.dumps(out, ensure_ascii=False))
