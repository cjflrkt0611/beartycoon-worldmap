"""k2_흔적틈_z9.py 복사본: 테두리 낙하 8칸↑ 자리만 찍음(읽기만)"""
"""흔적·틈 독립 검토(읽기만). 정본을 직접 읽고 구역 칠 8판 → 흔적·틈 <판> 순서로 얹은 '후' 상태를 내 방식으로 만들어 잰다.
python -I -X utf8 k2_흔적틈.py <판> → k2_<판>.json
- 목록 '전' 대조(구역 칠 몫 따로), 같은 칸 두 번, 상태 문자열(26.2 jar blockstates + 세계 팔레트 속성)
- 흔적마다: 뜬 덩어리(6연결, 바뀐 칸이 든 것), 식물 받침, 두 칸 식물 반쪽, 모래·자갈 매달림
- 틈마다: 걸어 들어가기/나오기(한 칸 오르기, 내리기 1칸만 / 3칸까지), 머리 위 2칸, 물·용암, 지하 공기 뚫림, 낙하 높이, 방 지붕, 랜턴, 기둥·벽 남음, 벽 수직
- 둘레: 길·나무·물·인공·설치 상자·소재 상자 거리, 배치 무늬(최근접 이웃, Clark-Evans, 한 줄 3개), 같은 모양 복사"""
import sys, json, math, gzip, os, zipfile, collections
sys.dont_write_bytecode = True
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
SRC = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Source'); sys.path.insert(0, str(SRC))
import b31_io as io, b94_lib as L
HERE = Path(__file__).parent; TT = HERE.parent.parent; ZO = TT.parent / '구역칠'
V = sys.argv[1] if len(sys.argv) > 1 else '4'
ZP = json.load(open(ZO / 'plan_구역칠_9.json', encoding='utf8'))['칸']
TP = json.load(open(TT / f'plan_흔적틈_{V}.json', encoding='utf8'))['칸']
PL = json.load(open(TT / f'자리_{V}.json', encoding='utf8'))
R = np.load(HERE / 'k1_판독.npz'); OX, OZ = [int(v) for v in R['origin']]; H, W = R['gy'].shape
res = dict(판=V, 칸=len(TP))
def nm(s): return s.split('[')[0].split(':')[-1]
def full(s): return s if ':' in s.split('[')[0] else 'minecraft:' + s
# ---------------- 1. 같은 칸 두 번, 구역 칠과 겹침
dup = collections.Counter((c['x'], c['y'], c['z']) for c in TP)
res['같은칸_두번'] = sum(1 for v in dup.values() if v > 1)
zmap = {(c['x'], c['y'], c['z']): c for c in ZP}
over = [c for c in TP if (c['x'], c['y'], c['z']) in zmap]
res['구역칠과_겹친칸'] = len(over)
res['겹친칸_전=구역칠후'] = sum(1 for c in over if c['전'] == zmap[(c['x'], c['y'], c['z'])]['후'] or ('[' not in c['전'] and nm(c['전']) == nm(zmap[(c['x'], c['y'], c['z'])]['후'])))
res['겹친칸_예'] = [[c['x'], c['y'], c['z'], c['전'], c['후'], c['왜']] for c in over[:9]]
# ---------------- 2. 정본 읽기(청크 캐시) → '전' 대조
cache = {}
def chunk(cx, cz):
    k = (cx, cz)
    if k not in cache:
        raw = (L.AR / f'r.{cx >> 5}.{cz >> 5}.mca').read_bytes(); pl = io.payload(raw, (cz & 31) * 32 + (cx & 31))
        cache[k] = io.chunk_volume(io.parse(pl)[1]) if pl else None
    return cache[k]
def world(x, y, z):
    v = chunk(x >> 4, z >> 4); return io.REG.keys[v[y + 64, z & 15, x & 15]]
