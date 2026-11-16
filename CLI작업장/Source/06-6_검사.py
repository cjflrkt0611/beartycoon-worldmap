"""06-6 자동 검사 전후 정리(읽기만): QA/06-6_조사.json(전)·06-6_조사_후.json(후) 지표 + 경사 분포(바뀐 열 전·후 vs 같은 지역 안 바뀌지 않은 자연 땅) → QA/06-6_자동검사.json
실행: python -I Source/06-6_검사.py"""
import sys, json
from pathlib import Path
import numpy as np
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
from b66 import slope_hist
ED = WS/'Editing'; QA = WS/'QA'
Jb = json.loads((QA/'06-6_조사.json').read_text(encoding='utf8')); Ja = json.loads((QA/'06-6_조사_후.json').read_text(encoding='utf8'))
A = np.load(ED/'06-6_전판독.npz'); B = np.load(ED/'06-6_후판독.npz'); F = np.load(ED/'06-6_고정잠금.npz'); MOD = np.load(ED/'06-6_적용MOD.npy')
gb = A['g'].astype(np.int32); ga = B['g'].astype(np.int32)
land = (A['fl'] <= A['g']) & (gb > -64)
out = {}
for k, nm in ((1, '툰드라'), (2, '바람'), (3, '로비')):
    m = F['REGION'] == k
    keys = ['곧은절벽24', '곧은절벽16', '같은높이띠비율', '절벽면', '단주기성_평균', '단주기성_04이상타일비율', '꺾임선24', '같은높이윗선16', '도장24', '판9', '원뿔_엄격', '거울창']
    met = {kk: dict(전=Jb['지역'][nm]['지표'][kk], 후=Ja['지역'][nm]['지표'][kk]) for kk in keys}
    lst = {kk: dict(전=Jb['지역'][nm]['목록수'][kk], 후=Ja['지역'][nm]['목록수'][kk]) for kk in Jb['지역'][nm]['목록수']}
    mm = m & MOD
    nat = m & land & ~MOD & ~F['KEEP']
    from scipy import ndimage as nd
    s3 = np.hypot(*np.gradient(nd.gaussian_filter(gb.astype(float), 3.0)))
    sh = dict(바뀐열_전=slope_hist(gb, mm), 바뀐열_후=slope_hist(ga, mm), 둘레자연땅_안바뀜=slope_hist(ga, nat),
              바뀐사면열_전=slope_hist(gb, mm & (s3 >= 0.15)), 바뀐사면열_후=slope_hist(ga, mm & (s3 >= 0.15)), 둘레자연사면_안바뀜_σ3경사015이상=slope_hist(ga, nat & (s3 >= 0.15)))
    out[nm] = dict(지표=met, 목록수=lst, 경사=sh, 바뀐열=int(mm.sum()))
    print(nm, {kk: (v['전'], v['후']) for kk, v in met.items()})
    print('  경사', {kk: v.get('구간비율_0_025_05_1_2_이상') for kk, v in sh.items()})
(QA/'06-6_자동검사.json').write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf8')
