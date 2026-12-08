"""재검토-5: 바뀐 열 윗면에서 돌·안산암·응회암·거친흙·자갈이 칸마다 바뀌는 격자 무늬인지.
같은 무리(돌 계열 또는 흙 계열) 안에서 가로·세로 이웃 칸 재질이 다른 비율(1이면 완전 격자), 그리고 x·z 홀짝/4칸 주기와 재질의 관련도."""
import json, collections
from pathlib import Path
import numpy as np
OUT = Path(__file__).parent
d = np.load(OUT/'d8_지면.npz'); ox, oz = d['origin']
k = json.load(open(OUT/'d8_keys_후.json', encoding='utf8')); n = np.array([s.split('[')[0].split(':')[1] for s in k])
T = n[d['TOP_후']]; G0 = d['G_전'].astype(int); G1 = d['G_후'].astype(int)
Zn, Xn = T.shape; zz, xx = np.mgrid[oz:oz+Zn, ox:ox+Xn]
ch = (G1 != G0)
res = {}
for nm, S in {'돌계열': ('stone', 'andesite', 'tuff'), '거친흙·잔디': ('coarse_dirt', 'grass_block'), '거친흙·자갈': ('coarse_dirt', 'gravel')}.items():
    inS = np.isin(T, S) & ch
    diff = []; 
    for a, b in (((slice(None), slice(1, None)), (slice(None), slice(None, -1))), ((slice(1, None), slice(None)), (slice(None, -1), slice(None)))):
        m = inS[a] & inS[b]; diff.append(((T[a] != T[b]) & m).sum() / max(m.sum(), 1))
    # 주기: (x - z) mod 4 별 재질 분포
    per = {}
    for s in S:
        mm = inS & (T == s); per[s] = [int(((xx-zz) % 4 == r)[mm].sum()) for r in range(4)] + ['xz홀짝:'] + [int(((xx+zz) % 2 == r)[mm].sum()) for r in range(2)]
    res[nm] = dict(칸=int(inS.sum()), 이웃다른비율_가로=round(float(diff[0]), 3), 이웃다른비율_세로=round(float(diff[1]), 3), 주기분포=per)
print(json.dumps(res, ensure_ascii=False, indent=1))
json.dump(res, open(OUT/'r5_격자.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