mis = collections.Counter(); mis_ex = []
for c in TP:
    cur = world(c['x'], c['y'], c['z']); key = (c['x'], c['y'], c['z'])
    if key in zmap:
        zc = zmap[key]; ok_z = cur == full(zc['전']) or ('[' not in zc['전'] and nm(cur) == nm(zc['전']))
        ok_t = c['전'] == zc['후'] or ('[' not in c['전'] and nm(c['전']) == nm(zc['후']))
        if not (ok_z and ok_t): mis['구역칠몫_안맞음'] += 1; mis_ex.append([*key, cur, c['전'], zc['후']])
        else: mis['구역칠몫_맞음'] += 1
        continue
    w = c['전']
    if w == '*': mis['별표'] += 1; continue
    ok = cur == full(w) or ('[' not in w and nm(cur) == nm(w))
    mis['맞음' if ok else '안맞음'] += 1
    if not ok and len(mis_ex) < 12: mis_ex.append([*key, cur, w])
res['전_대조'] = dict(mis); res['전_안맞음_예'] = mis_ex[:12]
res['후_같은_전(아무것도안바뀜)'] = sum(1 for c in TP if full(c['후']) == world(c['x'], c['y'], c['z']) and (c['x'], c['y'], c['z']) not in zmap)
# ---------------- 3. 상태 문자열
JAR = zipfile.ZipFile(os.path.expandvars(r'%APPDATA%\.minecraft\versions\26.2\26.2.jar'))
props = {}
for p in JAR.namelist():
    if p.startswith('assets/minecraft/blockstates/') and p.endswith('.json'):
        b = p.split('/')[-1][:-5]; d = json.loads(JAR.read(p)); pr = collections.defaultdict(set)
        for k in d.get('variants', {}):
            for kv in k.split(','):
                if '=' in kv: a, v_ = kv.split('='); pr[a].add(v_)
        def walk(w):
            if isinstance(w, dict):
                for a, v_ in w.items():
                    if a in ('OR', 'AND'): [walk(x) for x in v_]
                    else: pr[a].update(str(v_).split('|'))
        for part in d.get('multipart', []):
            if 'when' in part: walk(part['when'])
        props[b] = pr
TAG = lambda t: set(x.split(':')[-1] for x in json.loads(JAR.read(f'data/minecraft/tags/block/{t}.json'))['values'] if not x.startswith('#'))
def tagx(t):
    d = json.loads(JAR.read(f'data/minecraft/tags/block/{t}.json'))['values']; s = set()
    for x in d:
        if x.startswith('#'): s |= tagx(x[1:].split(':')[-1])
        else: s.add(x.split(':')[-1])
    return s
SUP_VEG = tagx('supports_vegetation') if 'data/minecraft/tags/block/supports_vegetation.json' in JAR.namelist() else tagx('dirt') | {'farmland'}
SUP_DRY = tagx('supports_dry_vegetation') if 'data/minecraft/tags/block/supports_dry_vegetation.json' in JAR.namelist() else SUP_VEG
bad_state = []; state_kinds = collections.Counter(c['후'] for c in TP)
world_props = collections.defaultdict(set)
for k in io.REG.keys:
    if '[' in k: world_props[nm(k)].add(tuple(sorted(kv.split('=')[0] for kv in k[:-1].split('[', 1)[1].split(','))))
for s in state_kinds:
    b = nm(s)
    if b not in props and b not in ('air', 'cave_air'): bad_state.append([s, '이름 없음']); continue
    if '[' in s:
        kv = dict(x.split('=') for x in s[:-1].split('[', 1)[1].split(','))
        for a, v_ in kv.items():
            if a in props.get(b, {}) and v_ not in props[b][a]: bad_state.append([s, f'{a}={v_} 값 없음'])
            elif a not in props.get(b, {}) and a != 'waterlogged': bad_state.append([s, f'{a} 속성 jar에 안 보임'])
        if world_props.get(b) and tuple(sorted(kv)) not in world_props[b]: bad_state.append([s, f'세계 팔레트 속성묶음과 다름 {sorted(world_props[b])[:2]}'])
