"""14-3 바람 마을 건물 걷기(12/05 사용자 "지금 월드맵에 설치되어 있는 바람마을 건축물은 전부 제거해줘. 신전은 제외하고", 하늘 사당도 걷기로 답함).
대상 = 설치 기록 중 바람 마을 설계도(bt_maya_*, 바람 기둥 신전 bt_maya_sky_temple 빼고) — 지금 정본은 72–99 28채.
 1) 설계도 칸(지금 설치된 1.7배 설계도, 기준점은 설치팩과 같음) 가운데 세계 블록 이름이 같은 칸: 발 높이 위 → 빈칸, 발 아래 → 흙(땅으로).
 2) 땅 다듬기: 발자국(+1) 열의 땅 높이를 둘레(발자국에서 2–8칸) 자연 땅 높이로 부드럽게 이음(가우스 평균, 건물 바닥 높이를 약하게 섞음).
    낮으면 흙으로 메우고 윗면 풀, 높으면 자연 블록만 깎음. 절벽 밖(밑이 6칸 넘게 빈 열)은 손대지 않음. 풀 30%에 풀·고사리.
 3) 설치 기록에서 그 줄을 지움(설치 도구 '되돌리기'와 같은 방식).
실행: python -I -X utf8 Source/14-3_바람걷기.py [plan|write] [base=리전폴더] [aw=세계폴더]"""
import sys, gzip, json, time, subprocess, collections
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
import b31_io as io, b94_lib as L
MODE = sys.argv[1] if len(sys.argv) > 1 and '=' not in sys.argv[1] else 'plan'
ARG = dict(a.split('=', 1) for a in sys.argv[1:] if '=' in a)
BASE = Path(ARG['base']) if 'base' in ARG else L.AR
AW = Path(ARG['aw']) if 'aw' in ARG else L.AW
DOWRITE = MODE == 'write' or 'base' in ARG
if MODE == 'write' and 'base' not in ARG and 'javaw.exe' in subprocess.run(['tasklist'], capture_output=True, text=True, errors='replace').stdout.lower():
    sys.exit('게임(javaw)이 켜져 있어 쓰지 않음')
t0 = time.time()
def log(*a): print(f'[{time.time()-t0:5.0f}s]', *a, flush=True)
src = (WS/'Source/14-2_바람다시놓기.py').read_text(encoding='utf8'); g = {'__file__': str(WS/'Source/14-2_바람다시놓기.py'), '__name__': 'x'}
exec(compile(src[:src.index('# ---------------------------------------------------------------- 설치 기록')], 'h', 'exec'), g)
cells_of, SCH = g['cells_of'], g['SCH']
F = AW/'data/bt_place/command_storage.dat'
fname, root = io.parse(gzip.decompress(F.read_bytes()))
LOG = root['data'][1]['contents'][1]['s'][1]['log'][1][1]
MENU = {m['n']: m['stem'] for m in json.load(open(WS/'Editing/08-0_설치팩/목록.json', encoding='utf8'))}
TARGET = [i for i, e in enumerate(LOG) if MENU.get(e['n'][1], '').startswith('bt_maya_') and MENU[e['n'][1]] != 'bt_maya_sky_temple']
TSET = set(TARGET)
log('걷을 기록', len(TARGET), TARGET[:3], '…', TARGET[-3:])
NATS = ('stone', 'dirt', 'grass_block', 'andesite', 'diorite', 'granite', 'tuff', 'gravel', 'coarse_dirt', 'calcite', 'podzol', 'rooted_dirt', 'deepslate', 'snow_block', 'moss_block', 'clay', 'sand', 'cobblestone', 'mossy_cobblestone')
OPENS = ('air', 'cave_air', 'short_grass', 'tall_grass', 'fern', 'large_fern', 'bush', 'snow', 'leaf_litter', 'wildflowers', 'firefly_bush', 'dandelion', 'poppy', 'cornflower',
         'oxeye_daisy', 'azure_bluet', 'allium', 'pink_petals', 'moss_carpet', 'short_dry_grass', 'tall_dry_grass')
