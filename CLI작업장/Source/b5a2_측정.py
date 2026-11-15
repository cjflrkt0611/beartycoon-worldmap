"""05-0A2 강도 측정 공용: 판독 배열(한 상태)에서 구역별 지표 식물 덮개·맨 잔디·큰 풀 비율·꽃밭 덩어리·숲 바닥 재질·낙엽 깔개·바이옴 구성을 잰다.
측정 범위: 구역 상자(256×256) 안 육지 열(물 아님)에서 나무 밑동(줄기 덮개) 제외. 바이옴 묶음별은 그 상태의 바이옴 기준."""
import numpy as np
from scipy import ndimage as ndi
from b50_공통 import PLANT_GROUPS, TWI6
GROUP = {'plains': 'P', 'sunflower_plains': 'P', 'meadow': 'M', 'forest': 'F', 'birch_forest': 'F', 'flower_forest': 'FF', 'dark_forest': 'D', 'pale_garden': 'D',
         'taiga': 'T', 'snowy_taiga': 'T', 'grove': 'T', 'old_growth_spruce_taiga': 'T', 'snowy_plains': 'C', 'windswept_hills': 'C', 'stony_peaks': 'C',
         'snowy_slopes': 'C', 'frozen_peaks': 'C', 'savanna': 'Y', 'desert': 'Y', 'badlands': 'Y', 'wooded_badlands': 'Y', 'swamp': 'S', 'cherry_grove': 'M'}
for t in TWI6: GROUP[t] = 'F'
GNAME = {'P': 'plains류', 'M': 'meadow', 'F': 'forest·단풍', 'D': 'dark_forest', 'FF': 'flower_forest', 'T': 'taiga류', 'C': '추운 사면', 'Y': 'savanna·건조', 'S': 'swamp'}
PLANTS = set(sum((list(v) for k, v in PLANT_GROUPS.items() if k not in ('눈층', '선인장')), []))
FLOWERS = set(PLANT_GROUPS['꽃']) | {'wildflowers', 'pink_petals'}
TALL = {'tall_grass', 'large_fern', 'tall_dry_grass', 'sunflower', 'lilac', 'peony', 'rose_bush'}
FLOOR = {'podzol', 'coarse_dirt', 'rooted_dirt', 'moss_block'}
def concentric(ca, cb, m, refs, L=64, tol=2, dmin=2, dmax=120, masks=False):
    """동심 띠 검사: 새로 생긴(또는 바뀐) 재질·바이옴 경계 칸이 기준 거리장(지역 경계·해안선 거리) 등고선과 ±tol 안에서 L칸 이상 이어지면 실패.
    ca, cb: 전·후 분류(블록 단위), m: 검사 칸, refs: {이름: 거리장}. 반환 [{기준, 거리, 칸, x, z}]"""
    ex = np.zeros(cb.shape, bool)
    dxa = (cb[:, 1:] != cb[:, :-1]) & m[:, 1:] & m[:, :-1]; dza = (cb[1:, :] != cb[:-1, :]) & m[1:, :] & m[:-1, :]
    nwx = dxa & ((ca[:, 1:] != cb[:, 1:]) | (ca[:, :-1] != cb[:, :-1])); nwz = dza & ((ca[1:, :] != cb[1:, :]) | (ca[:-1, :] != cb[:-1, :]))
    ex[:, 1:] |= nwx; ex[:, :-1] |= nwx; ex[1:, :] |= nwz; ex[:-1, :] |= nwz
    hits = []; hm = np.zeros(cb.shape, bool)
    for rn, d in refs.items():
        for k in range(dmin+tol, dmax, 2):
            band = ex & (np.abs(d - k) <= tol)
            if band.sum() < L: continue
            lab, n = ndi.label(ndi.binary_dilation(band, iterations=1), structure=np.ones((3, 3)))
            cnt = np.bincount(lab[band], minlength=n+1)
            for j in np.nonzero(cnt >= L*1.4)[0]:       # 경계 칸은 x·z 양쪽에 찍혀 길이당 약 1.4칸
                if j == 0: continue
                zz, xx = np.nonzero((lab == j) & band)
                ext = np.hypot(zz.max()-zz.min(), xx.max()-xx.min())
                if ext >= L*0.8:
                    hits.append(dict(기준=rn, 거리=k, 칸=int(cnt[j]), 길이=round(float(ext)), x=int(xx.mean()), z=int(zz.mean())))
                    if masks: hm |= (lab == j) & band
    return (hits, hm) if masks else hits