res['상태문자열_종류'] = len(state_kinds); res['상태문자열_문제'] = bad_state
res['후_블록이름'] = collections.Counter(nm(c['후']) for c in TP).most_common(40)
res['자작·길·흙길_후'] = sum(1 for c in TP if 'birch' in c['후'] or nm(c['후']) == 'dirt_path')
# ---------------- 4. 상자 단위 '후' 만들기
PASS = {'air', 'cave_air', 'void_air', 'short_grass', 'tall_grass', 'fern', 'large_fern', 'bush', 'leaf_litter', 'short_dry_grass', 'tall_dry_grass', 'dead_bush',
        'pale_moss_carpet', 'moss_carpet', 'dandelion', 'poppy', 'red_tulip', 'orange_tulip', 'white_tulip', 'pink_tulip', 'wildflowers', 'cornflower', 'oxeye_daisy',
        'azure_bluet', 'allium', 'firefly_bush', 'pink_petals', 'lily_of_the_valley', 'sunflower', 'lilac', 'rose_bush', 'peony', 'open_eyeblossom', 'closed_eyeblossom',
        'snow', 'vine', 'glow_lichen', 'sweet_berry_bush', 'torchflower', 'cactus_flower', 'short_dry_grass', 'resin_clump'}
PLANT = PASS - {'air', 'cave_air', 'void_air', 'snow', 'vine', 'glow_lichen', 'resin_clump'}
DRY = {'short_dry_grass', 'tall_dry_grass', 'dead_bush'}
LIQ = {'water', 'lava'}; GRAV = {'sand', 'red_sand', 'gravel', 'suspicious_sand', 'suspicious_gravel'}
ALLP = ZP + TP
def build(x0, z0, x1, z1, y0, y1):
    """A0(정본), A1(구역 칠 → 흔적·틈) 이름 배열, 바뀐 칸 마스크, 상태 문자열 배열"""
    Vb, (X0, Z0) = L.read_box(x0, z0, x1, z1)
    ids = Vb[y0 + 64:y1 + 65, z0 - Z0:z1 - Z0 + 1, x0 - X0:x1 - X0 + 1]
    K = np.array(io.REG.keys, dtype=object)
    S0 = K[ids]; S1 = S0.copy()
    for plan in (ZP, TP):
        for c in plan:
            if x0 <= c['x'] <= x1 and z0 <= c['z'] <= z1 and y0 <= c['y'] <= y1: S1[c['y'] - y0, c['z'] - z0, c['x'] - x0] = full(c['후'])
    f = np.vectorize(nm, otypes=[object])
    return S0, S1, f(S0).astype(str), f(S1).astype(str)
