"""14-0 진입로 단차(12/03 사용자 "진입로도 단차 다듬어"): 14-0_3차.py D와 같은 방법을 진입로 망루 둘·풍차 둘 둘레 25칸에.
(아래는 3차 설명 원문)
14-0 게임 확인 3차(12/03 사용자):
 A 박공집·탑 집 길: 박공집 벽을 따라 꺾여 돌던 길 → Y자(남서에서 오는 큰길이 한 점에서 박공집 남쪽 문 / 탑 집 쪽 두 갈래로 나뉨)
 B 고원(로비 길 범위, 지면 y160↑) 꽃 줄이기(약 1/4만 남김) + 키 작은 풀·키 큰 풀 덩어리 배치
 C 고원 거친 흙 → 잔디(맨 위)·흙(그 아래)
 D 경유 건축물(거석 고리·여행자 야영지·폐허 아치 문·길가 우물) 둘레 25칸: 이웃 높이 차 2↑ → 1칸 단차로, 한 칸 구덩이·혹 정리
지키는 것: 설치 건물 상자(+1칸), 물, 밭(밀·농지), 계단밭 상자, 나무 줄기·잎이 선 열(D), 남은 길(B·C·D)
실행: python -I CLI작업장/Source/14-0_3차.py [plan|write]"""
import sys, json, gzip, math, subprocess, collections
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
import b31_io as io, b94_lib as L
MODE = sys.argv[1] if len(sys.argv) > 1 else 'plan'
if MODE == 'write' and 'javaw.exe' in subprocess.run(['tasklist'], capture_output=True, text=True, errors='replace').stdout.lower(): sys.exit('게임이 켜져 있음')
S = lambda n, **p: io.REG.get(n, **p)
st = collections.Counter()
FLOWERS = {'dandelion', 'poppy', 'allium', 'azure_bluet', 'oxeye_daisy', 'cornflower', 'lily_of_the_valley', 'wildflowers', 'pink_petals', 'torchflower', 'open_eyeblossom', 'closed_eyeblossom'}
PLANT = FLOWERS | {'short_grass', 'tall_grass', 'fern', 'large_fern', 'bush', 'leaf_litter', 'firefly_bush', 'sweet_berry_bush', 'dead_bush', 'short_dry_grass', 'tall_dry_grass', 'sunflower', 'lilac', 'rose_bush', 'peony'}
isflower = lambda n: n in FLOWERS or n.endswith('tulip')
isplant = lambda n: n in PLANT or n.endswith(('tulip', '_sapling'))
class lut:
    def __init__(self, f): self.f = f; self.a = np.zeros(0, bool)
    def __getitem__(self, v):
        if len(self.a) < len(io.REG.names): self.a = np.array([bool(self.f(n)) for n in io.REG.names])
        return self.a[v]
SKIP = lut(lambda n: n in ('air', 'cave_air', 'water') or isplant(n) or n.endswith(('_leaves', '_log', '_wood', '_fence', '_sapling')))
AIRL = lut(lambda n: n in ('air', 'cave_air'))
PLL = lut(isplant); FLL = lut(isflower)
NAT = lut(lambda n: n in ('stone', 'andesite', 'diorite', 'granite', 'tuff', 'dirt', 'grass_block', 'coarse_dirt', 'gravel', 'rooted_dirt', 'podzol', 'moss_block', 'clay', 'sand', 'cobblestone', 'mossy_cobblestone') or n.endswith('_ore'))
TREEL = lut(lambda n: n.endswith(('_leaves', '_log', '_wood')))
WATL = lut(lambda n: n == 'water')
GR, DI, SB, CA = S('grass_block', snowy='false'), S('dirt'), S('stone_bricks'), S('cave_air')
SG = S('short_grass')
TGL, TGU = S('tall_grass', half='lower'), S('tall_grass', half='upper')
STAIR = lambda f: S('stone_brick_stairs', facing=f, half='bottom', shape='straight', waterlogged='false')
DIRS = {'east': (0, 1), 'west': (0, -1), 'south': (1, 0), 'north': (-1, 0)}
R = np.load(WS/'Editing/14-0/길.npz'); RX0, RZ0 = [int(v) for v in R['origin']]
ROAD, RH, VZ = R['ROAD'].copy(), R['RH'].astype(np.int32).copy(), R['VZ']
BOXM, wet, farm = R['BOXM'], R['wet'], R['farm']; SZ, SX = ROAD.shape
_, root = io.parse(gzip.decompress((L.AW/'data/bt_place/command_storage.dat').read_bytes()))
BOXES = [(e['label'][1], {k: io.gint(e['box'][1], k) for k in ('x1', 'y1', 'z1', 'x2', 'y2', 'z2')}) for e in root['data'][1]['contents'][1]['s'][1]['log'][1][1] if 'box' in e]
def boxmask(X0, Z0, shape, grow=0):
    m = np.zeros(shape, bool)
    for _, b in BOXES:
        x1, x2, z1, z2 = b['x1']-grow-X0, b['x2']+grow-X0, b['z1']-grow-Z0, b['z2']+grow-Z0
        if x2 < 0 or z2 < 0 or x1 >= shape[1] or z1 >= shape[0]: continue
        m[max(z1, 0):z2+1, max(x1, 0):x2+1] = True
    return m