rng = np.random.default_rng(1431)
st = collections.Counter(); per = []
for i in TARGET:
    e = LOG[i]; stem = MENU[e['n'][1]]
    A = (io.gint(e, 'x'), io.gint(e, 'y'), io.gint(e, 'z')); foot = A[1]
    cells = cells_of(SCH/f'{stem}.schem', A, io.gint(e, 'r') % 4, io.gint(e, 'm'))
    xs = [c[0] for c in cells]; zs = [c[2] for c in cells]
    V, (vx, vz) = L.read_box(min(xs) - 12, min(zs) - 12, max(xs) + 12, max(zs) + 12, base=BASE); V0 = V.copy()
    N = io.REG.names
    AIR = io.AIR; DIRT = io.REG.get('dirt'); GR = io.REG.get('grass_block', snowy='false'); STONE = io.REG.get('stone')
    SG = io.REG.get('short_grass'); FERN = io.REG.get('fern')
    N = io.REG.names
    # 1) 건물 칸 걷기
    FP = np.zeros(V.shape[1:], bool); rem = 0
    for (x, y, z, v, a) in cells:
        if a: continue
        k, j = z - vz, x - vx
        FP[k, j] = True
        if N[V[y + 64, k, j]] == N[v]:
            V[y + 64, k, j] = AIR if y >= foot else DIRT; rem += 1
    # 1b) 설치 때 둘레 땅을 잇던 돌 계단·반블록(14-2 다시 놓기가 남긴 것, 발자국 12칸 안, 발-4…발+3) → 풀흙.
    #     다른 설치 건물(신전 등) 발자국 +2 안은 건드리지 않음
    N = io.REG.names
    stp = np.array([n.endswith(('_stairs', '_slab')) and n.startswith(('stone_brick', 'mossy_stone_brick', 'cobblestone', 'mossy_cobblestone', 'andesite', 'stone_')) for n in N])
    near = nd.binary_dilation(FP, iterations=12)
    PROT = np.zeros_like(FP)
    for i2, e2 in enumerate(LOG):
        if i2 in TSET or abs(io.gint(e2, 'x') - A[0]) > 120 or abs(io.gint(e2, 'z') - A[2]) > 120: continue
        for (x2, y2, z2, v2, a2) in cells_of(SCH/f'{MENU[e2["n"][1]]}.schem', (io.gint(e2, 'x'), io.gint(e2, 'y'), io.gint(e2, 'z')), io.gint(e2, 'r') % 4, io.gint(e2, 'm')):
            k2, j2 = z2 - vz, x2 - vx
            if not a2 and 0 <= k2 < FP.shape[0] and 0 <= j2 < FP.shape[1]: PROT[k2, j2] = True
    # 설치 기록에 없는 바람 기둥 신전 덩어리(14-1, x4833–5286 z1641–1938)도 보호(14-3 검토 지적: 서쪽 큰 계단 35칸이 지워졌음)
    tx = np.arange(V.shape[2]) + vx; tz = np.arange(V.shape[1]) + vz
    PROT |= ((tz[:, None] >= 1641) & (tz[:, None] <= 1938)) & ((tx[None, :] >= 4833) & (tx[None, :] <= 5286))
    near &= ~nd.binary_dilation(PROT, iterations=2)
    for y in range(foot - 4, foot + 4):
        m = stp[V[y + 64]] & near
        V[y + 64][m] = GR
        rem += int(m.sum())
    # 2) 땅 다듬기
    N = io.REG.names
    nat = np.array([n in NATS for n in N]); op = np.array([n in OPENS or n.endswith('_leaves') for n in N])
    solid = ~op[V]
    top = (383 - np.argmax(solid[::-1], 0)) - 64
    tb = np.take_along_axis(V, (top + 64)[None], 0)[0]
    natcol = nat[tb]
    F1 = nd.binary_dilation(FP, iterations=1)
    d = nd.distance_transform_edt(~F1)
    ring = (d >= 2) & (d <= 8) & natcol & (np.abs(top - (foot - 1)) <= 10)
    w = ring.astype(np.float32) + F1 * 0.25
    hv = np.where(ring, top, 0).astype(np.float32) + F1 * 0.25 * (foot - 1)
    H = nd.gaussian_filter(hv, 4.0) / np.maximum(nd.gaussian_filter(w, 4.0), 1e-3)
    H = np.round(H).astype(np.int32)
    work = F1 | ((d > 0) & (d <= 2))
    above = np.take_along_axis(V, np.clip(top + 65, 0, 383)[None], 0)[0]       # 둘레 땅 위 식물 밀도·종류를 그대로 따름
    rp = above[ring & (np.array([n == 'grass_block' for n in N])[tb])]
    plants = rp[np.array([n not in ('air', 'cave_air') for n in N])[rp]] if len(rp) else rp
    pf = len(plants) / max(len(rp), 1)
    filled = cut = 0
    for k, j in zip(*np.nonzero(work)):
        col = V[:, k, j]; t = int(top[k, j]); h = int(H[k, j])
        if not natcol[k, j] and not F1[k, j]: continue                    # 둘레 인공 칸 그대로
        # 밑이 6칸 넘게 빈 열(절벽 밖 받침 자리)은 그대로
        if h > t:
            yy = t + 64
            if h - t > 8: continue
            col[yy:h + 64] = DIRT; col[yy] = DIRT if yy > 0 else col[yy]
            col[h + 64] = GR; filled += h - t
        elif h < t:
            if not nat[col[t + 64]]: continue
            for y in range(t + 64, h + 64, -1):
                if nat[col[y]]: col[y] = AIR; cut += 1
                else: break
            if N[col[h + 64]] in ('dirt', 'stone', 'andesite', 'coarse_dirt', 'gravel', 'rooted_dirt'): col[h + 64] = GR
        else:
            if N[col[h + 64]] == 'dirt': col[h + 64] = GR
        if N[col[h + 64]] == 'grass_block' and N[col[h + 65]] in ('air', 'cave_air') and len(plants) and rng.random() < pf and N[plants[0]] not in ('tall_grass', 'large_fern'):
            pv = plants[int(rng.integers(len(plants)))]
            if not N[pv].startswith(('tall_', 'large_')) and N[pv] not in ('sunflower', 'lilac', 'rose_bush', 'peony'): col[h + 65] = pv
    # 남은 건물 블록(설계에 없는 장식·이웃 겹침)은 건드리지 않음 — 걷은 뒤 상자 안 인공 블록 수만 셈
    N = io.REG.names
    artl = np.array([not (n in NATS or n in OPENS or n.endswith(('_leaves', '_log', '_wood')) or n in ('water', 'lava', 'ice', 'packed_ice')) for n in N])
    left = int((artl[V[foot + 64 - 4:]] & F1[None]).sum())                 # 발-4 위만(땅속 광석 뺌)
    D = V != V0
    per.append(dict(기록=i, 이름=e['label'][1], 설계도=stem, 기준=A, 걷은칸=rem, 메움=filled, 깎음=cut, 남은인공칸=left, 바뀐칸=int(D.sum())))
    log(per[-1])
    st['걷은칸'] += rem; st['메움'] += filled; st['깎음'] += cut; st['남은인공칸'] += left
    if DOWRITE and D.any(): L.write_box(V, V0, (vx, vz), base=BASE, log=lambda *a: None)
# 3) 설치 기록
LOG2 = [e for i, e in enumerate(LOG) if i not in set(TARGET)]
st['기록_전'] = len(LOG); st['기록_후'] = len(LOG2)
if DOWRITE:
    root['data'][1]['contents'][1]['s'][1]['log'] = (9, (10, LOG2))
    F.write_bytes(gzip.compress(io.serialize(fname, root)))
    _, r2 = io.parse(gzip.decompress(F.read_bytes())); log('기록 다시 읽음', len(r2['data'][1]['contents'][1]['s'][1]['log'][1][1]))
json.dump(dict(합계=dict(st), 건물별=per), open(WS/f'QA/14-3/바람걷기_{MODE}{"_작업본" if "base" in ARG else ""}.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1, default=str)
log('끝', dict(st))