def checks(S0, S1, N0, N1, onlychg=None):
    chg = S0 != S1 if onlychg is None else onlychg
    pas1 = np.isin(N1, list(PASS)); liq1 = np.isin(N1, list(LIQ)); sol1 = ~pas1 & ~liq1
    sol0 = ~np.isin(N0, list(PASS)) & ~np.isin(N0, list(LIQ))
    out = {}
    # 뜬 덩어리: 6연결, 상자 테두리에 닿지 않는 것, 바뀐 칸이 든 것만, 전에는 뜨지 않던 것
    st = nd.generate_binary_structure(3, 1)
    def floating(sol):
        lab, n = nd.label(sol, structure=st)
        edge = set(np.unique(np.concatenate([lab[0].ravel(), lab[:, 0].ravel(), lab[:, -1].ravel(), lab[:, :, 0].ravel(), lab[:, :, -1].ravel()]))) | {0}
        return lab, [i for i in range(1, n + 1) if i not in edge]
    lab1, fl1 = floating(sol1)
    lab0, fl0 = floating(sol0)
    fl_set0 = set(map(tuple, np.argwhere(np.isin(lab0, fl0)))) if fl0 else set()
    newfl = []
    for i in fl1:
        m = lab1 == i
        if not (m & chg).any(): continue
        p = np.argwhere(m)
        if all(tuple(q) in fl_set0 for q in p[:50]): continue
        newfl.append([int(m.sum()), [int(v) for v in p[0]], sorted(set(N1[m].tolist()))[:4]])
    out['뜬덩어리'] = newfl
    # 식물 받침(바뀐 칸 또는 그 밑이 바뀐 칸)
    below = np.zeros_like(N1); below[1:] = N1[:-1]; below[0] = 'stone'
    chgb = chg.copy(); chgb[1:] |= chg[:-1]
    plant = np.isin(N1, list(PLANT)) & chgb
    bad = []
    for y, z, x in np.argwhere(plant):
        n, b = N1[y, z, x], below[y, z, x]
        s = S1[y, z, x]
        if n == 'pale_moss_carpet' or n == 'moss_carpet': ok = b not in PASS and b not in LIQ
        elif 'half=upper' in s: ok = b == n
        elif n in DRY: ok = b in SUP_DRY
        else: ok = b in SUP_VEG
        if not ok: bad.append([n, b, int(y), int(z), int(x)])
    out['식물받침_문제'] = bad[:20]; out['식물받침_문제수'] = len(bad)
    # 두 칸 식물 반쪽
    half = 0
    for y, z, x in np.argwhere(np.char.find(S1.astype(str), 'half=lower') >= 0 & True):
        if np.isin(N1[y, z, x], ['tall_grass', 'large_fern', 'sunflower', 'lilac', 'rose_bush', 'peony', 'tall_seagrass']) and (y + 1 >= N1.shape[0] or N1[y + 1, z, x] != N1[y, z, x]) and (chg[y, z, x] or (y + 1 < N1.shape[0] and chg[y + 1, z, x])): half += 1
    out['두칸식물_반쪽'] = half
    # 모래·자갈 매달림(새로 생긴 것)
    g1 = np.isin(N1, list(GRAV)); hang1 = np.zeros_like(g1); hang1[1:] = g1[1:] & (pas1[:-1] | liq1[:-1])
    g0 = np.isin(N0, list(GRAV)); pas0 = np.isin(N0, list(PASS)); hang0 = np.zeros_like(g0); hang0[1:] = g0[1:] & pas0[:-1]
    out['모래자갈_매달림_새로'] = int((hang1 & ~hang0).sum())
    # 랜턴 받침
    lan = np.argwhere(N1 == 'lantern'); out['랜턴'] = []
    for y, z, x in lan:
        out['랜턴'].append(dict(밑=str(below[y, z, x]), 위=str(N1[y + 1, z, x]) if y + 1 < N1.shape[0] else '-', yzx=[int(y), int(z), int(x)]))
    return out, pas1, liq1, sol1, chg
# ---------------- 5. 흔적
tr_res = []; shapes = collections.defaultdict(list)
byw = collections.defaultdict(list)
for c in TP: byw[c['왜'].split(' 위 ')[0] if c['왜'].startswith('흔적') else c['왜']].append(c)
for t in PL['흔적']:
    cl = [c for c in TP if c['왜'].startswith(f"흔적 {t['번호']} ")]
    xs = [c['x'] for c in cl]; zs = [c['z'] for c in cl]; ys = [c['y'] for c in cl]
    x0, x1, z0, z1 = min(xs) - 6, max(xs) + 6, min(zs) - 6, max(zs) + 6; y0, y1 = min(ys) - 8, max(ys) + 6
    S0, S1, N0, N1 = build(x0, z0, x1, z1, y0, y1)
    o, pas1, liq1, sol1, chg = checks(S0, S1, N0, N1)
    placed = [c for c in cl if nm(c['후']) not in ('air',) and not c['왜'].endswith('정리')]
    above_ground = 0
    for c in placed:
        if N0[c['y'] - y0, c['z'] - z0, c['x'] - x0] in PASS: above_ground += 1
    top = max(c['y'] for c in placed) - t['땅']
    foot = len({(c['x'], c['z']) for c in placed})
    tr_res.append(dict(번호=t['번호'], 종류=t['종류'], x=t['x'], z=t['z'], 칸=len(cl), 땅위칸=above_ground, 높이=top, 바닥넓이=foot, **{k: v for k, v in o.items() if v}))
    # 모양 비교용(가운데 기준 상대 + 이름)
    shapes[t['종류']].append(frozenset((c['x'] - t['x'], c['y'] - t['땅'], c['z'] - t['z'], nm(c['후'])) for c in placed))
