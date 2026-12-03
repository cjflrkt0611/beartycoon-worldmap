"""14-0 2단계 길 시안 3개 그림(메모리에서만 블록을 얹음, 세계에 쓰지 않음).
노선 = Editing/14-0/길.npz(14-0_길설계.py). 재질만 다름:
 A 흙길: 흙길 85 · 거친 흙 10 · 자갈 5, 가장자리 30%는 풀로 남겨 들쭉날쭉, 턱은 조약돌 반블록
 B 석재: 돌벽돌 55 · 깨진 15 · 이끼 15 · 조약돌 15, 가장자리 안산암, 턱은 돌벽돌 반블록
 C 추천(갈수록 거칠어짐): 중앙 고리 = 돌벽돌 섞음(B), 큰길(폭 5) = 조약돌·자갈·거친 흙 섞은 수레길, 건물 앞 작은 길(폭 3–4) = 흙길 + 자갈 가장자리
공통: 길 높이 = 길 따라 부드럽게 한 땅 높이(RH), 위 풀·나무 걷음, 모자라면 흙으로 메움, 남으면 깎음. t367(0.7배, 270°) 밑동 3070,3219.
apply(V, origin, variant) 함수는 3단계 적용 때 그대로 씀.
실행: python -I CLI작업장/Source/14-0_길시안.py → Preview/14-0/시안_*.png"""
import sys, json, importlib.util
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
from PIL import Image, ImageDraw, ImageFont
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
import b31_io as io, b94_lib as L
R = np.load(WS/'Editing/14-0/길.npz'); RX0, RZ0 = [int(v) for v in R['origin']]
ROAD, RING, W, RH, GR = R['ROAD'], R['RING'], R['W'], R['RH'], R['G']
S = lambda n, **p: io.REG.get(n, **p)
def noise2(shape, sig, seed):
    a = nd.gaussian_filter(np.random.default_rng(seed).standard_normal(shape).astype(np.float32), sig); return a / (a.std() + 1e-6)
OPENSET = ('air', 'cave_air', 'short_grass', 'tall_grass', 'fern', 'large_fern', 'bush', 'snow', 'leaf_litter', 'wildflowers', 'firefly_bush', 'dandelion', 'poppy',
           'cornflower', 'oxeye_daisy', 'azure_bluet', 'pink_petals', 'short_dry_grass', 'tall_dry_grass', 'sweet_berry_bush', 'dead_bush', 'moss_carpet')
# ---------------------------------------------------------------- 희미함(12/03 사용자 "길에 랜덤성, 희미해진 느낌")
# 길 전체에 한 번 계산(타일이 달라도 같은 결과). 풀 틈 = 덩어리 잡음 + 가장자리 + 희미한 구간, 그 둘레 1칸은 닳은 땅(거친 흙·뿌리 흙·이끼)
from scipy.stats import norm as _norm
_d = nd.distance_transform_edt(ROAD)                                     # 1 = 가장자리
_cls = np.where(RING, 0, np.where(nd.grey_dilation(W, size=(5, 5)) >= 5, 1, 2))
_p = np.where(_cls == 0, 0.03, np.where(_cls == 1, 0.06, 0.10)).astype(np.float32)
_p += np.where(_d <= 1, 0.32, np.where(_d <= 2, 0.10, 0.0)) * np.where(_cls == 0, 0.25, 1.0)
_stretch = noise2(ROAD.shape, 7.0, 31)
_p += np.clip(_stretch - 0.5, 0, None) * 0.35 * (_cls != 0)              # 몇몇 구간은 더 희미(쓰지 않게 된 길처럼)
_p = np.clip(_p, 0, 0.85)
_score = 0.75 * noise2(ROAD.shape, 1.6, 32) + 0.66 * np.random.default_rng(33).standard_normal(ROAD.shape)
GAP = ROAD & (_score > _norm.ppf(1 - _p))
WORN = ROAD & ~GAP & nd.binary_dilation(GAP, iterations=1) & (np.random.default_rng(34).random(ROAD.shape) < 0.6)
def mats(variant, cls, nz, nz2):
    """cls: 0 고리 1 큰길(5) 2 작은 길(3–4). 반환 (윗면 블록, 턱 반블록)"""
    if variant == 'A' or (variant == 'C' and cls == 2):
        top = np.where(nz > 1.3, S('gravel'), np.where(nz < -1.1, S('coarse_dirt'), S('dirt_path')))
        slab = S('cobblestone_slab', type='bottom', waterlogged='false') if variant == 'A' else S('mossy_cobblestone_slab', type='bottom', waterlogged='false')
    elif variant == 'B' or (variant == 'C' and cls == 0):
        top = np.where(nz > 0.9, S('cracked_stone_bricks'), np.where(nz < -0.9, S('mossy_stone_bricks'), np.where(nz2 > 1.0, S('cobblestone'), S('stone_bricks'))))
        slab = S('stone_brick_slab', type='bottom', waterlogged='false')
    else:                                                     # C 큰길: 수레길
        top = np.where(nz > 0.5, S('cobblestone'), np.where(nz < -0.6, S('coarse_dirt'), np.where(nz2 > 0.4, S('gravel'), S('dirt_path'))))
        slab = S('cobblestone_slab', type='bottom', waterlogged='false')
    return top, slab
