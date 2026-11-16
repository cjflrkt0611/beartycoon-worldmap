"""05-0B5 조사(읽기만): B5 창 X1456–6000 Z1968–6000 의 지역·바이옴·바닥 재질 구성, 사막 테라코타 종류, 구조물 묶음, 섬 범위, 산호,
3차원 추운 바이옴, 남긴띠. 출력 QA/05-0B5_조사.json, 그림 Preview/05-0B5_조사_바이옴.png·_재질.png. 실행: python -I Source/05-0B5_조사.py"""
import sys, json
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np
from scipy import ndimage as ndi
from b50_공통 import *
WX0, WZ0, WX1, WZ1 = 1456, 1968, 6000, 6000
sl = (slice(WZ0, WZ1), slice(WX0, WX1)); HH, WW = WZ1-WZ0, WX1-WX0
S, names, bnames = load_read('05-0B5_전')
g = S['g'][sl].astype(np.int32); gid = S['gid'][sl]; cov = S['cov'][sl]; fl = S['fl'][sl].astype(np.int32); bio = S['bio'][sl]; top = S['top'][sl].astype(np.int32); tid = S['tid'][sl]
NI = {n: i for i, n in enumerate(names)}; BI = {n: i for i, n in enumerate(bnames)}
RM = region_map()[0][sl]
water = fl > g; land = (g > -64) & ~water
xs = np.arange(WX0, WX1)[None, :]; zs = np.arange(WZ0, WZ1)[:, None]
OUT = {}
def comp(m, arr=None, nm=None, k=0.003):
    arr = bio if arr is None else arr; nm = bnames if nm is None else nm
    v, c = np.unique(arr[m], return_counts=True); s = max(c.sum(), 1)
    return {nm[a]: round(100*b/s, 1) for a, b in sorted(zip(v, c), key=lambda q: -q[1]) if b/s > k}
regs = [int(k) for k in np.unique(RM) if ((RM == k) & land).sum() > 2000]
OUT['지역칸(육지)'] = {RNAME.get(k, str(k)): int(((RM == k) & land).sum()) for k in regs}
OUT['지역상자'] = {}
for k in regs:
    zz, xx = np.nonzero((RM == k) & land)
    OUT['지역상자'][RNAME.get(k, str(k))] = [int(xx.min()+WX0), int(zz.min()+WZ0), int(xx.max()+WX0), int(zz.max()+WZ0)]
OUT['지역별바이옴(육지)'] = {RNAME.get(k, str(k)): comp((RM == k) & land) for k in regs}
OUT['지역별바닥(육지)'] = {RNAME.get(k, str(k)): comp((RM == k) & land, gid, names) for k in regs}
OUT['지역별덮개(육지)'] = {RNAME.get(k, str(k)): comp((RM == k) & land, cov, names) for k in regs}
OUT['바다바이옴(물)'] = comp(water)
coral = np.array(['coral' in n for n in names])
OUT['산호'] = dict(바닥=int(coral[gid].sum()), 덮개=int(coral[cov].sum()))
if coral[cov].any() or coral[gid].any():
    m = coral[cov] | coral[gid]; zz, xx = np.nonzero(m)
    OUT['산호']['상자'] = [int(xx.min()+WX0), int(zz.min()+WZ0), int(xx.max()+WX0), int(zz.max()+WZ0)]
    lab, n = ndi.label(ndi.binary_dilation(m, iterations=6)); OUT['산호']['묶음수'] = int(n)
    objs = ndi.find_objects(lab); OUT['산호']['묶음'] = [[int(o[1].start+WX0), int(o[0].start+WZ0), int(o[1].stop+WX0), int(o[0].stop+WZ0)] for o in objs[:30]]
terra = np.array(['terracotta' in n and 'glazed' not in n for n in names])
OUT['테라코타종류(바닥)'] = comp(terra[gid] & land, gid, names, 0.001)
snow = ((cov == NI.get('snow', -1)) | np.isin(gid, [NI[n] for n in ('snow_block', 'powder_snow', 'ice', 'packed_ice') if n in NI])) & land
OUT['눈얼음바닥칸'] = int(snow.sum())
CLD = np.array([(lambda b: b is not None and b['기온'] <= 0.3 and bool(b['강수']))(BINFO.get(n.split(':')[-1])) for n in bnames])
OUT['추운바이옴_지표(육지)'] = {RNAME.get(k, str(k)): int((CLD[bio] & land & (RM == k)).sum()) for k in regs if (CLD[bio] & land & (RM == k)).sum()}
# 구조물 블록 묶음
EXC = np.array([any(k in n for k in ('planks', 'slab', 'stairs', 'bricks', 'wall', 'glass', 'concrete', 'polished', 'chiseled', 'cut_', 'smooth_stone', 'hay', 'crafting',
                                     'bone_block', 'fence', 'lantern', 'torch', 'door', 'carpet', 'wool', 'bed', 'barrel', 'chest', 'rail', 'sign', 'campfire', 'bell', 'mossy_cobblestone',
                                     'iron_bars', 'chain', 'sandstone')) and n != 'moss_carpet' for n in names])