def measure(S, names, bnames, box):
    x, z, s = box; sl = (slice(z, z+s), slice(x, x+s))
    NN = np.array(names, dtype=object); BN = np.array(bnames, dtype=object)
    g = S['g'][sl]; fl = S['fl'][sl]; gid = NN[S['gid'][sl]]; cov = NN[S['cov'][sl]]; tid = NN[S['tid'][sl]]; top = S['top'][sl]; bio = BN[S['bio'][sl]]
    land = (g > -64) & (fl <= g)
    trunk = np.array([('_log' in n or '_wood' in n) for n in cov.ravel()]).reshape(cov.shape)
    M = land & ~trunk
    isP = np.isin(cov, list(PLANTS)); isF = np.isin(cov, list(FLOWERS)); isT = np.isin(cov, list(TALL))
    canopy = np.array(['leaves' in n for n in tid.ravel()]).reshape(tid.shape) & (top > g+2)
    conif = np.array([('spruce' in n or 'pine' in n) and 'leaves' in n for n in tid.ravel()]).reshape(tid.shape) & (top > g+2)
    cd = ndi.gaussian_filter(canopy.astype(np.float32), 3.0); broad = ndi.gaussian_filter((canopy & ~conif).astype(np.float32), 3.0)
    grp = np.vectorize(lambda b: GROUP.get(b, '-'))(bio)
    r = {}
    r['육지칸'] = int(M.sum())
    r['덮개%'] = round(100*float((isP & M).sum())/max(M.sum(), 1), 1)
    r['맨잔디'] = int(((gid == 'grass_block') & (cov == 'air') & M).sum())
    r['큰풀%(식물중)'] = round(100*float((isT & M).sum())/max((isP & M).sum(), 1), 1)
    r['꽃%(식물중)'] = round(100*float((isF & M).sum())/max((isP & M).sum(), 1), 1)
    # 꽃밭 덩어리: 꽃 칸을 σ4로 흐린 밀도 0.12↑ 연결 영역 중 지름(등가) 20↑
    fd = ndi.gaussian_filter((isF & M).astype(np.float32), 4.0)
    lab, n = ndi.label(fd >= 0.12)
    pats = []
    for j in range(1, n+1):
        m = lab == j; a = int(m.sum()); d = 2*np.sqrt(a/np.pi)
        if d < 20: continue
        zz, xx = np.nonzero(m)
        kinds = {}
        for c in cov[m & isF]: kinds[c] = kinds.get(c, 0)+1
        top2 = sum(sorted(kinds.values())[-2:])/max(sum(kinds.values()), 1)
        pats.append(dict(지름=round(d), 안밀도=round(float((isF & m).sum())/max((M & m).sum(), 1), 2), 상위2종=round(top2, 2), x=int(xx.mean())+x, z=int(zz.mean())+z,
                         종류=sorted(kinds, key=lambda k: -kinds[k])[:2]))
    r['꽃밭'] = dict(수=len(pats), 목록=sorted(pats, key=lambda p: -p['지름'])[:8])
    under = M & (cd > 0.3)
    r['숲바닥재질%(수관아래)'] = round(100*float((np.isin(gid, list(FLOOR)) & under).sum())/max(under.sum(), 1), 1) if under.sum() > 300 else '수관 적음'
    ub = M & (broad > 0.3) & ~canopy | (M & (broad > 0.3) & (cov != 'air'))
    ub = M & (broad > 0.3)
    r['낙엽깔개%(활엽수관아래)'] = round(100*float(((cov == 'leaf_litter') & ub).sum())/max(ub.sum(), 1), 1) if ub.sum() > 300 else '수관 적음'
    gb = {}
    for k in np.unique(grp[M]):
        m = M & (grp == k)
        if m.sum() < 500: continue
        npl = max((isP & m).sum(), 1)
        gb[GNAME.get(k, k)] = dict(칸=int(m.sum()), 덮개=round(100*float((isP & m).sum())/m.sum(), 1), 큰풀=round(100*float((isT & m).sum())/npl, 1), 꽃=round(100*float((isF & m).sum())/npl, 1))
    soil = np.isin(gid, ['grass_block', 'podzol', 'coarse_dirt', 'rooted_dirt', 'moss_block', 'dirt'])
    ys = M & (grp == 'Y') & soil
    if ys.sum() >= 500:
        gb['savanna·건조(잔디 칸만)'] = dict(칸=int(ys.sum()), 덮개=round(100*float((isP & ys).sum())/ys.sum(), 1), 큰풀=round(100*float((isT & ys).sum())/max((isP & ys).sum(), 1), 1),
                                    마른풀비율=round(100*float((np.isin(cov, ['short_dry_grass', 'tall_dry_grass', 'dead_bush']) & ys).sum())/max((isP & ys).sum(), 1), 1))
    r['묶음별덮개%'] = gb
    v, c = np.unique(bio[land], return_counts=True)
    r['바이옴%'] = {a: round(100*b/c.sum(), 1) for a, b in sorted(zip(v, c), key=lambda q: -q[1]) if b/c.sum() > 0.005}
    pk = {}
    for k, ns in PLANT_GROUPS.items():
        if k in ('눈층', '선인장'): continue
        pk[k] = int((np.isin(cov, ns) & M).sum())
    r['식물수'] = pk
    return r
