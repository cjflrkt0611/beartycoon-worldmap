"""05-0A 실측(읽기만): 지역·접경별 바이옴 구성, 전체 맵 날씨 불일치, 지면 재질·지표 식물 구성.
입력: Editing/05-0A_판독.npz(04-1B 뒤 작업장), 03-2A_측정.npz(owner), 통합월드_W07 W구역(읽기)
출력: QA/05-0A_실측.json, Editing/05-0A_실측.npz(R 지역, wx 날씨 불일치 코드)
날씨 코드 wx: 1 눈 바닥에 비(확실) 2 눈 바닥 경계 3 추운 바이옴의 드러난 땅(눈 덮임) 4 바다·호수 얼음(물 위 눈 바이옴) 5 정상(눈 바닥·눈 바이옴)
실행: python -I Source/05-0A_실측.py"""
import sys, json
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np
from scipy import ndimage as ndi
from b50_공통 import *
S, names, bnames = load_read()
g = S['g'].astype(np.int32); gid = S['gid'].astype(np.int32); cov = S['cov'].astype(np.int32); fl = S['fl'].astype(np.int32); bio = S['bio'].astype(np.int32)
R, own, wz, pair = region_map()
NB = np.array(bnames, dtype=object); NN = np.array(names, dtype=object)
water = fl > g; land = (g > -64) & ~water
ph = phys_map(gid, cov, names)
snowsurf = np.isin(NN[gid], ['snow_block', 'powder_snow']) | (NN[cov] == 'snow')
L = weather_lut(bnames)
yy = np.where(water, fl+1, g+1); yy = np.clip(yy, -64, 320)
wcode = L[bio, yy+64]
EXPO = np.isin(ph, (1, 2, 3, 6, 7, 9, 10))
wx = np.zeros((H, W), np.uint8)
wx[land & snowsurf & (wcode == 1)] = 1
wx[land & snowsurf & (wcode == 3)] = 2
wx[land & ~snowsurf & EXPO & (wcode == 2)] = 3
icewant = np.zeros((H, W), bool)   # 의도한 얼음 호수(내륙 얼음 위)
iceN = np.array(['ice' in n for n in names])
wx[water & ~iceN[gid] & (wcode == 2) & (NN[S['tid']] != 'ice')] = 4
wx[land & snowsurf & (wcode == 2)] = 5
out = {'지역': {}, '날씨_전체': {}, '날씨_지역': {}}
RL = sorted(set(np.unique(R).tolist()))
for r in RL:
    m = (R == r) & (g > -64)
    if m.sum() < 1000: continue
    b = np.bincount(bio[m], minlength=len(bnames)); tot = b.sum()
    comp = {bnames[i]: round(b[i]/tot*100, 1) for i in np.argsort(-b) if b[i]/tot >= 0.003}
    ml = m & land
    pc = np.bincount(ph[ml], minlength=13); pt = max(pc.sum(), 1)
    flo = {PHN[i]: round(pc[i]/pt*100, 1) for i in np.argsort(-pc) if pc[i]/pt >= 0.003}
    cv = NN[cov[ml]]
    pl = {}
    for k, ns in PLANT_GROUPS.items(): pl[k] = round(np.isin(cv, ns).mean()*100, 1)
    pl['없음(맨바닥)'] = round(((cv == 'air')).mean()*100, 1)
    zz, xx = np.nonzero(m)
    out['지역'][RNAME.get(r, str(r))] = dict(열=int(m.sum()), 육지=int(ml.sum()), 범위=[int(xx.min()), int(zz.min()), int(xx.max()), int(zz.max())],
                                         지면높이_중앙=int(np.median(g[ml])) if ml.any() else None, 지면높이_95=int(np.percentile(g[ml], 95)) if ml.any() else None,
                                         바이옴=comp, 바닥=flo, 지표식물=pl)
    out['날씨_지역'][RNAME.get(r, str(r))] = {k: int(((wx == c) & m).sum()) for c, k in ((1, '눈바닥_비'), (2, '눈바닥_경계'), (3, '추운바이옴_드러난땅'), (4, '물_얼음'), (5, '눈바닥_정상'))}
out['날씨_전체'] = {k: int((wx == c).sum()) for c, k in ((1, '눈바닥_비'), (2, '눈바닥_경계'), (3, '추운바이옴_드러난땅'), (4, '물_얼음'), (5, '눈바닥_정상'))}
# 큰 덩어리 목록(1·3·4)
lists = {}
for c, k in ((1, '눈바닥_비'), (3, '추운바이옴_드러난땅'), (4, '물_얼음')):
    m = ndi.binary_closing(wx == c, iterations=3) & (wx == c) | (wx == c)
    lab, n = ndi.label(ndi.binary_dilation(wx == c, iterations=4))
    sz = ndi.sum(wx == c, lab, np.arange(1, n+1))
    items = []
    for j in np.argsort(-sz)[:12]:
        if sz[j] < 500: break
        sl = ndi.find_objects(lab == j+1)[0] if False else None
        zz, xx = np.nonzero((lab == j+1) & (wx == c))
        bb = np.bincount(bio[zz, xx], minlength=len(bnames))
        items.append(dict(칸=int(sz[j]), X=[int(xx.min()), int(xx.max())], Z=[int(zz.min()), int(zz.max())], Y=[int(g[zz, xx].min()), int(g[zz, xx].max())],
                          바이옴=[bnames[i] for i in np.argsort(-bb)[:3] if bb[i] > 0], 지역=RNAME.get(int(np.bincount(R[zz, xx].astype(np.int64)).argmax()), '?')))
    lists[k] = items
out['날씨_큰덩어리'] = lists
# 전체 바이옴 칸 수
b = np.bincount(bio[g > -64], minlength=len(bnames)); out['바이옴_전체'] = {bnames[i]: int(b[i]) for i in np.argsort(-b) if b[i]}
(QA/'05-0A_실측.json').write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf8')
np.savez_compressed(ED/'05-0A_실측.npz', R=R, wx=wx)
print(json.dumps(out['날씨_전체'], ensure_ascii=False))
for k, v in out['지역'].items(): print(k, v['열'], v['지면높이_중앙'], v['지면높이_95'], list(v['바이옴'].items())[:6], '|', list(v['바닥'].items())[:5], '|', v['지표식물'])
for k, v in lists.items():
    print(k); [print('  ', i) for i in v[:8]]
