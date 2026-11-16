"""05-0B4 조사(읽기만): B4 창 X2992–6000 Z0–2640 의 지역·바이옴 구성, 눈 바닥, 3차원 추운 바이옴, 03-1 범위, 동굴 발자국,
바람 동쪽 저지대 snowy_taiga 판, 툰드라 남동 windswept 덩어리, 북쪽 바다 바이옴. 출력 QA/05-0B4_조사.json, Editing/05-0B4_동굴발자국.npz,
그림 Preview/05-0B4_조사_바이옴.png. 실행: python -I Source/05-0B4_조사.py"""
import sys, json
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np
from scipy import ndimage as ndi
from b50_공통 import *
WX0, WZ0, WX1, WZ1 = 2992, 0, 6000, 2640
sl = (slice(WZ0, WZ1), slice(WX0, WX1)); HH, WW = WZ1-WZ0, WX1-WX0
S, names, bnames = load_read('05-0B4_전')
g = S['g'][sl].astype(np.int32); gid = S['gid'][sl]; cov = S['cov'][sl]; fl = S['fl'][sl].astype(np.int32); bio = S['bio'][sl]; top = S['top'][sl].astype(np.int32); tid = S['tid'][sl]
NI = {n: i for i, n in enumerate(names)}
RM = region_map()[0][sl]
water = fl > g; land = (g > -64) & ~water
snow = ((cov == NI['snow']) | np.isin(gid, [NI[n] for n in ('snow_block', 'powder_snow') if n in NI])) & land
ice = np.isin(gid, [NI[n] for n in ('ice', 'packed_ice', 'blue_ice') if n in NI])
OUT = {}
def comp(m, arr=None):
    arr = bio if arr is None else arr
    v, c = np.unique(arr[m], return_counts=True); s = max(c.sum(), 1)
    return {bnames[a]: round(100*b/s, 1) for a, b in sorted(zip(v, c), key=lambda q: -q[1]) if b/s > 0.003}
