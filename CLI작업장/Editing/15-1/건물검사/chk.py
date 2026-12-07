"""건물 하나씩 검사(읽기만). python -I -X utf8 chk.py <id...>|all [shard=i/n]
결과: res/<id>.json(문제·제안), res/<id>_mask.npy(건물 칸 좌표)."""
import sys, os, json, time, traceback, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
import rules

LIST = json.load(open(OUT/'건물목록.json', encoding='utf8'))['건물']
RES = OUT/'res'; RES.mkdir(exist_ok=True)
_INST = None


def inst():
    global _INST
    if _INST is None:
        import importlib.util
        spec = importlib.util.spec_from_file_location('inst', WS/'Source/15-0_가운데들설치.py')
        av = sys.argv; sys.argv = ['x', 'none', '__nothing__']
        _INST = importlib.util.module_from_spec(spec); spec.loader.exec_module(_INST); sys.argv = av
    return _INST


def design_of(b):
    """(xyz 절대, 이름, 공기, 기준 y, 설명) 또는 None(일반 마스크)."""
    if b['종류'] if '종류' in b else None: pass
    k = b.get('종류', 'tpl')
    if k == 'tpl':
        if b['big2x']: return None
        C = []
        for n in b['후보'] or [b['n']]:
            for rr in [b['r']] + [q for q in range(4) if q != b['r']]:
                t = tpl_cells(n, rr, b['m'] if b['m'] in (0, 1) else 0)
                if t is None: continue
                xyz, nm, ai = t
                C.append((xyz + np.array([b['x'], b['y'], b['z']]), nm, ai, b['y'], f'구조타일 {n} r{rr}{" 거울" if b["m"] else ""}'))
        for st in b.get('stem') or []:
            if (SCH/f'{st}.schem').exists():
                for rr in [b['r']] + [q for q in range(4) if q != b['r']]:
                    xyz, nm, ai = schem_cells(st, (b['x'], b['y'], b['z']), rr)
                    C.append((xyz, nm, ai, b['y'], f'설계도 {st} R{rr}'))
        return C or None
    if k == 'schem':
        xyz, nm, ai = schem_cells(b['stem'], b['A'], b['R'])
        return [(xyz, nm, ai, b['A'][1], f'설계도 {b["stem"]} R{b["R"]}')]
    if k == 'cen':
        I = inst(); cells = I.design(b['key'], b['R'])
        xyz = np.array([(b['x'] + c[0], c[1], b['z'] + c[2]) for c in cells]); nm = np.array([c[3] for c in cells], dtype=object)
        ai = np.array([c[3] in AIRN for c in cells])
        if b['발Y'] is None: return ('bones', xyz, nm, ai)
        xyz[:, 1] += b['발Y']
        return [(xyz, nm, ai, b['발Y'], f'가운데들 설계 {b["key"]} R{b["R"]}')]
    return None