res['흔적'] = tr_res
res['흔적_뜬덩어리_합'] = sum(len(t.get('뜬덩어리', [])) for t in tr_res)
res['흔적_식물받침문제_합'] = sum(t.get('식물받침_문제수', 0) for t in tr_res)
res['흔적_땅위칸'] = [min(t['땅위칸'] for t in tr_res), int(np.median([t['땅위칸'] for t in tr_res])), max(t['땅위칸'] for t in tr_res)]
def rots(s):
    out = []
    for r in range(4):
        q = set()
        for dx, dy, dz, n in s:
            for _ in range(r): dx, dz = -dz, dx
            q.add((dx, dy, dz, n))
        out.append(frozenset(q))
    return out
same = []
for k, lst in shapes.items():
    for i in range(len(lst)):
        for j in range(i + 1, len(lst)):
            best = max(len(a & lst[j]) / max(1, len(a | lst[j])) for a in rots(lst[i]))
            if best > 0.6: same.append([k, i, j, round(best, 2)])
res['같은모양_쌍(겹침60%↑)'] = same
# ---------------- 6. 틈
cr_res = []
BIG = []
for ci in PL['틈']:
    if '방중심' not in ci: continue
    cl = [c for c in TP if c['왜'] == ci['이름']]
    xs = [c['x'] for c in cl]; zs = [c['z'] for c in cl]; ys = [c['y'] for c in cl]
    x0, x1, z0, z1 = min(xs) - 10, max(xs) + 10, min(zs) - 10, max(zs) + 10; y0, y1 = min(ys) - 8, max(ys) + 8
    S0, S1, N0, N1 = build(x0, z0, x1, z1, y0, y1)
    o, pas1, liq1, sol1, chg = checks(S0, S1, N0, N1)
    pas0 = np.isin(N0, list(PASS)); liq0 = np.isin(N0, list(LIQ))
    newair = pas1 & ~pas0
    Yn, Zn, Xn = N1.shape
    # 지면 높이(전): 열마다 맨 위 단단한 칸
    sol0 = ~pas0 & ~liq0
    top0 = np.where(sol0.any(0), Yn - 1 - np.argmax(sol0[::-1], 0), -1)
    top1 = np.where(sol1.any(0), Yn - 1 - np.argmax(sol1[::-1], 0), -1)
    carvedcol = newair.any(0)
    # 지하 공기 뚫림: 새 공기 칸과 6방향으로 닿는 '전' 공기 칸 중 그 열 지면 아래 3칸↓
    dil = nd.binary_dilation(newair, structure=nd.generate_binary_structure(3, 1)) & ~newair
    yy = np.arange(Yn)[:, None, None]
    under = pas0 & (yy < (top0[None] - 2))
    o['지하공기_닿음칸'] = int((dil & under).sum())
    if o['지하공기_닿음칸']:
        lab, n = nd.label(under, structure=nd.generate_binary_structure(3, 1)); ids = np.unique(lab[dil & under]); ids = ids[ids > 0]
        o['지하공기_덩어리크기'] = sorted([int((lab == i).sum()) for i in ids], reverse=True)[:6]
    o['물용암_새공기옆'] = int((dil & (liq0 | liq1)).sum())
    o['물용암_3칸안'] = int((nd.binary_dilation(newair, iterations=3) & (liq0 | liq1)).sum())
    # 걷기
    stand = np.zeros(N1.shape, bool); stand[1:-1] = pas1[1:-1] & ~liq1[1:-1] & pas1[2:] & ~liq1[2:] & sol1[:-2]
    def bfs(starts, maxdrop):
        seen = np.zeros(N1.shape, bool); q = collections.deque()
        for p in starts: seen[p] = True; q.append(p)
        while q:
            y, z, x = q.popleft()
            for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                zz, xx = z + b, x + a
                if not (0 <= zz < Zn and 0 <= xx < Xn): continue
                for dy in [1] + list(range(0, -maxdrop - 1, -1)):
                    ty = y + dy
                    if not (1 <= ty < Yn - 1) or not stand[ty, zz, xx] or seen[ty, zz, xx]: continue
                    if dy == 1 and not (y + 2 < Yn and pas1[y + 2, z, x]): continue
                    if dy < 0 and not all(pas1[k, zz, xx] for k in range(ty, min(Yn, y + 2))): continue
                    seen[ty, zz, xx] = True; q.append((ty, zz, xx)); break
        return seen
    sx, sy, sz = ci['비탈시작']; rx, ry, rz = ci['방중심']
    # 바깥 시작: 비탈 시작에서 6칸 안, 새 공기 열이 아닌 땅 위
    starts = [(int(top1[z, x]) + 1, z, x) for z in range(max(0, sz - z0 - 6), min(Zn, sz - z0 + 7)) for x in range(max(0, sx - x0 - 6), min(Xn, sx - x0 + 7))
              if not carvedcol[z, x] and top1[z, x] > 0 and top1[z, x] + 1 < Yn - 1 and stand[top1[z, x] + 1, z, x]]
    room_xz = [(z, x) for z in range(rz - z0 - 2, rz - z0 + 3) for x in range(rx - x0 - 2, rx - x0 + 3)]
    for md in (1, 3):
        s1 = bfs(starts, md)
        reach_room = any(s1[:, z, x].any() for z, x in room_xz)
        o[f'방까지(내리기{md}칸까지)'] = bool(reach_room)
    # 나오기: 방 바닥에서 시작, 내리기 1칸 → 바깥 땅(새 공기 아닌 열, 전 지면+1)
    rs = [(int(y), z, x) for z, x in room_xz for y in np.nonzero(stand[:, z, x])[0] if y <= ry - y0 + 1]
    s2 = bfs(rs, 1)
    outside = np.zeros(N1.shape, bool)
    for z in range(Zn):
        for x in range(Xn):
            if not carvedcol[z, x] and top1[z, x] > 0 and top1[z, x] + 1 < Yn: outside[top1[z, x] + 1, z, x] = True
    o['방에서_바깥땅으로(오르기1칸)'] = bool((s2 & outside).any())
    o['방바닥_설칸'] = len(rs)
    # 낙하 높이: 바깥 땅 칸 옆의 판 열 바닥까지
    drops = []
    floor1 = np.full((Zn, Xn), -1)
    for z, x in zip(*np.nonzero(carvedcol)):
        col = newair[:, z, x]; lo = int(np.argmax(col)); floor1[z, x] = lo - 1
    for z, x in zip(*np.nonzero(carvedcol)):
        for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            zz, xx = z + b, x + a
            if 0 <= zz < Zn and 0 <= xx < Xn and not carvedcol[zz, xx] and top1[zz, xx] > 0:
                # 그 판 열이 하늘로 트였는지(지면 칸까지 새 공기/공기)
                if pas1[top1[zz, xx]:, z, x].all():
                    drops.append(int(top1[zz, xx] - floor1[z, x]))
                    if drops[-1] >= 8: BIG.append([ci['이름'][:3], int(xx + x0), int(top1[zz, xx] + y0 + 1), int(zz + z0), drops[-1], int(x + x0), int(z + z0), int(top1[z, x] + y0), int(floor1[z, x] + y0)])
    drops = np.array(drops) if drops else np.array([0])
    o['낙하높이_최대'] = int(drops.max()); o['낙하_4칸이상_테두리칸'] = int((drops >= 4).sum()); o['낙하_10칸이상_테두리칸'] = int((drops >= 10).sum()); o['테두리칸'] = len(drops)
    # 하늘로 트인 판 열 비율, 방 지붕
    skyopen = np.array([pas1[floor1[z, x] + 1:, z, x].all() for z, x in zip(*np.nonzero(carvedcol))])
    o['판열_하늘트임_비율'] = round(float(skyopen.mean()), 3)
    rcol = [(z, x) for z in range(rz - z0 - 3, rz - z0 + 4) for x in range(rx - x0 - 3, rx - x0 + 4) if carvedcol[z, x]]
    roof = []
    for z, x in rcol:
        hi = int(Yn - 1 - np.argmax(newair[::-1, z, x])); th = int(sol1[hi + 1:, z, x].sum()); roof.append(th)
    o['방위_지붕두께(가운데7x7)'] = [min(roof), max(roof)] if roof else None
    # 벽 수직: 판 열 넓이를 높이별로(바닥 근처 vs 지면 근처)
    area_by_y = newair.sum((1, 2))
    gl = int(np.median(top0[carvedcol]))
    o['판넓이_지면아래2칸'] = int(area_by_y[max(0, gl - 2)]); o['판넓이_지면아래6칸'] = int(area_by_y[max(0, gl - 6)]); o['판넓이_지면아래10칸'] = int(area_by_y[max(0, gl - 10)])
    # 남은 기둥·얇은 벽: 판 발자국 안의 구멍, 양쪽이 판인 한 칸 열
    fp = carvedcol; holes = nd.binary_fill_holes(fp) & ~fp
    hl, hn = nd.label(holes); o['발자국안_남은기둥'] = [int(v) for v in np.bincount(hl.ravel())[1:]] if hn else []
    thin = (~fp[1:-1, 1:-1]) & ((fp[1:-1, :-2] & fp[1:-1, 2:]) | (fp[:-2, 1:-1] & fp[2:, 1:-1]))
    o['양쪽판_한칸열'] = int(thin.sum())
    # 테두리 거친 흙 점: 새 거친 흙 4연결 1–3칸 조각
    gtop = np.zeros((Zn, Xn), object)
    nc = np.zeros((Zn, Xn), bool)
    for c in cl:
        if nm(c['후']) == 'coarse_dirt': nc[c['z'] - z0, c['x'] - x0] = True
    lab, n = nd.label(nc); szs = np.bincount(lab.ravel())[1:]
    o['테두리거친흙_조각'] = int(n); o['테두리거친흙_1to3칸조각'] = int((szs <= 3).sum()) if n else 0
    o['랜턴수'] = len(o.get('랜턴', []))
    o['파낸열'] = int(carvedcol.sum()); o['새공기칸'] = int(newair.sum())
    cr_res.append(dict(이름=ci['이름'], 비탈시작=ci['비탈시작'], 방중심=ci['방중심'], 상자=[x0, y0, z0], **o))