st = (EXC[gid] | EXC[cov]) & land
lab, n = ndi.label(ndi.binary_dilation(st, iterations=6)); objs = ndi.find_objects(lab); sz = np.bincount(lab.ravel(), weights=st.ravel())
cl = []
for j in range(1, n+1):
    if sz[j] < 40: continue
    o = objs[j-1]; m_ = (lab[o] == j) & st[o]
    cl.append(dict(칸=int(sz[j]), 상자=[int(o[1].start+WX0), int(o[0].start+WZ0), int(o[1].stop+WX0), int(o[0].stop+WZ0)], 지역=RNAME.get(int(np.bincount(RM[o][m_].astype(np.int64)).argmax()), '?'),
                   블록=comp(m_, gid[o], names, 0.05)))
OUT['구조물묶음'] = sorted(cl, key=lambda d: -d['칸'])[:60]
# 3D 추운
D3 = np.load(ED/'05-0B5_3D바이옴_전.npz'); cold3 = D3['cold'][WZ0//4:WZ1//4, WX0//4:WX1//4]
landc = land.reshape(HH//4, 4, WW//4, 4).mean((1, 3)) > 0.3; RMc = RM[2::4, 2::4]
OUT['3D추운칸(육지)'] = {RNAME.get(int(k), str(k)): int((cold3 & landc & (RMc == k)).sum()) for k in np.unique(RMc) if (cold3 & landc & (RMc == k)).sum()}
# 지역별 높이
OUT['지역별높이(5,50,95)'] = {RNAME.get(k, str(k)): np.percentile(g[(RM == k) & land], [5, 50, 95]).astype(int).tolist() for k in regs}
# 그림
from PIL import Image
rng = np.random.default_rng(1); pal = rng.integers(40, 255, (len(bnames)+1, 3)).astype(np.uint8)
FIX = {'forest': (40, 120, 40), 'meadow': (140, 200, 90), 'plains': (120, 180, 70), 'sunflower_plains': (170, 200, 60), 'taiga': (60, 110, 80), 'windswept_hills': (150, 150, 120),
       'ocean': (30, 50, 180), 'deep_ocean': (20, 30, 140), 'lukewarm_ocean': (40, 110, 200), 'deep_lukewarm_ocean': (30, 80, 170), 'warm_ocean': (60, 170, 220), 'river': (50, 90, 220),
       'stony_shore': (130, 130, 130), 'beach': (230, 220, 160), 'desert': (235, 215, 120), 'savanna': (185, 175, 80), 'savanna_plateau': (165, 150, 70), 'badlands': (205, 105, 55),
       'wooded_badlands': (150, 100, 50), 'eroded_badlands': (220, 80, 40), 'swamp': (70, 90, 60), 'sparse_jungle': (80, 170, 60), 'jungle': (30, 140, 30), 'flower_forest': (200, 120, 200),
       'cold_ocean': (40, 60, 150), 'snowy_plains': (240, 240, 250), 'dark_forest': (20, 70, 20), 'birch_forest': (130, 180, 120)}
for nme, c in FIX.items():
    if nme in BI: pal[BI[nme]] = c
im = pal[bio[::4, ::4]].copy()
for x in range(0, WW, 512):
    pass
gx = (np.arange(WW)[::4] + WX0) % 512 < 4; gz = (np.arange(HH)[::4] + WZ0) % 512 < 4
im[:, gx] = im[:, gx]//2; im[gz, :] = im[gz, :]//2
Image.fromarray(im).save(PV/'05-0B5_조사_바이옴.png')
leg = sorted(((bnames[a], int(c)) for a, c in zip(*np.unique(bio, return_counts=True))), key=lambda q: -q[1])
OUT['그림범례_바이옴'] = {n_: [int(v) for v in pal[BI[n_]]] for n_, c in leg[:30]}
PH = phys_lut(names); ph = PH[gid]
PC = np.array([(40, 40, 40), (104, 150, 70), (119, 85, 59), (130, 130, 130), (240, 240, 250), (90, 70, 60), (106, 76, 40), (150, 140, 135), (160, 165, 180), (80, 120, 50),
               (230, 215, 140), (190, 100, 60), (60, 50, 60)], np.uint8)
im = PC[ph[::2, ::2]].copy(); im[water[::2, ::2]] = (40, 70, 160)
# 테라코타 색 구분
for nme, c in (('terracotta', (160, 90, 60)), ('red_terracotta', (150, 60, 45)), ('orange_terracotta', (165, 85, 35)), ('yellow_terracotta', (185, 135, 35)),
               ('white_terracotta', (210, 180, 160)), ('light_gray_terracotta', (135, 105, 95)), ('brown_terracotta', (80, 55, 35)), ('red_sand', (190, 100, 35))):
    if nme in NI: im[gid[::2, ::2] == NI[nme]] = c
gx = (np.arange(WW)[::2] + WX0) % 512 < 2; gz = (np.arange(HH)[::2] + WZ0) % 512 < 2
im[:, gx] = im[:, gx]//2; im[gz, :] = im[gz, :]//2
Image.fromarray(im).save(PV/'05-0B5_조사_재질.png')
(QA/'05-0B5_조사.json').write_text(json.dumps(OUT, ensure_ascii=False, indent=1), encoding='utf8')
print(json.dumps({k: v for k, v in OUT.items() if not k.startswith('그림')}, ensure_ascii=False, indent=0)[:14000])