def ground(V):
    s = ~SKIP[V]; return V.shape[0] - 1 - np.argmax(s[::-1], 0)
def write(V, V0, org):
    if MODE == 'write' and (V != V0).any(): L.write_box(V, V0, org, log=lambda *a: None)
# =============================================================== D) 경유 건축물 둘레 단차
WAYP = ('진입로 망루', '진입로 풍차')
for lab, b in BOXES:
    if lab not in WAYP or not (2500 < b['x1'] < 3700 and 2800 < b['z1'] < 3500) or (b['x1'], b['z1']) == (3223, 3227): continue
    M = 25
    V, (X0, Z0) = L.read_box(b['x1']-M-4, b['z1']-M-4, b['x2']+M+4, b['z2']+M+4); V0 = V.copy(); N = io.REG.names
    hz, wx = V.shape[1:]
    H = (ground(V) - 64).astype(np.int32)
    box = np.zeros((hz, wx), bool); box[b['z1']-Z0:b['z2']-Z0+1, b['x1']-X0:b['x2']-X0+1] = True
    oz, ox = Z0 - RZ0, X0 - RX0
    rd_ = np.zeros((hz, wx), bool); z0_, x0_ = max(oz, 0), max(ox, 0)
    rd_[z0_-oz:min(oz+hz, SZ)-oz, x0_-ox:min(ox+wx, SX)-ox] = ROAD[z0_:oz+hz, x0_:ox+wx]
    tcol = TREEL[V].any(0) & (TREEL[V] & (np.arange(V.shape[0])[:, None, None] > (H + 64)[None])).any(0)
    wcol = WATL[V].any(0)
    FIX = nd.binary_dilation(box, iterations=1) | ~(nd.distance_transform_edt(~box) <= M) | rd_ | nd.binary_dilation(tcol, iterations=1) | wcol | boxmask(X0, Z0, (hz, wx), 1)
    # 기울기 1(이웃 차 1) 봉투: 깎는 봉투 U, 메우는 봉투 Lo의 평균, 고정 칸에서 뻗는 위·아래 한계로 자름
    CR = nd.generate_binary_structure(2, 1)
    FIX[[0, -1], :] = True; FIX[:, [0, -1]] = True
    def env(A, up, src=None):
        A = A.astype(np.int64).copy(); BIG = 10**6
        if src is not None: A = np.where(src, A, BIG if up else -BIG)
        for _ in range(400):
            B_ = (nd.grey_erosion(A, footprint=CR, mode='nearest') + 1) if up else (nd.grey_dilation(A, footprint=CR, mode='nearest') - 1)
            A2 = np.minimum(A, B_) if up else np.maximum(A, B_)
            if np.array_equal(A2, A): break
            A = A2
        return A
    SRC = ~(box | boxmask(X0, Z0, (hz, wx), 0) | wcol)
    U, Lw = env(H, True, SRC), env(H, False, SRC)
    T = np.floor((U + Lw) / 2 + 0.5)
    Uf, Lf = env(H, True, FIX & SRC), env(H, False, FIX & SRC)
    ok = Lf <= Uf
    T = np.where(SRC, T, H)
    T = np.where(ok, np.clip(T, Lf, Uf), T)
    T[FIX] = H[FIX]
    it = 0
    zoneT = ~nd.binary_dilation(box, iterations=1) & (nd.distance_transform_edt(~box) <= M)
    st[f'T반복_{lab}_{b["x1"]}'] = it
    st[f'T자체_차2_{lab}_{b["x1"]}'] = sum(int(((np.abs(np.diff(T, axis=a)) >= 2) & (zoneT[:-1] & zoneT[1:] if a == 0 else zoneT[:, :-1] & zoneT[:, 1:])).sum()) for a in (0, 1))
    T = np.clip(np.round(T).astype(np.int32), H - 4, H + 4)
    st[f'T자름뒤_차2_{lab}_{b["x1"]}'] = sum(int(((np.abs(np.diff(T, axis=a)) >= 2) & (zoneT[:-1] & zoneT[1:] if a == 0 else zoneT[:, :-1] & zoneT[:, 1:])).sum()) for a in (0, 1))
    ch = 0
    for z, x in zip(*np.nonzero(T != H)):
        col = V[:, z, x]; g, t = int(H[z, x]) + 64, int(T[z, x]) + 64
        top_plant = col[g+1] if PLL[col[g+1]] and N[col[g+1]] != 'tall_grass' else io.AIR
        topm = col[g] if NAT[col[g]] else GR                              # 겉 재질 유지(돌 바닥은 돌로)
        subm = DI if N[topm] in ('grass_block', 'dirt', 'podzol', 'coarse_dirt', 'rooted_dirt', 'moss_block') else topm
        if t > g:
            for k in range(g, t): col[k] = subm
            col[t] = topm
        else:
            bad_ = [N[col[k]] for k in range(t + 1, g + 3) if not (NAT[col[k]] or PLL[col[k]] or AIRL[col[k]])]
            if bad_:
                for n_ in set(bad_): st['낮추기_막힘_' + n_] += 1
                continue
            for k in range(t + 1, g + 3):
                if not AIRL[col[k]]: col[k] = io.AIR
            col[t] = topm
            if subm == DI and NAT[col[t-1]]: col[t-1] = DI
        if AIRL[col[t+1]]: col[t+1] = top_plant
        V[:, z, x] = col; ch += 1
    # 다시 재기
    H3 = ground(V) - 64
    zone = ~nd.binary_dilation(box, iterations=1) & (nd.distance_transform_edt(~box) <= M)
    d2 = sum(int(((np.abs(np.diff(H3, axis=a)) >= 2) & (zone[:-1] & zone[1:] if a == 0 else zone[:, :-1] & zone[:, 1:])).sum()) for a in (0, 1))
    d2b = sum(int(((np.abs(np.diff(H, axis=a)) >= 2) & (zone[:-1] & zone[1:] if a == 0 else zone[:, :-1] & zone[:, 1:])).sum()) for a in (0, 1))
    pr = np.zeros_like(zone)
    for a in (0, 1):
        dd = (np.abs(np.diff(H3, axis=a)) >= 2) & (zone[:-1] & zone[1:] if a == 0 else zone[:, :-1] & zone[:, 1:])
        if a == 0: pr[:-1] |= dd; pr[1:] |= dd
        else: pr[:, :-1] |= dd; pr[:, 1:] |= dd
    why = dict(길=int((pr & rd_).sum()), 나무=int((pr & nd.binary_dilation(tcol, iterations=1)).sum()), 물=int((pr & wcol).sum()), 건물옆=int((pr & (nd.binary_dilation(box, iterations=1) | boxmask(X0, Z0, (hz, wx), 1))).sum()), 큰절벽5칸이상=int((pr & (np.abs(T - H) >= 4)).sum()))
    st[f'D_{lab}_{b["x1"]}'] = dict(바꾼열=ch, 차2이상_전=d2b, 차2이상_후=d2, 남은칸_이유=why)
    dlt = (ground(V) - 64) - H
    st[f'D_{lab}_{b["x1"]}']['높이변화_분포'] = {str(k): int((dlt == k).sum()) for k in range(-6, 7) if (dlt == k).any()}
    if 'pic' in sys.argv:
        import importlib.util
        from PIL import Image, ImageDraw, ImageFont
        spec = importlib.util.spec_from_file_location('g', WS/'Source/09-2_그림.py'); gg = importlib.util.module_from_spec(spec); spec.loader.exec_module(gg)
        ft = ImageFont.truetype('malgun.ttf', 16); ims = []
        for W_ in (V0, V):
            W2 = W_.copy(); W2[PLL[W2]] = io.AIR
            ims.append(gg.top_img(W2))
        dm = np.full((hz, wx, 3), 235, np.uint8); dm[dlt > 0] = np.stack([np.full((dlt > 0).sum(), 230), 120 - 20*np.clip(dlt[dlt > 0], 0, 5), 80*np.ones((dlt > 0).sum())], -1).astype(np.uint8)
        dm[dlt < 0] = np.stack([60*np.ones((dlt < 0).sum()), 120 + 20*np.clip(dlt[dlt < 0], -5, 0), np.full((dlt < 0).sum(), 230)], -1).astype(np.uint8); dm[box] = (120, 120, 120)
        ims.append(Image.fromarray(dm))
        sc = 3; cv = Image.new('RGB', (wx*sc*3+40, hz*sc+30), (250, 250, 250)); d = ImageDraw.Draw(cv)
        for k, (tt, im) in enumerate(zip(('전', '후', '바뀐 높이(빨강=메움, 파랑=깎음)'), ims)):
            cv.paste(im.resize((wx*sc, hz*sc), Image.NEAREST), (k*(wx*sc+20), 30)); d.text((k*(wx*sc+20)+4, 6), f'{lab} {b["x1"]} {tt}', fill=0, font=ft)
        cv.save(WS/f'Preview/14-0/진입로단차_{lab.replace(" ", "")}_{b["x1"]}.png')
    write(V, V0, (X0, Z0))
    del V, V0
print(json.dumps(st, ensure_ascii=False, default=int))
json.dump(st, open(WS/f'QA/14-0/진입로단차{"" if MODE == "write" else "_시험"}.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1, default=int)