def apply(V, origin, variant, stats=None, tree=True):
    """V: (384, z, x) 블록 배열(세계 y+64), origin=(X0,Z0). 노선 범위 안만 고침."""
    X0, Z0 = origin; SY, SZ, SX = V.shape
    zi0, xi0 = Z0 - RZ0, X0 - RX0
    sl = (slice(max(zi0, 0), min(zi0 + SZ, ROAD.shape[0])), slice(max(xi0, 0), min(xi0 + SX, ROAD.shape[1])))
    tz0, tx0 = sl[0].start - zi0, sl[1].start - xi0
    road = np.zeros((SZ, SX), bool); rh = np.zeros((SZ, SX), np.int32); ring = np.zeros((SZ, SX), bool); w = np.zeros((SZ, SX), np.float32)
    h_, w_ = sl[0].stop - sl[0].start, sl[1].stop - sl[1].start
    road[tz0:tz0+h_, tx0:tx0+w_] = ROAD[sl]; rh[tz0:tz0+h_, tx0:tx0+w_] = RH[sl]; ring[tz0:tz0+h_, tx0:tx0+w_] = RING[sl]
    wl = W.copy(); wl = nd.grey_dilation(wl, size=(5, 5)); w[tz0:tz0+h_, tx0:tx0+w_] = wl[sl]
    cls = np.where(ring, 0, np.where(w >= 5, 1, 2))
    gnz = noise2(ROAD.shape, 1.2, 11); gnz2 = noise2(ROAD.shape, 2.5, 12)
    nz = np.zeros((SZ, SX), np.float32); nz2 = np.zeros((SZ, SX), np.float32)
    nz[tz0:tz0+h_, tx0:tx0+w_] = gnz[sl]; nz2[tz0:tz0+h_, tx0:tx0+w_] = gnz2[sl]
    # 가장자리(길 밖 이웃이 있는 칸) 중 일부는 풀로 남김(A·C 작은 길) / 안산암(B)
    edge = road & ~nd.binary_erosion(road)
    rr = np.random.default_rng(5).random((SZ, SX))
    names = io.REG.names
    openl = np.array([n in OPENSET or n.endswith(('_leaves', 'tulip')) for n in names])
    tre = np.array([n.endswith(('_leaves',)) or (n.endswith(('_log', '_wood')) and not n.startswith('stripped')) for n in names])
    zs, xs = np.nonzero(road)
    for z, x in zip(zs.tolist(), xs.tolist()):
        c = int(cls[z, x])
        top, slab = mats(variant, c, nz[z, x], nz2[z, x])
        gz_, gx_ = z + zi0, x + xi0
        gap = variant in ('A', 'C') and 0 <= gz_ < GAP.shape[0] and 0 <= gx_ < GAP.shape[1] and GAP[gz_, gx_]
        worn = variant in ('A', 'C') and not gap and 0 <= gz_ < GAP.shape[0] and 0 <= gx_ < GAP.shape[1] and WORN[gz_, gx_]
        if edge[z, x] and variant == 'B' and c != 0: top = S('andesite')
        if edge[z, x] and variant == 'C' and c == 1 and rr[z, x] < 0.5: top = S('gravel')
        y = int(rh[z, x]) + 64
        col = V[:, z, x]
        g = SY - 1 - int(np.argmax((~openl[col] & ~tre[col])[::-1]))
        if g > y: col[y+1:g+1] = S('air')                       # 깎음
        elif g < y: col[g+1:y] = S('dirt')                     # 메움
        if gap: top = S('grass_block', snowy='false')
        elif worn: top = [S('coarse_dirt'), S('rooted_dirt'), S('coarse_dirt'), S('moss_block') if c == 0 else S('dirt_path')][int(rr[z, x] * 4)]
        col[y] = top
        for k in range(1, 5):                                  # 위 풀·나무 걷음
            if openl[col[y+k]] or tre[col[y+k]]: col[y+k] = S('air')
        if gap and rr[z, x] < 0.45: col[y+1] = S('short_grass') if rr[z, x] < 0.38 else S('fern')
        # 턱: 이웃 길 칸이 1 높으면 이 칸 위에 반블록
        for dz, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
            z2, x2 = z+dz, x+dx
            if 0 <= z2 < SZ and 0 <= x2 < SX and road[z2, x2] and rh[z2, x2] == rh[z, x] + 1:
                col[y+1] = slab; break
        V[:, z, x] = col
        if stats is not None: stats['길칸'] = stats.get('길칸', 0) + 1
    if tree:
        T = np.load(WS/'Editing/14-0/t367_07.npz'); keys = [str(k) for k in T['keys']]
        dx, dz = T['dx'].astype(int), T['dz'].astype(int); rx, rz = dz, -dx          # 270°
        CX, CZ = 3070, 3219
        g0 = int(GR[CZ-RZ0, CX-RX0])
        ROTN = {'north': 'east', 'east': 'south', 'south': 'west', 'west': 'north'}
        def rk(k):
            n = k.split('[')[0]; p = dict(kv.split('=', 1) for kv in k[:-1].split('[', 1)[1].split(',')) if '[' in k else {}
            for _ in range(3):
                q = dict(p)
                if p.get('axis') in ('x', 'z'): q['axis'] = 'z' if p['axis'] == 'x' else 'x'
                if p.get('facing') in ROTN: q['facing'] = ROTN[p['facing']]
                p = q
            if n.endswith('_leaves'): p['persistent'] = 'true'
            return io.REG.get(n, **p)
        ids = {i: rk(k) for i, k in enumerate(keys)}
        for a, b, c, p in zip(rx + CX - X0, T['dy'].astype(int) + g0 + 1 + 64, rz + CZ - Z0, T['p'].astype(int)):
            if 0 <= a < SX and 0 <= c < SZ and 0 <= b < SY and p: V[b, c, a] = ids[int(p)]
    return V