res['틈'] = cr_res; print('BIG', json.dumps(BIG, ensure_ascii=False)); sys.exit(0)
# ---------------- 7. 둘레 거리(바뀐 열)
chg2 = np.zeros((H, W), bool); kind_col = {}
for c in TP:
    zi, xi = c['z'] - OZ, c['x'] - OX
    if 0 <= zi < H and 0 <= xi < W: chg2[zi, xi] = True
near = {}
for k, f in (('길', 'f_path'), ('물', 'f_wat'), ('나무', 'f_tree'), ('인공', 'f_art')):
    d = nd.distance_transform_edt(~R[f]); near[k] = {f'{r}칸안': int((chg2 & (d <= r)).sum()) for r in (0, 1, 3, 6)}
    zs, xs = np.nonzero(chg2 & (d <= 3))
    near[k]['예'] = [[int(x + OX), int(z + OZ)] for z, x in list(zip(zs, xs))[:5]]
res['둘레_바뀐열'] = near
W_ = Path(os.environ['APPDATA']) / '.minecraft/saves/BearTycoon_W07_건축배치'
_, root = io.parse(gzip.decompress((W_ / 'data/bt_place/command_storage.dat').read_bytes()))
log = root['data'][1]['contents'][1]['s'][1]['log'][1][1]
boxes = []
for e in log:
    bx = e['box'][1]; a, b_, c_, d_ = (io.gint(bx, k) for k in ('x1', 'z1', 'x2', 'z2'))
    boxes.append((str(e['label'][1]), min(a, c_), min(b_, d_), max(a, c_), max(b_, d_)))