OUT['지역칸'] = {RNAME.get(int(k), str(k)): int(c) for k, c in zip(*np.unique(RM, return_counts=True))}
OUT['지역별바이옴(육지)'] = {RNAME.get(int(k), str(k)): comp((RM == k) & land) for k in np.unique(RM) if ((RM == k) & land).sum() > 2000}
OUT['지역별눈바닥%'] = {RNAME.get(int(k), str(k)): round(100*float((snow & (RM == k)).sum())/max(((RM == k) & land).sum(), 1), 1) for k in np.unique(RM) if ((RM == k) & land).sum() > 2000}
OUT['바다바이옴'] = comp(water & (fl <= 63) & (g < 55))
# 03-1 범위
cur = np.load(ED/'03-1A_현황.npz')['ground']; d9 = np.load(ED/'03-1A_설계높이_9차.npy')
ch31 = (d9.astype(np.int32) != cur.astype(np.int32))[:2048]
CH31 = np.zeros((HH, WW), bool); CH31[:2048, :] = ch31[:, WX0:WX1]
core = np.load(ED/'03-2A_진단.npz')['core31'][sl]
zz, xx = np.nonzero(CH31)
OUT['03-1'] = dict(변경칸=int(CH31.sum()), 핵심층=int(core.sum()), 상자=[int(xx.min()+WX0), int(zz.min()), int(xx.max()+WX0), int(zz.max())], 바이옴=comp(CH31 & land))
# 3D 추운 바이옴
D3 = np.load(ED/'05-0B4_3D바이옴_전.npz'); cold3 = D3['cold'][WZ0//4:WZ1//4, WX0//4:WX1//4]
snowc = snow.reshape(HH//4, 4, WW//4, 4).any((1, 3)); landc = land.reshape(HH//4, 4, WW//4, 4).mean((1, 3)) > 0.3
RMc = RM[2::4, 2::4]; C31c = (CH31 | core)[2::4, 2::4]
OUT['3D추운칸_눈바닥없음'] = {RNAME.get(int(k), str(k)): int((cold3 & ~snowc & landc & (RMc == k)).sum()) for k in np.unique(RMc)}
OUT['3D추운칸_눈바닥없음_03-1안'] = int((cold3 & ~snowc & landc & C31c).sum())
# 바람 동쪽 저지대 snowy_taiga
BI = {n: i for i, n in enumerate(bnames)}
st = bio == BI.get('snowy_taiga', -1)
xs, zs = np.mgrid[WZ0:WZ1, WX0:WX1][1], np.mgrid[WZ0:WZ1, WX0:WX1][0]
ebox = (xs >= 5140) & (xs <= 5807) & (zs >= 2112) & (zs <= 2611)
OUT['바람동쪽저지대'] = dict(snowy_taiga칸=int((st & ebox).sum()), 눈바닥=int((snow & ebox).sum()), 바이옴=comp(ebox & land), 높이분위=np.percentile(g[ebox & land], [5, 50, 95]).tolist())
# windswept 덩어리
ws = np.isin(bio, [BI[n] for n in ('windswept_hills', 'windswept_forest', 'windswept_gravelly_hills') if n in BI]) & land
lab, n = ndi.label(ws); szs = np.bincount(lab.ravel()); objs = ndi.find_objects(lab)
OUT['windswept덩어리'] = sorted([dict(칸=int(szs[j]), x0=int(objs[j-1][1].start+WX0), z0=int(objs[j-1][0].start), x1=int(objs[j-1][1].stop+WX0), z1=int(objs[j-1][0].stop),
                                 눈바닥=int((snow[objs[j-1]] & (lab[objs[j-1]] == j)).sum()), 지역=RNAME.get(int(np.bincount(RM[objs[j-1]][lab[objs[j-1]] == j]).argmax()), '?'),
                                 높이=int(np.median(g[objs[j-1]][lab[objs[j-1]] == j])))
                            for j in range(1, n+1) if szs[j] > 3000], key=lambda d: -d['칸'])[:12]
# 높이 따라 눈 오는 바이옴(기온 0.3 이하)이 눈 바닥 없는 땅에
CLD = np.array([(lambda b: b is not None and b['기온'] <= 0.3 and bool(b['강수']))(BINFO.get(n.split(':')[-1])) for n in bnames])
OUT['추운바이옴_눈바닥없는땅_지표'] = {RNAME.get(int(k), str(k)): int((CLD[bio] & ~snow & land & (RM == k)).sum()) for k in np.unique(RM)}
# 동굴 발자국(04-1E): 열마다 파낸 최저 Y
CAVEY = np.full((6000, 6000), 999, np.int16)
for k in ('1', '2'):
    m = json.loads((ED/f'04-1E_동굴{k}_meta.json').read_text(encoding='utf8'))
    x0, z0, x1, z1, y0, y1 = m['box']; shp = (y1-y0, z1-z0, x1-x0)
    cv = np.unpackbits(np.load(ED/f'04-1E_동굴{k}_carved.npy'))[:np.prod(shp)].reshape(shp).astype(bool)
    has = cv.any(0); ymin = np.where(has, np.argmax(cv, 0)+y0, 999)
    CAVEY[z0:z1, x0:x1] = np.minimum(CAVEY[z0:z1, x0:x1], ymin.astype(np.int16))
    OUT[f'동굴{k}'] = dict(상자=m['box'], 입구=m['mouth'], 발자국칸=int(has.sum()), 최저Y=int(ymin[has].min()))
np.savez_compressed(ED/'05-0B4_동굴발자국.npz', CAVEY=CAVEY)
# 그림
try:
    from PIL import Image
    rng = np.random.default_rng(1); pal = rng.integers(40, 255, (len(bnames)+1, 3)).astype(np.uint8)
    FIX = {'snowy_plains': (240, 240, 250), 'snowy_taiga': (150, 190, 200), 'frozen_peaks': (200, 220, 255), 'snowy_slopes': (220, 230, 255), 'grove': (120, 170, 150),
           'forest': (40, 120, 40), 'meadow': (140, 200, 90), 'plains': (120, 180, 70), 'taiga': (60, 110, 80), 'windswept_hills': (150, 150, 120), 'cold_ocean': (40, 60, 150),
           'ocean': (30, 50, 180), 'frozen_ocean': (150, 170, 230), 'deep_frozen_ocean': (120, 140, 210), 'river': (50, 90, 220), 'frozen_river': (170, 190, 240),
           'stony_shore': (130, 130, 130), 'beach': (220, 210, 150), 'desert': (230, 210, 120), 'savanna': (180, 170, 80), 'badlands': (200, 110, 60)}
    for nme, c in FIX.items():
        if nme in BI: pal[BI[nme]] = c
    im = pal[bio[::2, ::2]].copy()
    e = (CH31 | core)[::2, ::2]; im[e & ((np.arange(e.shape[0])[:, None] + np.arange(e.shape[1])[None]) % 6 == 0)] = (255, 0, 0)
    Image.fromarray(im).save(PV/'05-0B4_조사_바이옴.png')
    leg = sorted(((bnames[a], int(c)) for a, c in zip(*np.unique(bio[land | water], return_counts=True))), key=lambda q: -q[1])
    OUT['그림범례'] = {n_: [int(v) for v in pal[BI[n_]]] for n_, c in leg[:25]}
except Exception as ex:
    OUT['그림오류'] = str(ex)
(QA/'05-0B4_조사.json').write_text(json.dumps(OUT, ensure_ascii=False, indent=1), encoding='utf8')
print(json.dumps({k: v for k, v in OUT.items() if k != '그림범례'}, ensure_ascii=False, indent=0)[:9000])