if __name__ == '__main__':
    spec = importlib.util.spec_from_file_location('g', WS/'Source/09-2_그림.py'); g = importlib.util.module_from_spec(spec); spec.loader.exec_module(g)
    g.OUT = WS/'Preview/14-0'
    try: ft = ImageFont.truetype('malgun.ttf', 18)
    except Exception: ft = None
    # 눈높이 자리: 길 위 칸에서 중앙(3070,3219) 쪽을 봄. (이름, 찾을 점 x,z)
    def on_road(x, z):
        zs_, xs_ = np.nonzero(ROAD & ~RING)
        k = np.argmin((xs_ + RX0 - x)**2 + (zs_ + RZ0 - z)**2); return int(xs_[k] + RX0), int(zs_[k] + RZ0)
    CAMS = []
    for nm, px, pz, d_ in (('북쪽길에서_중앙', 3074, 3172, 16), ('남쪽길에서_중앙', 3066, 3262, 14), ('서쪽큰길에서_중앙', 2985, 3214, 0), ('동쪽길드길에서_중앙', 3165, 3262, 0)):
        x, z = on_road(px, pz)
        yaw = (np.degrees(np.arctan2(-(3070 - x), (3219 - z))) % 360)
        CAMS.append((nm, x, z, float(yaw), 2))
    CAMS.append(('스폰에서_동쪽', 3082, 3219, 270, 4))
    base, (X0, Z0) = L.read_box(2900, 3080, 3260, 3360)
    names = io.REG.names
    for nm, cx, cz, yaw, pit in CAMS:
        row = []
        for var in ('지금', 'A', 'B', 'C'):
            V = base.copy()
            if var != '지금': apply(V, (X0, Z0), var)
            gtop = int(GR[cz-RZ0, cx-RX0])
            cy = gtop + 2.6 if nm != '위에서_중앙' else gtop + 120
            row.append(g.eye_img(V, X0, -64, Z0, (cx + 0.5, cy, cz + 0.5), yaw, pit, W=480, H=300, fov=80 if nm != '위에서_중앙' else 60, far=260))
        cv = Image.new('RGB', (480*2+10, 300*2+70), (250, 250, 250)); d = ImageDraw.Draw(cv)
        d.text((8, 4), f'{nm}  — 왼위: 지금 · 오위: A 흙길 · 왼아래: B 석재 · 오아래: C 추천(중앙 석재→큰길 수레길→작은 길 흙길)', fill=(0, 0, 0), font=ft)
        for k, im in enumerate(row): cv.paste(im, ((k % 2)*490, 34 + (k // 2)*(300+4)))
        cv.save(WS/f'Preview/14-0/시안_{nm}.png'); print('그림', nm)
    # 위에서 본 길 지도(나무 잎·줄기 빼고 땅·길만), 중앙 둘레 200×170
    names = io.REG.names
    hide = np.array([n.endswith('_leaves') or n.endswith(('_log', '_wood')) for n in names] + [False]*5000)
    tops = []
    for var in ('A', 'B', 'C'):
        V = base.copy(); apply(V, (X0, Z0), var, tree=False)
        hide = np.array([n.endswith('_leaves') or (n.endswith(('_log', '_wood')) and not n.startswith('stripped')) for n in io.REG.names])
        V[hide[V]] = io.AIR
        im = g.top_img(V[:, 3219-Z0-95:3219-Z0+95, 3070-X0-120:3070-X0+120])
        tops.append(im.resize((im.width*2, im.height*2), Image.NEAREST))
    cv = Image.new('RGB', (tops[0].width*3+20, tops[0].height+40), (250, 250, 250)); d = ImageDraw.Draw(cv)
    d.text((8, 6), '위에서 본 중앙 둘레(나무 뺌) — A 흙길 / B 석재 / C 추천 · 가운데 둥근 길 = t367 둘레 고리', fill=(0, 0, 0), font=ft)
    for k, im in enumerate(tops): cv.paste(im, (k*(tops[0].width+10), 36))
    cv.save(WS/'Preview/14-0/시안_위지도.png'); print('그림 위지도')