LMB = [(d['이름'], d['x1'], d['z1'], d['x2'], d['z2']) for d in json.load(open(ZO / '소재자리.json', encoding='utf8'))]
LM = {'성문': (2401, 2557), '영묘': (2134, 2722), '거상': (1421, 2633), '그루터기': (1848, 2348), '큰구멍': (3230, 2324)}
pts_all = [(c['x'], c['z']) for c in TP]
def boxdist(x, z, b): return math.hypot(max(b[1] - x, 0, x - b[3]), max(b[2] - z, 0, z - b[4]))
res['설치상자_8칸안_바뀐칸'] = sum(1 for x, z in pts_all if any(boxdist(x, z, b) <= 8 for b in boxes))
res['설치상자_최소거리'] = round(min(boxdist(x, z, b) for x, z in set(pts_all) for b in boxes), 1)
# 흔적·틈마다 가장 가까운 소재·설치 상자·랜드마크
near_obj = []
for t in PL['흔적'] + [dict(번호=c['이름'], 종류='틈', x=c['비탈시작'][0], z=c['비탈시작'][2]) for c in PL['틈'] if '비탈시작' in c] + [dict(번호=c['이름'] + '방', 종류='틈방', x=c['방중심'][0], z=c['방중심'][2]) for c in PL['틈'] if '방중심' in c]:
    d1 = min((boxdist(t['x'], t['z'], b), b[0]) for b in boxes); d2 = min((boxdist(t['x'], t['z'], b), b[0]) for b in LMB)
    d3 = min((math.hypot(t['x'] - a, t['z'] - b), k) for k, (a, b) in LM.items())
    near_obj.append([t['번호'], t['종류'], round(d1[0]), d1[1], round(d2[0]), d2[1], round(d3[0]), d3[1]])
