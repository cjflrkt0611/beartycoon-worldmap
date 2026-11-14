"""05-0 공통 정의: 지역 지도, 날씨 계산, 물리 분류, 노이즈. 실측·설계·검수·그림이 함께 쓴다."""
import json
from pathlib import Path
import numpy as np
from scipy import ndimage as ndi
WS = Path(__file__).resolve().parents[1]; ED = WS/'Editing'; QA = WS/'QA'; PV = WS/'Preview'; ROOT = WS.parent
H = W = 6000
BINFO = json.loads((ED/'05-0A_바이옴정보.json').read_text(encoding='utf8'))
# 지역 번호 (03-2A own 을 따르고 12 를 쌍둥이산 12 / 늪 13 으로 나눔, 접경 W 는 100+번호)
RNAME = {0: '연결지대(미지정)', 1: '화산', 2: '엘프', 3: '황혼', 4: '툰드라', 5: '바람', 6: '로비', 7: '사막', 12: '쌍둥이산', 13: '늪·마술학원',
         20: '섬 버려진 섬', 21: '섬 아칼라', 22: '섬 멜레멜레', 23: '섬 포니'}
for i in range(1, 12): RNAME[100+i] = f'접경 W{i}'
TWIN_PEAKS = ((1749, 3775), (1838, 3787))
TWI6 = ('maple', 'copper', 'amber', 'russet', 'olive', 'old_lakebed')
def region_map():
    M = np.load(ED/'03-2A_측정.npz'); own = M['own'].astype(np.int16); pair = M['pair']
    wz = np.load(ROOT/'통합월드_W07/Editing/01_W구역_W05.npz')['mask']
    R = own.copy()
    zz, xx = np.nonzero(own == 12)
    d = np.min([np.hypot(xx-px, zz-pz) for px, pz in TWIN_PEAKS], 0)
    R[zz[d > 520], xx[d > 520]] = 13
    m = (wz > 0) & (own == 0); R[m] = 100+wz[m]
    return R, own, wz, pair
def temp_at(bname, y):
    """그 높이(공기 칸 Y)의 기온. 26.2: Y80 위로 40블록마다 −0.05 (snowrain.py 와 같음)."""
    b = BINFO.get(bname)
    if b is None: return 0.5, True
    t = b['기온']; return (t - max(0, y-80)*0.05/40), bool(b['강수'])
def weather_lut(bnames, ymin=-64, ymax=320, margin=8):
    """[바이옴, y-ymin] → 0 없음 1 비 2 눈 3 경계(±margin 안에서 비·눈 바뀜)"""
    L = np.zeros((len(bnames), ymax-ymin+1), np.uint8)
    for i, n in enumerate(bnames):
        for y in range(ymin, ymax+1):
            lo, hp = temp_at(n, y-margin); hi, _ = temp_at(n, y+margin)
            if not hp: L[i, y-ymin] = 0; continue
            a = 2 if lo < 0.15 else 1; b = 2 if hi < 0.15 else 1
            L[i, y-ymin] = a if a == b else 3
    return L
PH_N = {1: ('grass_block', 'dirt', 'rooted_dirt', 'mycelium'), 2: ('coarse_dirt',), 3: ('stone', 'andesite', 'cobblestone', 'mossy_cobblestone', 'diorite',
        'granite', 'calcite', 'tuff', 'deepslate', 'dripstone_block'), 12: ('basalt', 'smooth_basalt', 'polished_basalt', 'blackstone', 'magma_block', 'obsidian'),
        4: ('snow_block', 'powder_snow', 'ice', 'packed_ice', 'blue_ice'), 5: ('mud',), 6: ('podzol',), 7: ('gravel',), 8: ('clay',), 9: ('moss_block', 'pale_moss_block'),
        10: ('sand', 'red_sand', 'sandstone', 'red_sandstone', 'smooth_sandstone'), 11: ()}
PHN = {0: '기타(길·구조물)', 1: '잔디·흙', 2: '거친 흙', 3: '암반', 4: '눈·얼음', 5: '진흙', 6: '포드졸', 7: '자갈', 8: '점토', 9: '이끼', 10: '모래·사암', 11: '테라코타', 12: '화산암'}
def phys_lut(names):
    lut = np.zeros(len(names), np.uint8)
    for k, ns in PH_N.items():
        for i, n in enumerate(names):
            if n in ns: lut[i] = k
    for i, n in enumerate(names):
        if 'terracotta' in n and 'glazed' not in n: lut[i] = 11
    return lut
def phys_map(gid, cov, names):
    lut = phys_lut(names); snowl = np.array([n == 'snow' for n in names])
    ph = lut[gid]
    return np.where((ph > 0) & (ph != 5) & snowl[cov], 4, ph).astype(np.uint8)
PLANT_GROUPS = {'풀': ('short_grass', 'tall_grass'), '고사리': ('fern', 'large_fern'), '덤불': ('bush', 'firefly_bush', 'sweet_berry_bush'),
                '마른풀': ('short_dry_grass', 'tall_dry_grass', 'dead_bush'), '꽃': ('poppy', 'dandelion', 'golden_dandelion', 'azure_bluet', 'oxeye_daisy', 'cornflower', 'allium',
                'blue_orchid', 'lilac', 'peony', 'rose_bush', 'sunflower', 'red_tulip', 'orange_tulip', 'white_tulip', 'pink_tulip', 'lily_of_the_valley', 'torchflower',
                'open_eyeblossom', 'closed_eyeblossom'), '꽃잎깔개': ('pink_petals', 'wildflowers', 'leaf_litter'), '이끼깔개': ('moss_carpet', 'pale_moss_carpet'), '선인장': ('cactus',),
                '눈층': ('snow',)}
def noise(shape, sig, rng):
    """블록 단위 매끄러운 노이즈(격자 없음): 큰 σ 는 1/4 해상도에서 가우스 후 3차 보간."""
    h, w = shape
    if sig < 6:
        a = ndi.gaussian_filter(rng.standard_normal(shape).astype(np.float32), sig)
    else:
        a = ndi.gaussian_filter(rng.standard_normal((h//4+3, w//4+3)).astype(np.float32), sig/4)
        a = ndi.zoom(a, 4, order=3)[:h, :w]
    a -= a.mean(); a /= a.std()+1e-9
    return a.astype(np.float32)
def load_read(tag='05-0A_'):
    S = np.load(ED/f'{tag}판독.npz')
    names = json.loads((ED/f'{tag}블록이름.json').read_text(encoding='utf8'))
    bnames = json.loads((ED/f'{tag}바이옴이름.json').read_text(encoding='utf8'))
    return S, names, bnames
