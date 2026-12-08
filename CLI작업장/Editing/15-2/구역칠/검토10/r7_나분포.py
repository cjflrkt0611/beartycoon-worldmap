"""나: 거친 흙·이끼 깔개가 성문·영묘·거상·그루터기 둘레에 모였는지, 깔개 무리 크기(읽기만) → r7_나분포.json"""
import json, sys
sys.dont_write_bytecode = True
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
HERE = Path(__file__).parent
R = np.load(HERE.parent / '검토' / 'r1_판독.npz'); OX, OZ = [int(v) for v in R['origin']]
E = np.load(HERE / 'r3_뒤.npz'); G1, U1, ZP = E['G1'], E['U1'], E['ZP']
KEYS = [str(k) for k in R['keys']]; NMA = np.array([k.split('[')[0].split(':')[-1] for k in KEYS]); G0 = NMA[R['gk']]; U0 = NMA[R['u1']]
H, W = G1.shape; zz, xx = np.mgrid[0:H, 0:W]
LM = {'성문': (2401, 2557), '영묘': (2134, 2722), '거상': (1421, 2633), '그루터기': (1848, 2348)}
d = np.min([np.hypot(xx + OX - x, zz + OZ - z) for x, z in LM.values()], 0)
m = (ZP == '나') & (G0 == 'grass_block') & ~R['f_wat']
cd = (G1 == 'coarse_dirt') & (G0 != 'coarse_dirt'); pm = (U1 == 'pale_moss_carpet')
res = {'나_거친흙비율_랜드마크거리별': {}, '나_이끼비율_랜드마크거리별': {}}
for a, b in ((0, 60), (60, 150), (150, 300), (300, 9999)):
    s = m & (d >= a) & (d < b)
    res['나_거친흙비율_랜드마크거리별'][f'{a}-{b}'] = [round(float(cd[s].mean()), 3), int(s.sum())]
    res['나_이끼비율_랜드마크거리별'][f'{a}-{b}'] = round(float(pm[s].mean()), 3)
lab, n = nd.label(pm & (ZP == '나'), structure=np.ones((3, 3))); sz = np.bincount(lab.ravel())[1:]
res['이끼깔개_무리'] = dict(수=int(n), 크기_중앙=int(np.median(sz)), 크기_90=int(np.percentile(sz, 90)), 최대=int(sz.max()), 낱칸1to3=int((sz <= 3).sum()))
# 가 마른 풀 무리
dg = np.isin(U1, ['short_dry_grass', 'tall_dry_grass']) & (ZP == '가')
lab, n = nd.label(dg, structure=np.ones((3, 3))); sz = np.bincount(lab.ravel())[1:]
res['가_마른풀_무리'] = dict(수=int(n), 크기_중앙=int(np.median(sz)), 최대=int(sz.max()), 낱칸1to3=int((sz <= 3).sum()))
fl = np.isin(U1, ['dandelion', 'poppy', 'cornflower', 'orange_tulip', 'red_tulip', 'wildflowers']) & (U1 != U0)
lab, n = nd.label(fl, structure=np.ones((3, 3))); sz = np.bincount(lab.ravel())[1:]
res['다_새꽃_무리'] = dict(수=int(n), 크기_중앙=int(np.median(sz)), 최대=int(sz.max()), 낱칸1to3=int((sz <= 3).sum()), 꽃칸=int(fl.sum()), 다넓이=int((ZP == '다').sum()),
                      다_꽃전체비율_후=round(float(np.isin(U1[ZP == '다'], ['dandelion', 'poppy', 'cornflower', 'orange_tulip', 'red_tulip', 'wildflowers', 'oxeye_daisy', 'azure_bluet', 'allium']).mean()), 3),
                      다_꽃전체비율_전=round(float(np.isin(U0[ZP == '다'], ['dandelion', 'poppy', 'cornflower', 'orange_tulip', 'red_tulip', 'wildflowers', 'oxeye_daisy', 'azure_bluet', 'allium']).mean()), 3))
json.dump(res, open(HERE / 'r7_나분포.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
print(json.dumps(res, ensure_ascii=False))