res['가까운_설치·소재·랜드마크(거리)'] = near_obj
res['설치상자30칸안_흔적'] = [n for n in near_obj if n[2] < 30 or n[4] < 30]
# ---------------- 8. 배치 무늬
P = np.array([(t['x'], t['z']) for t in PL['흔적']], float)
D = np.hypot(P[:, None, 0] - P[None, :, 0], P[:, None, 1] - P[None, :, 1]); np.fill_diagonal(D, 1e9)
nn = D.min(1)
area = (3850 - 1400) * (2900 - 1850)
ce = nn.mean() / (0.5 / math.sqrt(len(P) / area))
res['배치'] = dict(최근접_최소=round(nn.min()), 최근접_중앙=round(float(np.median(nn))), 최근접_최대=round(nn.max()), 변동계수=round(float(nn.std() / nn.mean()), 2),
                  ClarkEvans_R=round(ce, 2))
# 같은 간격(최근접 거리 5칸 안에 몰린 쌍 수), 한 줄 3개(가운데 점이 양 끝 직선에서 4칸 안, 간격비 0.8–1.25)
hist = np.histogram(nn, bins=range(60, 320, 10))[0]
res['배치']['최근접_10칸구간_최다'] = int(hist.max())
lines = []
n_ = len(P)
for i in range(n_):
    for j in range(n_):
        for k in range(n_):
            if len({i, j, k}) < 3 or not (i < k): continue
            a, b, c = P[i], P[j], P[k]
            if D[i, j] > 300 or D[j, k] > 300: continue
            ab, bc = D[i, j], D[j, k]
            if not (0.8 < ab / bc < 1.25): continue
            v = c - a; L_ = np.hypot(*v)
            if L_ < 1: continue
            off = abs(v[0] * (b - a)[1] - v[1] * (b - a)[0]) / L_
            if off < 4 and np.dot(b - a, v) > 0 and np.dot(c - b, v) > 0: lines.append([PL['흔적'][i]['번호'], PL['흔적'][j]['번호'], PL['흔적'][k]['번호'], round(ab), round(bc), round(off, 1)])
res['배치']['한줄3개_같은간격'] = lines
# x·z 좌표 나머지(격자 흔적)
res['배치']['x끝자리_3의배수비율'] = round(float(((P[:, 0] % 3) == (P[0, 0] % 3)).mean()), 2)
res['배치']['z끝자리_3의배수비율'] = round(float(((P[:, 1] % 3) == (P[0, 1] % 3)).mean()), 2)
# 300칸 칸별 개수(몰림·빈 곳)
cnt = collections.Counter((int((x - 1400) // 350), int((z - 1850) // 350)) for x, z in P)
grid = [[cnt.get((i, j), 0) for i in range(7)] for j in range(3)]
res['배치']['350칸칸별개수(행=z)'] = grid
json.dump(res, open(HERE / f'k2b_{V}.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1, default=lambda o: o.item() if hasattr(o, 'item') else str(o))
print(json.dumps({k: v for k, v in res.items() if k not in ('흔적', '가까운_설치·소재·랜드마크(거리)')}, ensure_ascii=False, default=str)[:6000])