def run(b):
    t0 = time.time(); lu = LU.get()
    D = design_of(b) if b.get('종류', 'tpl') != 'generic' else None
    info = dict(id=b['id'], 이름=b['이름'], 출처=b['출처'])
    generic = D is None; bones = isinstance(D, tuple) and isinstance(D[0], str)
    if bones:
        _, xyz, nm, ai = D
        mats = {n for n, a in zip(nm, ai) if not a and n not in NATN}
        x0, x1, z0, z1 = xyz[:, 0].min(), xyz[:, 0].max(), xyz[:, 2].min(), xyz[:, 2].max()
        box = [x0, z0, x1, z1, 50, 140]; generic = True
    elif generic:
        box = b['box']; mats = None
    else:
        names = None
        def bb_(c):
            na = ~c[2]; x = c[0][na]
            return [x[:, 0].min(), x[:, 2].min(), x[:, 0].max(), x[:, 2].max(), x[:, 1].min(), x[:, 1].max()]
        b0 = bb_(D[0]); lb = b.get('box') if b.get('종류', 'tpl') == 'tpl' else None
        if lb: b0 = [min(b0[0], lb[0]), min(b0[1], lb[1]), max(b0[2], lb[2]), max(b0[3], lb[3]), min(b0[4], lb[4]), max(b0[5], lb[5])]
        Vs = read_region(int(b0[0]) - 8, int(b0[1]) - 8, int(b0[2]) + 8, int(b0[3]) + 8, max(-64, int(b0[4]) - 10), min(319, int(b0[5]) + 8))
        SX0, SZ0, SY0 = int(b0[0]) - 8, int(b0[1]) - 8, max(-64, int(b0[4]) - 10)
        names = np.array(io.REG.names, dtype=object); Ys, Zs, Xs = Vs.shape
        bestall = None
        for ci, c in enumerate(D):
            cx, cn, ca = c[0], c[1], c[2]
            sel = np.flatnonzero(~ca)
            rng = np.random.default_rng(0); samp = sel if len(sel) <= 20000 else rng.choice(sel, 20000, replace=False)
            P0 = cx[samp]; N0 = cn[samp]
            def score(d):
                p = P0 + np.array(d); ii = p[:, 1] - SY0; jj = p[:, 2] - SZ0; kk = p[:, 0] - SX0
                ok = (ii >= 0) & (ii < Ys) & (jj >= 0) & (jj < Zs) & (kk >= 0) & (kk < Xs)
                w = np.full(len(p), '', dtype=object); w[ok] = names[Vs[ii[ok], jj[ok], kk[ok]]]
                return float(np.mean(w == N0))
            s0 = score((0, 0, 0)); best = (s0, (0, 0, 0))
            if ci == 0: s_native = s0
            if best[0] < 0.85 and lb:
                cb = bb_(c); d1 = (lb[0] - cb[0], lb[4] - cb[4], lb[1] - cb[1])
                st = [d1, (0, 0, 0)]
                for d0 in st:
                    for dy in range(-3, 4):
                        for dx in range(-2, 3):
                            for dz in range(-2, 3):
                                d = (d0[0] + dx, d0[1] + dy, d0[2] + dz); sc = score(d)
                                if sc > best[0] + 1e-9: best = (sc, d)
            elif best[0] < 0.85:
                for dy in range(-3, 4):
                    for dx in range(-2, 3):
                        for dz in range(-2, 3):
                            sc = score((dx, dy, dz))
                            if sc > best[0] + 1e-9: best = (sc, (dx, dy, dz))
            if bestall is None or best[0] > bestall[0]: bestall = (best[0], best[1], ci)
            if bestall[0] >= 0.97: break
        del Vs
        sc, shift, ci = bestall
        xyz, nm, ai, anchor_y, info['설계'] = D[ci]
        xyz = xyz + np.array(shift); anchor_y = anchor_y + shift[1]
        info['일치'] = round(sc, 3); info['일치_제자리'] = round(s_native, 3); info['어긋남'] = [int(v) for v in shift]
        if sc < 0.5:
            info['주의'] = '설계와 세계가 절반 넘게 다름 → 일반 마스크(상자 안 인공 블록)로 검사'
            b2 = dict(b); b2['종류'] = 'generic'
            if 'box' not in b2: b2['box'] = [int(v) for v in bb_(D[0])]
            o = run(b2)
            o['정보'].update(설계=info['설계'], 일치=info['일치'], 일치_제자리=info['일치_제자리'], 주의=info['주의'] + '(기록 상자)')
            json.dump(o, open(RES/f'{b["id"]}.json', 'w', encoding='utf8'), ensure_ascii=False, indent=0, default=int)
            return o
        na = ~ai
        x0, x1 = xyz[na, 0].min(), xyz[na, 0].max(); z0, z1 = xyz[na, 2].min(), xyz[na, 2].max(); y0, y1 = xyz[na, 1].min(), xyz[na, 1].max()
        box = [x0, z0, x1, z1, y0, y1]
    M_ = 6
    RX0, RZ0 = int(box[0]) - M_, int(box[1]) - M_; RX1, RZ1 = int(box[2]) + M_, int(box[3]) + M_
    RY0 = max(-64, int(box[4]) - 10); RY1 = min(319, int(box[5]) + 8)
    V = read_region(RX0, RZ0, RX1, RZ1, RY0, RY1); lu = LU.get()
    Y, Z, X = V.shape
    names = np.array(io.REG.names, dtype=object)
    shift = (0, 0, 0)
    # ---------------- 건물 칸
    MK = np.zeros(V.shape, bool); VOL = np.zeros(V.shape, bool); DES = None
    if generic:
        bx0, bz0, bx1, bz1 = box[0] - RX0, box[1] - RZ0, box[2] - RX0, box[3] - RZ0
        sub = np.zeros(V.shape, bool); sub[max(0, box[4] - RY0):box[5] - RY0 + 1, bz0:bz1 + 1, bx0:bx1 + 1] = True
        if mats is not None:
            mid = np.array([n in mats for n in io.REG.names]); MK = sub & mid[V]
        else:
            MK = sub & ~lu.nat[V] & ~lu.air[V]
        VOL = MK.copy(); anchor_y = None
        info['마스크'] = '일반(상자 안 인공 블록)' if mats is None else '일반(뼈 재료)'
    else:
        p = xyz + np.array(shift); ii = p[:, 1] - RY0; jj = p[:, 2] - RZ0; kk = p[:, 0] - RX0
        ok = (ii >= 0) & (ii < Y) & (jj >= 0) & (jj < Z) & (kk >= 0) & (kk < X)
        MK[ii[ok & ~ai], jj[ok & ~ai], kk[ok & ~ai]] = True; VOL[ii[ok], jj[ok], kk[ok]] = True
        DES = {}
        anchor_y = anchor_y + shift[1]
        # 바뀐 칸
        w = names[V[ii[ok & ~ai], jj[ok & ~ai], kk[ok & ~ai]]]; d = nm[ok & ~ai]
        diff = w != d
        info['설계칸'] = int((~ai).sum()); info['바뀐칸'] = int(diff.sum())
        info['바뀐칸_공기'] = int((diff & np.isin(w, list(AIRN))).sum())
        info['바뀐칸_흙길'] = int((diff & (w == 'dirt_path')).sum())
        info['바뀐칸_물'] = int((diff & np.isin(w, ['water', 'lava'])).sum())
        # 건물 안 빈칸(설계 공기)에 든 물·흙길
        wa = names[V[ii[ok & ai], jj[ok & ai], kk[ok & ai]]]
        info['안빈칸_물'] = int(np.isin(wa, ['water', 'lava']).sum()); info['안빈칸_흙길'] = int((wa == 'dirt_path').sum())
    MKw = MK & ~lu.air[V]                    # 세계에 실제로 있는 건물 칸
    info['건물칸'] = int(MKw.sum())
    info['상자'] = [int(v) for v in box]
    W = lambda i, j, k: (int(k + RX0), int(i + RY0), int(j + RZ0))     # 배열 → 세계 (x,y,z)
    issues = []; props = []; sian = []

    def K(i, j, k): return io.REG.keys[V[i, j, k]]

    def prop_(문제, i, j, k, after, why):
        props.append(dict(건물=b['이름'], 번호=b['id'], 문제=문제, x=W(i, j, k)[0], y=W(i, j, k)[1], z=W(i, j, k)[2], 전=K(i, j, k), 후=after, 이유=why))
    # ---------------- 닿는 칸
    R, S = reach(V, lu, block_seed=VOL)
    P = lu.pas[V]; F = lu.floor[V]
    # ---------------- 문
    dl = np.argwhere(lu.doorlow[V] & MK)
    info['문'] = len(dl)
    sky = np.zeros(V.shape, bool)
    solid_above = np.flip(np.maximum.accumulate(np.flip(~P, 0), 0), 0); sky[:-1] = ~solid_above[1:]; sky[-1] = True
    for (i, j, k) in dl:
        key_ = key(V[i, j, k]); f = prop(key_, 'facing') or 'north'; dx, dz = D4[f]
        where = W(i, j, k); dprob = []
        side_reach = []
        for side, s in (('앞', 1), ('뒤', -1)):
            jj, kk = j + dz * s, k + dx * s
            if not (0 <= jj < Z and 0 <= kk < X and 1 <= i < Y - 2): continue
            blocked = [yy for yy in (i, i + 1) if not P[yy, jj, kk]]
            for yy in blocked:
                n_ = base(V[yy, jj, kk])
                dprob.append(f'문 {side} 칸 막힘({n_})')
                if lu.decor[V[yy, jj, kk]] and not lu.door[V[yy, jj, kk]]:
                    prop_('문 앞뒤 막힘', yy, jj, kk, 'minecraft:air', f'문 {where} {side} 칸의 장식({n_})을 걷음')
                else:
                    sian.append(dict(건물=b['이름'], 번호=b['id'], 문제=f'문 {side} 칸 구조 블록 막힘', 자리=W(yy, jj, kk), 블록=K(yy, jj, kk)))
            if not blocked and not F[i - 1, jj, kk]:
                dprob.append(f'문 {side} 발밑 빔')
                if lu.air[V[i - 1, jj, kk]] or lu.pas[V[i - 1, jj, kk]] and not lu.liq[V[i - 1, jj, kk]]:
                    nb = collections.Counter(V[i - 1, jj + a, kk + c] for a, c in ((0, 1), (0, -1), (1, 0), (-1, 0)) if 0 <= jj + a < Z and 0 <= kk + c < X and F[i - 1, jj + a, kk + c] and not lu.stairs[V[i - 1, jj + a, kk + c]])
                    if nb:
                        prop_('문 앞뒤 발밑 빔', i - 1, jj, kk, io.REG.keys[nb.most_common(1)[0][0]], f'문 {where} {side} 발밑을 옆 바닥과 같은 블록으로 메움')
            side_reach.append(bool(R[i, jj, kk]))
        up = key(V[i + 1, j, k]) if i + 1 < Y else ''
        if not (up.split('[')[0].endswith('_door') and 'half=upper' in up):
            dprob.append('문 윗쪽 반 없음')
            if lu.air[V[i + 1, j, k]]:
                prop_('문 윗쪽 반 없음', i + 1, j, k, 'minecraft:' + key_.replace('half=lower', 'half=upper'), f'문 {where} 윗쪽 반을 채움')
        if side_reach and not any(side_reach):
            dprob.append('문이 바깥에서 걸어서 닿지 않음')
        # 문 앞 3칸 단차(바깥쪽: 하늘 트인 칸이 많은 쪽)
        sc = {}
        for s in (1, -1):
            cnt = 0
            for t in range(1, 5):
                jj, kk = j + dz * s * t, k + dx * s * t
                if 0 <= jj < Z and 0 <= kk < X: cnt += sky[i, jj, kk]
            sc[s] = cnt
        sides = [s for s in (1, -1) if sc[s] == max(sc.values()) and sc[s] > 0]
        for s in sides:
            h = i; prev = (j, k)
            for t in range(1, 4):
                jj, kk = j + dz * s * t, k + dx * s * t
                if not (0 <= jj < Z and 0 <= kk < X): break
                cand = [yy for yy in range(max(1, h - 5), min(Y - 2, h + 6)) if S[yy, jj, kk]]
                if not cand: break
                hn = min(cand, key=lambda yy: (abs(yy - h), -yy))
                dh = hn - h
                if abs(dh) >= 2:
                    lo_t = t if dh < 0 else t - 1           # 낮은 쪽 칸
                    lo = (min(h, hn), j + dz * s * lo_t, k + dx * s * lo_t)
                    msg = f'문 앞 {t}칸째 단차 {abs(dh)}칸'
                    dprob.append(msg)
                    li, lj, lk = lo
                    hi_dir = s if dh > 0 else -s                  # 높은 쪽 방향(문에서 바깥 기준)
                    fac = {(0, 1): 'south', (0, -1): 'north', (1, 0): 'east', (-1, 0): 'west'}[(dx * hi_dir, dz * hi_dir)]
                    if abs(dh) == 2 and lu.pas[V[li, lj, lk]] and not lu.liq[V[li, lj, lk]] and lu.pas[V[li + 1, lj, lk]] and li + 2 < Y and lu.pas[V[li + 2, lj, lk]] and not MK[li, lj, lk]:
                        gm = base(V[li - 1, lj, lk])
                        mat = 'sandstone_stairs' if 'sand' in gm else 'stone_brick_stairs' if gm in ('snow_block', 'stone', 'andesite', 'calcite', 'packed_ice') else 'cobblestone_stairs'
                        prop_('문 앞 2칸 턱', li, lj, lk, f'minecraft:{mat}[facing={fac},half=bottom,shape=straight,waterlogged=false]',
                              f'문 {where} 앞 {abs(dh)}칸 턱 낮은 쪽에 계단 한 칸(오르는 쪽 {fac})')
                    else:
                        sian.append(dict(건물=b['이름'], 번호=b['id'], 문제=msg + ' (계단 한 칸으로 못 풂)', 자리=W(*lo)))
                    break
                h = hn
        if dprob: issues.append(dict(종류='문', 자리=where, 내용=sorted(set(dprob))))
    # ---------------- 사다리
    LADm = lu.ladder[V] & MK
    cols = collections.defaultdict(list)
    for (i, j, k) in np.argwhere(LADm): cols[(j, k, prop(key(V[i, j, k]), 'facing') or 'north')].append(i)
    nlad = 0
    for (j, k, f), ys in cols.items():
        ys.sort(); runs = [[ys[0]]]
        for y in ys[1:]:
            if y == runs[-1][-1] + 1: runs[-1].append(y)
            else: runs.append([y])
        for rn in runs:
            nlad += 1; lp = []; where = W(rn[0], j, k); top, bot = rn[-1], rn[0]
            bx_, bz_ = FACING_IN[f]
            for y in rn:
                jj, kk = j + bz_, k + bx_
                if 0 <= jj < Z and 0 <= kk < X and P[y, jj, kk]:
                    lp.append('사다리 뒤 블록 없음'); break
            if len(rn) >= 2:
                up_ok = top + 2 < Y and P[top + 1, j, k] and P[top + 2, j, k]
                side_ok = any(0 <= j + c < Z and 0 <= k + a < X and (S[top + 1, j + c, k + a] or S[top, j + c, k + a]) for a, c in D4.values() if top + 1 < Y)
                if not (up_ok or side_ok):
                    lp.append('사다리 꼭대기 나갈 곳 없음')
                    for yy in (top + 1, top + 2):
                        if yy < Y and not P[yy, j, k]:
                            if lu.decor[V[yy, j, k]] or yy == top + 1 or True:
                                prop_('사다리 꼭대기 막힘', yy, j, k, 'minecraft:air', f'사다리 {where} 꼭대기 위 칸을 비워 위층으로 나가게(바닥 한 칸 구멍)')
                fx, fz = D4[f]
                ent = S[bot, j, k] or any(0 <= j + c < Z and 0 <= k + a < X and S[bot, j + c, k + a] for a, c in D4.values())
                if not ent:
                    lp.append('사다리 아래 들어갈 곳 없음')
                    jj, kk = j + fz, k + fx
                    for yy in (bot, bot + 1):
                        if 0 <= jj < Z and 0 <= kk < X and not P[yy, jj, kk] and lu.decor[V[yy, jj, kk]]:
                            prop_('사다리 앞 막힘', yy, jj, kk, 'minecraft:air', f'사다리 {where} 앞 장식({base(V[yy, jj, kk])})을 걷음')
                if not any(R[y, j, k] for y in rn) and not any(0 <= j + c < Z and 0 <= k + a < X and R[y, j + c, k + a] for y in (bot, bot + 1) for a, c in D4.values()):
                    lp.append('사다리에 바깥에서 못 닿음')
            if lp: issues.append(dict(종류='사다리', 자리=where, 길이=len(rn), 내용=lp))
    info['사다리'] = nlad
    # ---------------- 층(방)·광원·위층 오르기
    is_way = any(st.startswith(WAY_STEMS) for st in (b.get('stem') if isinstance(b.get('stem'), list) else [b.get('stem') or '']))
    is_way = is_way or b.get('종류') == 'cen'
    class _B: pass
    FLM = (sub & ~lu.air[V] & ~lu.pas[V]) if (generic and mats is None) else MKw
    bb = _B(); pts = np.argwhere(FLM)
    bb.b = {W(*p): key(V[tuple(p)]) for p in pts}
    rooms = []
    if len(bb.b) < 1_500_000:
        comps, occ, colsf = rules.floors(bb)
        LT = lu.light[V]; LTd = nd.binary_dilation(LT, structure=np.array([[[0, 0, 0], [0, 0, 0], [0, 0, 0]], [[1, 1, 1], [1, 1, 1], [1, 1, 1]], [[0, 0, 0], [0, 0, 0], [0, 0, 0]]], bool))
        ymin_floor = min((c[0][1] for c in comps), default=0)
        for comp in comps:
            y = comp[0][1]; i = y - RY0
            has = any(LTd[max(0, i - 1):i + 9, z - RZ0, x - RX0].any() for (x, _, z) in comp)
            furn = sum(1 for (x, _, z) in comp for yy in (i, i + 1) if 0 <= yy < Y and lu.furn[V[yy, z - RZ0, x - RX0]])
            reached = any(R[i, z - RZ0, x - RX0] for (x, _, z) in comp)
            rooms.append(dict(y=y, 칸=len(comp), 광원=bool(has), 살림=furn, 닿음=bool(reached), 예=comp[len(comp) // 2]))
            if not has and not is_way:
                issues.append(dict(종류='광원', 자리=comp[len(comp) // 2], 내용=[f'광원 없는 층(y{y}, {len(comp)}칸)']))
                # 놓을 칸: 벽에 많이 붙은 빈 바닥 칸(발 칸 공기, 머리 칸 공기, 발밑 단단, 닿는 칸이면 더 좋음)
                cx = np.mean([c[0] for c in comp]); cz = np.mean([c[2] for c in comp])
                def sc_(c):
                    x, _, z = c; jj, kk = z - RZ0, x - RX0
                    wall = sum(not P[i, jj + a, kk + d] for a, d in ((0, 1), (0, -1), (1, 0), (-1, 0)) if 0 <= jj + a < Z and 0 <= kk + d < X)
                    return wall * 100 - ((x - cx) ** 2 + (z - cz) ** 2) ** 0.5
                cand = [c for c in comp if lu.air[V[i, c[2] - RZ0, c[0] - RX0]] and lu.air[V[i + 1, c[2] - RZ0, c[0] - RX0]] and F[i - 1, c[2] - RZ0, c[0] - RX0]
                        and not any(lu.doorlow[V[i, c[2] - RZ0 + a, c[0] - RX0 + d]] or lu.ladder[V[i, c[2] - RZ0 + a, c[0] - RX0 + d]] for a, d in ((0, 1), (0, -1), (1, 0), (-1, 0)) if 0 <= c[2] - RZ0 + a < Z and 0 <= c[0] - RX0 + d < X)]
                for _n in range(max(1, len(comp) // 90)):
                    if not cand: break
                    c = max(cand, key=sc_); cand.remove(c)
                    prop_('광원 없는 층', i, c[2] - RZ0, c[0] - RX0, 'minecraft:lantern[hanging=false,waterlogged=false]', f'y{y} 층({len(comp)}칸)에 광원이 없어 벽 쪽 바닥에 등불')
                    cand = [q for q in cand if abs(q[0] - c[0]) + abs(q[2] - c[2]) > 8]
            if y >= ymin_floor + 3 and furn > 0 and not reached and len(comp) >= 6:
                issues.append(dict(종류='위층', 자리=comp[len(comp) // 2], 내용=[f'살림 있는 위층(y{y}, {len(comp)}칸)에 걸어서·사다리로 못 닿음']))
                sian.append(dict(건물=b['이름'], 번호=b['id'], 문제=f'위층 방(y{y}) 오르는 길 없음', 자리=comp[len(comp) // 2]))
    else:
        info['층검사'] = '칸이 많아 생략'
    info['층'] = len(rooms); info['광원층'] = sum(r['광원'] for r in rooms)
    # ---------------- 건물 밑 빈칸(땅에 닿게 설계된 열)
    if anchor_y is not None:
        ai_ = anchor_y - RY0
        any_col = MK.any(0)
        low = np.where(any_col, np.argmax(MK, 0), -1)
        holes = []
        for (j, k) in np.argwhere(any_col & (low <= ai_) & (low >= 1)):
            i = low[j, k]
            if lu.air[V[i, j, k]]: continue              # 설계 블록이 이미 없음(다른 문제로 셈)
            if F[i - 1, j, k] or lu.tall[V[i - 1, j, k]] or MK[i - 1, j, k]: continue
            if lu.liq[V[i - 1, j, k]] and not lu.air[V[i - 1, j, k]]:
                dep = 0
            dep = 0
            while i - 1 - dep >= 0 and not F[i - 1 - dep, j, k] and dep < 12: dep += 1
            holes.append((j, k, int(i), dep, bool(lu.liq[V[i - 1, j, k]])))
        if holes:
            cells = sum(h[3] for h in holes)
            issues.append(dict(종류='밑빈칸', 자리=W(holes[0][2], holes[0][0], holes[0][1]), 내용=[f'땅에 닿을 열 {len(holes)}개 밑이 빔(빈칸 {cells}, 물 {sum(h[4] for h in holes)}열, 가장 깊은 {max(h[3] for h in holes)}칸)']))
            info['밑빈열'] = len(holes); info['밑빈칸'] = cells
            if len(holes) <= 6 and max(h[3] for h in holes) <= 2:
                for (j, k, i, dep, wet) in holes:
                    if wet: continue
                    nb = collections.Counter(V[i - 1, j + a, k + c] for a, c in ((0, 1), (0, -1), (1, 0), (-1, 0)) if 0 <= j + a < Z and 0 <= k + c < X and F[i - 1, j + a, k + c] and lu.nat[V[i - 1, j + a, k + c]])
                    fill = io.REG.keys[nb.most_common(1)[0][0]] if nb else 'minecraft:dirt'
                    if 'grass_block' in fill: fill = 'minecraft:dirt'
                    for d_ in range(dep):
                        prop_('건물 밑 빈칸', i - 1 - d_, j, k, fill, '땅에 닿게 설계된 열 밑 빈칸을 둘레 땅 블록으로 채움(B21)')
            else:
                sian.append(dict(건물=b['이름'], 번호=b['id'], 문제=f'건물 밑 빈칸 {len(holes)}열·{cells}칸(지반 채움 필요)', 자리=W(holes[0][2], holes[0][0], holes[0][1])))
    # ---------------- 뜬 블록
    fl = floating(V, lu, MKw)
    fl26 = floating(V, lu, MKw, conn=26)
    s26 = {tuple(p) for w in fl26 for p in w}
    w26 = {id(w): tuple(w[0]) in s26 for w in fl}
    if fl:
        tot = sum(len(w) for w in fl)
        sample = []
        niso = 0
        for w in sorted(fl, key=len):
            iso = w26[id(w)]; niso += iso
            if len(sample) < 12:
                sample.append(dict(칸=len(w), 자리=W(*w[0]), 블록=sorted({base(V[tuple(p)]) for p in w})[:4], 대각선접촉=not iso))
            if not iso: continue
            if len(w) <= 4:
                for p in w:
                    prop_('뜬 블록', *p, 'minecraft:air', f'건물 본체와 이어지지 않은 {len(w)}칸 조각을 걷음')
            else:
                sian.append(dict(건물=b['이름'], 번호=b['id'], 문제=f'뜬 덩어리 {len(w)}칸', 자리=W(*w[0])))
        info['뜬조각'] = len(fl); info['뜬조각_완전'] = niso
        issues.append(dict(종류='뜬블록', 자리=sample[0]['자리'], 내용=[f'뜬 덩어리 {len(fl)}개 {tot}칸(대각선으로도 안 닿는 것 {niso}개)'], 예=sample))
    # ---------------- 길·물·바뀐 칸
    if not generic:
        if info['바뀐칸_흙길'] or info['안빈칸_흙길']:
            issues.append(dict(종류='길박힘', 자리=None, 내용=[f'건물 칸에 흙길 {info["바뀐칸_흙길"]}칸, 건물 안 빈칸에 흙길 {info["안빈칸_흙길"]}칸']))
        if info['바뀐칸_물'] or info['안빈칸_물']:
            issues.append(dict(종류='물박힘', 자리=None, 내용=[f'건물 칸이 물 {info["바뀐칸_물"]}칸, 건물 안 빈칸에 물 {info["안빈칸_물"]}칸']))
    info['시간'] = round(time.time() - t0, 1)
    np.save(RES/f'{b["id"]}_mask.npy', (np.argwhere(MKw) + np.array([RY0, RZ0, RX0])).astype(np.int32))
    out = dict(정보=info, 문제=issues, 제안=props, 시안=sian, 방=[{k: (v if k != '예' else list(v)) for k, v in r.items()} for r in rooms][:80])
    json.dump(out, open(RES/f'{b["id"]}.json', 'w', encoding='utf8'), ensure_ascii=False, indent=0, default=int)
    return out


if __name__ == '__main__':
    args = sys.argv[1:]; shard = None
    if args and args[-1].startswith('shard='): shard = tuple(map(int, args.pop()[6:].split('/')))
    todo = LIST if args == ['all'] else [b for b in LIST if b['id'] in args]
    if shard: todo = [b for i, b in enumerate(todo) if i % shard[1] == shard[0]]
    for b in todo:
        if args == ['all'] and (RES/f'{b["id"]}.json').exists(): continue
        try:
            o = run(b); i_ = o['정보']
            print(b['id'], b['이름'], '일치', i_.get('일치'), '건물칸', i_['건물칸'], '문제', collections.Counter(x['종류'] for x in o['문제']), '제안', len(o['제안']), i_['시간'], 's', flush=True)
        except Exception:
            print(b['id'], b['이름'], '오류', traceback.format_exc(), flush=True)
