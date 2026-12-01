"""창 다시 내기(09-1, 11/22 사용자 "창문이 있어야 할 곳에는 없고 없어야 할 곳에 뜬금없이 있다, 풍차·원형 구조물 창 오류").

기존 창을 덧대 고치지 않는다: 벽의 작은 창(유리판·유리)은 모두 벽 재질로 메우고, 규칙으로 다시 낸다.
rules.apply_rules 가 모든 건물에 자동으로 건다(plan(b, title, key)).

[다시 내는 규칙]
- 방 = rules.floors (지붕 덮인 설 수 있는 칸을 같은 높이끼리 이은 것). 창은 방에 닿은 바깥벽에만.
- 창 높이: 방 높이(바닥에서 천장까지 빈칸) 3 → 바닥+1, 4–5 → +1~+2, 6↑ → +1~+3. 창 위(인방)와 아래(창턱)는 벽.
- 평평한 벽: 면마다 벽 줄(run)을 찾고, 기둥(통나무·각기둥)이 있으면 기둥 사이 칸 가운데, 없으면 면 가운데 축 대칭으로
  4칸 간격(1칸 창) / 2칸 창(짝수 폭). 모서리에서 1칸 이상 떨어짐. 위층은 아래층 같은 면의 창 열을 따름. 문이 면 가운데가
  아니면 문 열에 맞춤(문 위 창).
- 없어야 할 곳: 창 너머 2칸 안이 막힘(지붕·날개·탑·땅·벽), 안쪽이 막힘(가구·벽), 계단·사다리 앞, 굴뚝·벽난로 몸체,
  모서리 기둥, 지붕 밑 1칸(인방 없음), 반블록·계단 자리.
- 있어야 할 곳: 바닥 9칸 이상 방마다 1개 이상, 길이 5칸 이상 면은 층마다 1개 이상, 입구 면은 비우지 않음
  (격자에서 빠지면 그 면·방의 가장 가운데 유효 자리에 1칸 창).
- 원형·둥근 몸체(바닥 모양이 원에 맞는 방): 층마다 원 중심·지름을 맞추고, 동서남북 곧은 구간 가운데(지름 11↑는 대각
  4방 더, 대각은 유리 블록)에만. 탑 하나는 모든 층이 같은 각도 집합. 창 너머 4칸 안이 막히면(풍차 날개 축·톱니·원뿔 지붕) 금지.
- 남기는 큰 유리(설계 의도): 13칸 이상 이어진 유리면(진열창 띠·등대 등실·온실), 색이 2가지 이상인 색유리(장미창),
  지붕 유리(위가 바깥), 경유 구조물·오브제.
"""
import math
from collections import Counter, deque
from kit2 import name_of
from entrycheck import passable

D4 = ((1, 0), (-1, 0), (0, 1), (0, -1))
SKIP_KEYS = ('emblem_', 'hero_statue', 'kd_', 'maya_great', 'way2_', 'waystone_', 'shrine_', 'watchtower_', 'brokenbridge_', 'sluice_',
             'des_oasis_lake', 'lob6_terraced_wheat', 'des4_pyr', 'ruin5_')
KEEP_BIG = 13
POSTS = ('_log', '_wood', '_stem', '_hyphae', 'pillar', 'basalt', 'bone_block', 'chain', 'copper_grate')
FIRE = ('campfire', 'furnace', 'smoker', 'magma', 'lava', 'fire')
OPEN_THIN = ('_fence', '_wall', '_bars', 'chain', 'lantern', 'vine', 'ladder', '_rod', 'flower_pot', 'potted_', 'torch', 'candle',
             '_carpet', 'banner', '_sign', 'button', 'lever', 'rail', 'snow[', 'short_grass', 'fern', 'flower', 'bush')


def _nm(s):
    return name_of(s) if s else ''


def is_glass(s):
    return bool(s) and 'glass' in _nm(s)


def is_full(s):
    from schemlib import FULL
    n = _nm(s)
    return bool(s) and n in FULL and 'glass' not in n and 'leaves' not in n and not n.endswith(('_door', '_trapdoor'))


def is_post(s):
    n = _nm(s)
    return any(t in n for t in POSTS)


def fam(s):
    n = _nm(s)
    for p in ('mossy_', 'cracked_', 'chiseled_', 'infested_', 'weathered_', 'exposed_', 'oxidized_', 'waxed_', 'polished_', 'smooth_'):
        n = n.replace(p, '')
    return n


def _closed(B):
    """공기가 지나가지 못하는 칸(문·유리·다락문 포함, 울타리·담장·사슬·등은 지나감)."""
    return {p for p, s in B.items() if s and not any(t in s for t in OPEN_THIN)}


def _outside(B, closed=None):
    from leakcheck import outside_reach
    return outside_reach(closed if closed is not None else _closed(B), None)


# ------------------------------------------------------------------ 1. 걷기
def _porthole(B, comp, out_air):
    """1칸 유리 + 면 안 위아래·양옆이 같은 테 재질(벽 재질과 다름) = 둥근 창.
    자리가 맞으면(안쪽 빈칸·바깥 2칸 트임) 'keep', 아니면 테까지 벽 재질로 메우고 'gone', 둥근 창이 아니면 None."""
    if len(comp) != 1:
        return None
    x, y, z = comp[0]
    for dx, dz in D4:
        if (x + dx, y, z + dz) in out_air and (x - dx, y, z - dz) not in out_air:
            break
    else:
        return None
    su, sw = abs(dz), abs(dx)
    ring = [(x + su, y, z + sw), (x - su, y, z - sw), (x, y + 1, z), (x, y - 1, z)]
    rs = [B.get(c) for c in ring]
    if not all(is_full(v) for v in rs) or len({_nm(v) for v in rs}) != 1:
        return None
    far = [B.get(c) for c in ((x + 2 * su, y, z + 2 * sw), (x - 2 * su, y, z - 2 * sw), (x, y + 2, z), (x, y - 2, z))]
    wall = Counter(v for v in far if is_full(v) and _nm(v) != _nm(rs[0]))
    if not wall:
        return None
    ins = B.get((x - dx, y, z - dz))
    front = all((x + dx * k, y, z + dz * k) in out_air and passable(B.get((x + dx * k, y, z + dz * k))) for k in (1, 2))
    if (ins is None or passable(ins)) and front:
        return 'keep'
    m = wall.most_common(1)[0][0]
    for c in ring + [comp[0]]:
        B[c] = m
    return 'gone'



def remove_windows(B, out_air):
    """벽의 작은 창을 벽 재질로 메우고, 창에 달린 덧문·꽃상자를 걷는다. 반환: (메운 칸 수, 남긴 칸 수, 창 모양 정보)."""
    glass = {p for p, s in B.items() if is_glass(s) and p[1] >= 0}
    seen = set(); comps = []
    for p in glass:
        if p in seen:
            continue
        st = [p]; seen.add(p); comp = []
        while st:
            c = st.pop(); comp.append(c)
            x, y, z = c
            for q in ((x + 1, y, z), (x - 1, y, z), (x, y + 1, z), (x, y - 1, z), (x, y, z + 1), (x, y, z - 1)):
                if q in glass and q not in seen:
                    seen.add(q); st.append(q)
        comps.append(comp)
    filled = kept = 0
    portholes = []
    heights = []
    panes = Counter(); shutters = Counter(); boxes = Counter(); n_win = 0
    for comp in comps:
        names = {_nm(B[c]) for c in comp}
        colors = {n.replace('_stained_glass_pane', '').replace('_stained_glass', '') for n in names if 'stained' in n}
        roof = any((x, y + 1, z) in out_air and not any((x + dx, y, z + dz) in out_air for dx, dz in D4) for (x, y, z) in comp)
        vertical = any((x + dx, y, z + dz) in out_air for (x, y, z) in comp for dx, dz in D4)
        if len(comp) >= KEEP_BIG or len(colors) >= 2 or roof or not vertical or any('tinted' in n for n in names):
            kept += len(comp)
            continue
        # 돌출창·진열창 띠: 폭 2칸↑ 유리가 면 안 7×7에 14칸↑ 모여 있으면 설계 의도로 남김(11/22 연립주택 돌출창)
        xs_ = {c[0] for c in comp}; zs_ = {c[2] for c in comp}
        if max(len(xs_), len(zs_)) >= 2:
            x_, y_, z_ = comp[0]
            near = sum(1 for g in glass if abs(g[1] - y_) <= 3 and ((abs(g[0] - x_) <= 3 and g[2] == z_) or (abs(g[2] - z_) <= 3 and g[0] == x_)))
            if near >= 14 or (max(len(xs_), len(zs_)) >= 3 and near >= 10):
                kept += len(comp)
                continue
        pr = _porthole(B, comp, out_air)
        if pr == 'keep':                                                 # 둥근 창(유리 + 둘레 테 4칸): 자리가 맞으면 둠
            kept += 1
            portholes.append(comp[0])
            continue
        n_win += 1
        heights.append(max(c[1] for c in comp) - min(c[1] for c in comp) + 1)
        for c in comp:
            panes[_nm(B[c])] += 1
        # 덧문·꽃상자(창 바깥 옆·아래의 다락문, 그 위 화분)
        comp_set = set(comp)
        for (x, y, z) in comp:
            for dx, dz in D4:
                if (x + dx, y, z + dz) not in out_air:
                    continue
                ox, oz = dx, dz
                sx, sz = abs(dz), abs(dx)
                for k in (1, -1):                                       # 옆 덧문
                    q = (x + ox + sx * k, y, z + oz + sz * k)
                    if (x + sx * k, y, z + sz * k) in comp_set:
                        continue
                    s = B.get(q)
                    if s and _nm(s).endswith('_trapdoor') and 'open=true' in s:
                        shutters[_nm(s).replace('_trapdoor', '')] += 1
                        del B[q]
                q = (x + ox, y - 1, z + oz)                             # 꽃상자
                s = B.get(q)
                if s and _nm(s).endswith('_trapdoor') and 'open=false' in s and (x, y - 1, z) not in comp_set:
                    boxes[_nm(s).replace('_trapdoor', '')] += 1
                    del B[q]
                    pq = (x + ox, y, z + oz)
                    if _nm(B.get(pq)).startswith('potted_'):
                        del B[pq]
        # 메우기: 면 안의 이웃 벽 재질(같은 높이 가로 이웃 먼저)
        todo = sorted(comp, key=lambda c: c[1])
        for _ in range(4):
            left = []
            for (x, y, z) in todo:
                axis_u = [(1, 0), (-1, 0)] if (x, y, z + 1) in out_air or (x, y, z - 1) in out_air else [(0, 1), (0, -1)]
                cand = Counter()                                        # 같은 면(벽 평면) 반지름 4칸 안에서 가장 흔한 벽 재질
                comp_set_ = set(comp)
                du0, dw0 = axis_u[0]
                for k in range(-4, 5):
                    for dy in range(-3, 4):
                        q = (x + du0 * k, y + dy, z + dw0 * k)
                        if q in comp_set_:
                            continue
                        s = B.get(q)
                        if is_full(s) and not is_post(s) and (q[0] + (dw0), q[1], q[2] + (du0)) in out_air or                                 is_full(s) and not is_post(s) and (q[0] - (dw0), q[1], q[2] - (du0)) in out_air:
                            cand[s] += 3 if dy == 0 else 1
                if not cand:
                    for du, dw in axis_u:
                        s = B.get((x + du, y, z + dw))
                        if is_full(s):
                            cand[s] += 1
                if cand:
                    B[(x, y, z)] = cand.most_common(1)[0][0]
                    filled += 1
                else:
                    left.append((x, y, z))
            todo = left
            if not todo:
                break
        for c in todo:                                                   # 이웃이 없으면 가장 흔한 벽돌
            B[c] = 'stone_bricks'
            filled += 1
    style = {'pane': panes.most_common(1)[0][0] if panes else 'glass_pane',
             'shutter': shutters.most_common(1)[0][0] if shutters and sum(shutters.values()) >= max(2, n_win) else None,
             'box': boxes.most_common(1)[0][0] if boxes and sum(boxes.values()) >= max(2, n_win // 3) else None,
             'n_old': n_win, 'portholes': portholes,
             'h': sorted(heights)[len(heights) // 2] if heights else 2}
    if not style['pane'].endswith('_pane'):
        style['pane'] = style['pane'] + '_pane'
    return filled, kept, style


# ------------------------------------------------------------------ 2. 방·벽
def _rooms(b, ctx):
    """방 = 닫힌 안쪽(바깥 공기와 안 통함)의 설 수 있는 칸을 같은 높이끼리 이은 것 + 벽 바로 앞 빈칸.
    (rules.floors 는 천장 14칸 안·하늘 2칸 밖만 봐서 높은 탑 속·벽 앞 한 줄이 빠짐)"""
    B = b.b
    cand = set()
    for (x, y, z), s in B.items():
        if not s or passable(s) or is_glass(s) and False:
            continue
        c = (x, y + 1, z)
        if c in ctx.closed or c in ctx.out:
            continue
        if passable(B.get(c)) and passable(B.get((x, y + 2, z))) and (x, y + 2, z) not in ctx.out:
            cand.add(c)
    owner = {}
    out = []
    for c0 in sorted(cand):
        if c0 in owner:
            continue
        y = c0[1]
        S = {c0}; dq = deque([c0])
        while dq:
            x, yy, z = dq.popleft()
            for dx, dz in D4:
                q = (x + dx, y, z + dz)
                if q in S or q in owner or q in ctx.closed or q in ctx.out:
                    continue
                if q not in cand and (not passable(B.get(q)) or is_glass(B.get(q))):
                    continue
                if q not in cand and not (x, y, z) in cand:
                    continue                                            # 벽 앞 빈칸은 한 줄만
                S.add(q); dq.append(q)
        for c in S:
            owner[c] = len(out)
        out.append(sorted(S))
    return out


def _clear_h(B, x, y, z, cap=40):
    h = 0
    while h < cap and passable(B.get((x, y + h, z))) and not is_glass(B.get((x, y + h, z))):
        h += 1
    return h


PREF_H = [2]                                                            # 이 건물의 원래 창 높이(가운데값, 1–3) — plan 이 정함


def _rows(h):
    """방 높이 h 에서 창 줄. 원래 창 높이(PREF_H)를 살리되 바닥 위 1칸부터, 위에 인방 1칸을 남김(11/22 사용자: 원래 높이 살리기)."""
    if h < 3:
        return ()
    n = max(1, min(PREF_H[0], 3, h - 1))
    if h >= 6 and PREF_H[0] >= 3:
        n = 3
    return tuple(range(1, n + 1))


def _is_round(comp):
    xs = [p[0] for p in comp]; zs = [p[2] for p in comp]
    w, l = max(xs) - min(xs) + 1, max(zs) - min(zs) + 1
    if min(w, l) < 5 or abs(w - l) > 1:
        return None
    fill = len(comp) / (w * l)
    if not 0.6 <= fill <= 0.9:
        return None
    cx, cz = (min(xs) + max(xs)) / 2, (min(zs) + max(zs)) / 2
    S = {(p[0], p[2]) for p in comp}
    x0, x1, z0, z1 = min(xs) - 1, max(xs) + 1, min(zs) - 1, max(zs) + 1
    outer = set(); dq = deque([(x0, z0)])                              # 바깥(구멍 말고)만
    while dq:
        c = dq.popleft()
        if c in outer or c in S or not (x0 <= c[0] <= x1 and z0 <= c[1] <= z1):
            continue
        outer.add(c)
        dq.extend((c[0] + dx, c[1] + dz) for dx, dz in D4)
    edge = [(x, z) for (x, z) in S if any((x + dx, z + dz) in outer for dx, dz in D4)]
    ds = [math.hypot(x - cx, z - cz) for (x, z) in edge]
    m = sum(ds) / len(ds)
    sd = (sum((d - m) ** 2 for d in ds) / len(ds)) ** 0.5
    if sd / max(m, 1) > 0.075:
        return None
    return (cx, cz, (w + l) / 2)


def _near_sky(closed, out_full, dist):
    """바깥 공기 중 하늘이 트인 칸(위로 막힘 없음)에서 dist 칸 안. 문짝 없는 출입구·종루 틈으로 들어간 탑 속은 빠진다."""
    top = {}
    for (x, y, z) in closed:
        if y > top.get((x, z), -999):
            top[(x, z)] = y
    xs = [p[0] for p in out_full]; zs = [p[2] for p in out_full]
    x0, x1, z0, z1 = min(xs), max(xs), min(zs), max(zs)
    seen = {}
    dq = deque()
    for c in out_full:
        x, y, z = c
        if y > top.get((x, z), -999) or x in (x0, x1) or z in (z0, z1):
            seen[c] = 0
            dq.append(c)
    while dq:
        c = dq.popleft()
        dd = seen[c]
        if dd >= dist:
            continue
        x, y, z = c
        for q in ((x + 1, y, z), (x - 1, y, z), (x, y + 1, z), (x, y - 1, z), (x, y, z + 1), (x, y, z - 1)):
            if q in out_full and q not in seen:
                seen[q] = dd + 1
                dq.append(q)
    return set(seen)


class Ctx:
    def __init__(self, b):
        self.b = b
        self.B = b.b
        self.closed = _closed(self.B)
        self.out_full = _outside(self.B, self.closed)
        self.out = _near_sky(self.closed, self.out_full, 3)
        self.room = set()
        self.nowin = set()
        import rules
        self.chim = rules.chimney_tops(b)

    def is_ext(self, q):
        if not hasattr(self, '_bb'):
            xs = [p[0] for p in self.B]; ys = [p[1] for p in self.B]; zs = [p[2] for p in self.B]
            self._bb = (min(xs), max(xs), min(ys), max(ys), min(zs), max(zs))
        x0, x1, y0, y1, z0, z1 = self._bb
        if not (x0 <= q[0] <= x1 and y0 <= q[1] <= y1 and z0 <= q[2] <= z1):
            return True                                                 # 건물 상자 밖 = 바깥
        return q in self.out_full and q not in self.room

    def free_out(self, x, y, z, dx, dz, n=2):
        for k in range(1, n + 1):
            q = (x + dx * k, y, z + dz * k)
            if q in self.closed or not self.is_ext(q):
                return False
            s = self.B.get(q)
            if s and not passable(s):
                return False
        return True

    def near_chimney(self, x, z):
        return any(abs(x - cx) <= 1 and abs(z - cz) <= 1 for (cx, _, cz) in self.chim)

    def near_fire(self, x, y, z):
        for dx in (-1, 0, 1):
            for dz in (-1, 0, 1):
                for dy in (-1, 0, 1, 2):
                    if any(t in _nm(self.B.get((x + dx, y + dy, z + dz))) for t in FIRE):
                        return True
        return False


def wall_cell(ctx, c, d, rows, nfree=2, allow_post=False):
    """방 칸 c 에서 d 쪽 벽에 창을 낼 수 있으면 벽 칸 목록(두께 1–2)을, 아니면 None."""
    B = ctx.B
    x, y, z = c
    dx, dz = d
    for th in (1, 2):
        cells = []
        ok = True
        for r in rows:
            yy = y + r
            ins = B.get((x, yy, z))
            if ins is not None and not passable(ins):
                return None                                             # 안쪽이 가구·벽
            if any(t in _nm(ins) for t in ('ladder', '_stairs')):
                return None
            for t in range(1, th + 1):
                w = (x + dx * t, yy, z + dz * t)
                s = B.get(w)
                if not is_full(s) or (is_post(s) and not allow_post) or (t == 2 and fam(s) != fam(B.get((x + dx, yy, z + dz)))):
                    ok = False
                    break
                cells.append(w)
            if not ok:
                break
            wx, wz = x + dx * th, z + dz * th
            if not ctx.free_out(wx, yy, wz, dx, dz, nfree):
                ok = False
                break
        if not ok:
            if th == 1 and is_full(B.get((x + dx, y + rows[0], z + dz))):
                continue
            return None
        wx, wz = x + dx * th, z + dz * th
        top = (wx, y + rows[-1] + 1, wz); bot = (wx, y + rows[0] - 1, wz)
        if not is_full(B.get(top)) or B.get(bot) is None or passable(B.get(bot)):
            return None                                                 # 인방·창턱 없음(지붕 밑·박공 꼭대기)
        for w_ in cells:                                                # 사다리·덩굴·횃불이 기댄 벽은 창으로 바꾸지 않음
            for ax, az in D4:
                if any(t in _nm(B.get((w_[0] + ax, w_[1], w_[2] + az))) for t in ('ladder', 'vine', 'torch', 'lever', 'button', '_sign', 'banner')):
                    return None
        sx, sz = abs(dz), abs(dx)                                       # 모서리: 옆 벽이 이어져야 함
        for k in (1, -1):
            s2 = B.get((x + dx + sx * k, y + rows[0], z + dz + sz * k))
            if s2 is None or passable(s2):
                return None
        if ctx.near_chimney(wx, wz) or ctx.near_fire(x + dx, y + rows[0], z + dz):
            return None
        if ctx.nowin:
            for r in rows:
                for k in range(1, 7):
                    for sd in (-1, 0, 1):
                        if (wx + dx * k + sx * sd, y + r, wz + dz * k + sz * sd) in ctx.nowin:
                            return None
        for r in rows:                                                  # 계단·사다리 통로 앞(한 칸 더 안쪽)
            if any(t in _nm(B.get((x - dx, y + r, z - dz))) for t in ('ladder',)):
                return None
        return cells
    return None


# ------------------------------------------------------------------ 3. 놓기
def _set_pane(ctx, cells, style, glass_block=False):
    for w in cells:
        ctx.B[w] = ('glass' if style['pane'] == 'glass_pane' else style['pane'].replace('_pane', '')) if glass_block else style['pane']


def _grid(lo, hi, center2, wide):
    """lo..hi(포함) 안에서 가운데(2배 좌표 center2) 축 대칭, 4칸 간격 창 자리. 반환: [창 시작 u]."""
    out = []
    if wide:                                                            # 2칸 창: 가운데가 반 칸
        a = (center2 - 1) // 2
        k = 0
        while True:
            ps = {a - 4 * k, a + 4 * k} if k else {a}
            ps = [p for p in ps if lo <= p and p + 1 <= hi]
            if not ps:
                break
            out += ps
            k += 1
    else:
        a = center2 // 2
        k = 0
        while True:
            ps = {a - 4 * k, a + 4 * k} if k else {a}
            ps = [p for p in ps if lo <= p <= hi]
            if not ps:
                break
            out += ps
            k += 1
    return sorted(set(out))


def plan(b, title='', key='', pre_place=None):
    """창을 걷고 다시 낸다. 반환: 기록 dict."""
    if key.startswith(SKIP_KEYS) or key.endswith('_town') or 'ranch' in key:
        return {'건너뜀': True}
    B = b.b
    ctx0 = Ctx(b)
    filled, kept, style = remove_windows(B, ctx0.out_full)
    PREF_H[0] = max(1, min(3, style.get('h', 2)))
    keys0 = set(B)
    pre = pre_place(b) if pre_place else None                          # 창을 걷은 뒤 창보다 먼저 놓을 것(톱니바퀴)
    ctx = Ctx(b)
    ctx.nowin = set(B) - keys0                                          # 톱니 뒤에는 창 금지
    rooms = [c for c in _rooms(b, ctx) if len(c) >= 4]
    ctx.room = {c for comp in rooms for c in comp}
    doors = [(x, y, z, s) for (x, y, z), s in B.items() if s and _nm(s).endswith('_door') and 'half=lower' in s]
    placed = []                                                         # (방 번호, 면 d, 셀 목록)
    round_info = []
    # ---- 3a. 원형 몸체
    towers = []                                                         # [중심, 지름, [(방 번호, 높이)]]
    for ri, comp in enumerate(rooms):
        r = _is_round(comp)
        if not r:
            continue
        cx, cz, dia = r
        for t in towers:
            if abs(t[0][0] - cx) <= 1 and abs(t[0][1] - cz) <= 1 and abs(t[1] - dia) <= 4:
                t[2].append(ri)
                break
        else:
            towers.append([(cx, cz), dia, [ri]])
    round_rooms = set()
    for (cx, cz), dia, ris in towers:
        dirs = [(1, 0), (-1, 0), (0, 1), (0, -1)]
        if dia >= 11:
            dirs += [(1, 1), (1, -1), (-1, 1), (-1, -1)]
        per = {}
        for ri in ris:
            comp = rooms[ri]
            y = comp[0][1]
            S = {(p[0], p[2]) for p in comp}
            near = sorted(comp, key=lambda p: (p[0] - cx) ** 2 + (p[2] - cz) ** 2)[:9]
            rows = _rows(max(_clear_h(B, x, y, z) for (x, _, z) in near))
            if not rows:
                continue
            for d in dirs:
                cells = None
                if d[0] and d[1]:                                       # 대각: 원 위 45° 칸, 유리 블록 1칸
                    best = None
                    for (x, z) in S:
                        if (x - cx) * d[0] > 0 and (z - cz) * d[1] > 0 and abs(abs(x - cx) - abs(z - cz)) <= 0.5:
                            dd = abs(x - cx) + abs(z - cz)
                            if best is None or dd > best[0]:
                                best = (dd, x, z)
                    if not best:
                        continue
                    _, x, z = best
                    for dd2 in ((d[0], 0), (0, d[1])):
                        w = wall_cell(ctx, (x, y, z), dd2, rows, nfree=3)
                        if w:
                            cells = (w, dd2, True)
                            break
                else:
                    # 곧은 구간(그 방향 끝 줄) 가운데. 가운데가 기둥이면 기둥 양옆 대칭(±1, ±2)
                    if d[0]:
                        xe = max(x for (x, z) in S) if d[0] > 0 else min(x for (x, z) in S)
                        line = [z for (x, z) in S if x == xe]
                        mid2 = round(2 * cz)
                        mk = lambda u: (xe, u)
                    else:
                        ze = max(z for (x, z) in S) if d[1] > 0 else min(z for (x, z) in S)
                        line = [x for (x, z) in S if z == ze]
                        mid2 = round(2 * cx)
                        mk = lambda u: (u, ze)
                    if len(line) < 3:
                        continue
                    ex, ez = mk(mid2 // 2)
                    hit = False                                         # 날개 축·톱니·내민 탑: 창 너머 10칸·옆 2칸 안에 막는 것
                    for k in range(2, 11):
                        for side in range(-2, 3):
                            for r in rows:
                                q = (ex + d[0] * k + abs(d[1]) * side, y + r, ez + d[1] * k + abs(d[0]) * side)
                                if q in ctx.closed and not any(abs(q[0] - dx_) <= 2 and abs(q[2] - dz_) <= 2 and 0 <= q[1] - dy_ <= 3
                                                               for (dx_, dy_, dz_, _) in doors):
                                    hit = True                          # 문틀·문 앞 계단은 막는 것으로 안 봄
                    if hit:
                        continue
                    if mid2 % 2:
                        opts = [((mid2 - 1) // 2, (mid2 + 1) // 2), ((mid2 - 3) // 2, (mid2 + 3) // 2)]
                    else:
                        m = mid2 // 2
                        opts = [(m,), (m - 1, m + 1), (m - 2, m + 2)]
                    for oi, us in enumerate(opts):
                        ws = []
                        for u in us:
                            x, z = mk(u)
                            w = wall_cell(ctx, (x, y, z), d, rows, nfree=3) if (x, z) in S else None
                            if not w:
                                ws = None
                                break
                            ws += w
                        if ws:
                            per.setdefault((d, oi), []).append((ri, (ws, d, False)))
                    continue
                if cells:
                    per.setdefault((d, 0), []).append((ri, cells))
        # 같은 각도 집합: 방향마다 가장 많은 층에서 되는 한 가지 자리(가운데 / 기둥 양옆)만, 층마다 되는 곳에
        best = {}
        for (d, oi), lst in per.items():
            if d not in best or len(lst) > len(per[(d, best[d])]):
                best[d] = oi
        for d, oi in best.items():
            for ri, (ws, dd, gb) in per[(d, oi)]:
                _set_pane(ctx, ws, style, glass_block=gb)
                placed.append((ri, dd, ws))
        per = {d: per[(d, oi)] for d, oi in best.items()}
        round_rooms |= set(ris)
        round_info.append({'중심': (cx, cz), '지름': dia, '층': len(ris), '각도': sorted(per)})
    # ---- 3b. 평평한 벽
    runs = {}                                                           # (d, 평면, 방 높이 y) -> {u: (방 번호, rows)}
    for ri, comp in enumerate(rooms):
        if ri in round_rooms:
            continue
        S = set(comp)
        for c in comp:
            x, y, z = c
            for d in D4:
                if (x + d[0], y, z + d[1]) in S:
                    continue
                h = _clear_h(B, x, y, z)
                rows = _rows(h)
                if not rows:
                    continue
                wx, wz = x + d[0], z + d[1]
                s = B.get((wx, y + rows[0], wz))
                if not (is_full(s) or is_glass(s)):
                    continue
                # 바깥벽인지(두께 2까지)
                ext = any(ctx.is_ext((wx + d[0] * k, y + rows[0], wz + d[1] * k)) for k in (1, 2))
                if not ext:
                    continue
                plane = wx if d[0] else wz
                u = wz if d[0] else wx
                runs.setdefault((d, plane, y), {})[u] = (ri, rows, c)
    # 면 줄 → 창 자리
    chosen = {}                                                         # (d, y) -> [(u0, u1)] (위층 맞춤용)
    for (d, plane, y) in sorted(runs, key=lambda k: k[2]):
        cells = runs[(d, plane, y)]
        us = sorted(cells)
        segs = []                                                       # 이어진 u 구간
        for u in us:
            if segs and u == segs[-1][-1] + 1:
                segs[-1].append(u)
            else:
                segs.append([u])
        for seg in segs:
            lo, hi = seg[0], seg[-1]
            if hi - lo + 1 < 2:
                continue
            ri0, rows0, _ = cells[seg[0]]
            yr = y + rows0[0]

            def wpos(u):
                return (plane, yr, u) if d[0] else (u, yr, plane)
            # 기둥 → 칸
            posts = [u for u in range(lo, hi + 1) if is_post(B.get(wpos(u)))]
            logwall = len(posts) >= 0.7 * (hi - lo + 1)                 # 통나무로만 쌓은 벽: 통나무를 벽으로
            if logwall:
                posts = []
            bays = []
            if posts:
                edges = [lo - 1] + posts + [hi + 1]
                for a_, b_ in zip(edges, edges[1:]):
                    if b_ - a_ - 1 >= 1:
                        bays.append((a_ + 1, b_ - 1, True))
            else:
                bays.append((lo, hi, False))
            pos = []
            # 문 열(같은 면, 이 층 또는 아래)
            door_u = None
            for (x, yd, z, s) in doors:
                if yd <= y + 1 and yd >= y - 1:
                    f = s.split('facing=')[1].split(',')[0].split(']')[0] if 'facing=' in s else ''
                    pl = x if d[0] else z
                    uu = z if d[0] else x
                    if abs(pl - plane) <= 1 and lo - 1 <= uu <= hi + 1:
                        door_u = uu
            prev = None
            for (dd, yy), lst in chosen.items():
                if dd == d and yy < y:
                    for (a_, b_, ps) in lst:
                        ov = min(b_, hi) - max(a_, lo) + 1
                        if ov >= 0.6 * (hi - lo + 1):
                            prev = ps
            if prev:
                pos = [(u, w) for (u, w) in prev if lo <= u and u + w - 1 <= hi]
            if not pos:
                for (a_, b_, has_post) in bays:
                    n = b_ - a_ + 1
                    if has_post:
                        if n < 1:
                            continue
                        if n >= 9:                                      # 넓은 칸: 가운데 대칭 4칸 간격
                            pos += [(u, 1 if n % 2 else 2) for u in _grid(a_ + 1, b_ - 1, a_ + b_, n % 2 == 0)]
                        elif n % 2:
                            pos.append(((a_ + b_) // 2, 1))
                        elif n >= 4:
                            pos.append(((a_ + b_) // 2, 2))
                        elif n == 2:
                            pos.append((a_, 2))
                    else:
                        if door_u is not None and abs(door_u * 2 - (a_ + b_)) > 1:
                            ps = [u for u in range(door_u % 4, b_ + 1, 4) if a_ + 1 <= u <= b_ - 1 and abs(u - door_u) != 0]
                            ps = sorted(set(ps) | {u for u in range(door_u - 4 * 20, b_ + 1, 4) if a_ + 1 <= u <= b_ - 1})
                            pos += [(u, 1) for u in ps]
                        else:
                            n2 = n - 2
                            wide = n2 % 2 == 0 and n2 >= 2
                            pos += [(u, 2 if wide else 1) for u in _grid(a_ + 1, b_ - 1, a_ + b_, wide)]
            # 유효성: 창 칸 모두 놓을 수 있어야(대칭 짝도 같이 뺌)
            ok_pos = []
            for (u, w) in pos:
                allc = []
                good = True
                for t in range(w):
                    uu = u + t
                    if uu not in cells:
                        good = False
                        break
                    ri, rows, c = cells[uu]
                    wc = wall_cell(ctx, c, d, rows, allow_post=logwall)
                    if not wc:
                        good = False
                        break
                    allc.append((ri, wc))
                if good:
                    ok_pos.append((u, w, allc))
            if not prev and not posts:
                c2 = lo + hi
                okset = {(u, w) for (u, w, _) in ok_pos}
                ok_pos = [(u, w, a) for (u, w, a) in ok_pos if (c2 - (u + w - 1), w) in okset] or ok_pos[:0]
            # 가운데 자리가 안 되는 칸(문·문틀·기둥이 가운데)은 가운데 대칭 짝(1칸 창 둘)으로
            if not prev:
                def _one(uu):
                    if uu not in cells:
                        return None
                    ri_, rows_, c_ = cells[uu]
                    wc_ = wall_cell(ctx, c_, d, rows_, allow_post=logwall)
                    return (ri_, wc_) if wc_ else None
                got_u = {u for (u, w, _) in ok_pos}
                for (a_, b_, has_post) in bays:
                    if b_ - a_ + 1 < 5 or any(a_ <= u <= b_ for u in got_u):
                        continue
                    c2b = a_ + b_
                    lo_ok = a_ if has_post else a_ + 1
                    pairs = sorted(((uL, c2b - uL) for uL in range(lo_ok, (c2b + 1) // 2) if c2b - uL - uL >= 2),
                                   key=lambda t: t[1] - t[0])
                    for (uL, uR) in pairs:
                        A, Bq = _one(uL), _one(uR)
                        if A and Bq:
                            ok_pos += [(uL, 1, [A]), (uR, 1, [Bq])]
                            break
            for (u, w, allc) in ok_pos:
                for ri, wc in allc:
                    _set_pane(ctx, wc, style)
                    placed.append((ri, d, wc))
            chosen.setdefault((d, y), []).append((lo, hi, [(u, w) for (u, w, _) in ok_pos] or (prev or [])))
    # ---- 3c. 빠진 방·면 채우기
    # 남은 창살·큰 유리(화살 구멍·진열창)도 창으로 친다
    opens = {p for p, v in B.items() if v and (_nm(v) == 'iron_bars' or is_glass(v))
             and any(ctx.is_ext((p[0] + dx, p[1], p[2] + dz)) for dx, dz in D4)}
    room_open = set()
    for ri, comp in enumerate(rooms):
        for (x, y, z) in comp:
            if any((x + dx * t, y + r, z + dz * t) in opens for dx, dz in D4 for t in (1, 2, 3) for r in (0, 1, 2, 3)):
                room_open.add(ri)
                break

    def has_win(ri):
        return ri in room_open or any(p[0] == ri for p in placed)

    def enclosed(ri):
        """창이 있어야 하는 방: 9칸↑, 높이 3↑, 둘레 면의 25% 미만이 바깥으로 트임(현관·회랑·트인 다락 아님)."""
        comp = rooms[ri]
        if len(comp) < 9:
            return False
        S_ = set(comp)
        y = comp[0][1]
        if max(_clear_h(B, x, y, z) for (x, _, z) in comp) < 3:
            return False
        P = O = 0
        for (x, _, z) in comp:
            for dx, dz in D4:
                if (x + dx, y, z + dz) in S_:
                    continue
                P += 1
                q = (x + dx, y + 1, z + dz)
                v = B.get(q)
                if q in ctx.out or (q not in ctx.closed and (v is None or passable(v)) and q not in ctx.room) or                         (v is not None and not is_full(v) and not is_glass(v) and '_door' not in v):
                    O += 1                                              # 트인 면(빈칸·반블록·울타리)
        if not P or O / P >= 0.25:
            return False
        for (x, _, z) in comp:                                          # 높이 3↑ 바깥벽이 하나라도 있어야(안쪽 방·땅속 방·경사 다락 아님)
            if _clear_h(B, x, y, z) < 3:
                continue
            for dx, dz in D4:
                w = B.get((x + dx, y + 1, z + dz))
                if (is_full(w) or is_glass(w)) and any(ctx.is_ext((x + dx * t, y + 1, z + dz * t)) for t in (2, 3)):
                    return True
        return False
    fills = 0
    face_need = []
    for (d, plane, y), cells in runs.items():
        us = sorted(cells)
        if len(us) >= 5:
            face_need.append((d, plane, y, us, cells))
    for (d, plane, y, us, cells) in face_need:
        got = any(pd == d and any(((w[0] if d[0] else w[2]) == plane) and abs(w[1] - y) <= 3 for w in ws) for (_, pd, ws) in placed)
        got = got or any(((o[0] if d[0] else o[2]) in (plane, plane + d[0] + d[1])) and 0 <= o[1] - y <= 4 and
                         us[0] <= (o[2] if d[0] else o[0]) <= us[-1] for o in opens)
        if got:
            continue
        mid = (us[0] + us[-1]) / 2
        for u in sorted(us, key=lambda u: abs(u - mid)):
            ri, rows, c = cells[u]
            wc = wall_cell(ctx, c, d, rows) or wall_cell(ctx, c, d, rows, allow_post=True)
            if wc:
                _set_pane(ctx, wc, style); placed.append((ri, d, wc)); fills += 1
                break
    for ri, comp in enumerate(rooms):
        if not enclosed(ri) or has_win(ri) or ri in round_rooms:
            continue
        cand = []
        S = set(comp)
        cx = sum(p[0] for p in comp) / len(comp); cz = sum(p[2] for p in comp) / len(comp)
        for c in comp:
            for d in D4:
                if (c[0] + d[0], c[1], c[2] + d[1]) in S:
                    continue
                rows = _rows(_clear_h(B, *c))
                if not rows:
                    continue
                wc = wall_cell(ctx, c, d, rows)
                if wc:
                    cand.append((abs(c[0] - cx) + abs(c[2] - cz), c, d, wc))
                else:
                    wc = wall_cell(ctx, c, d, rows, allow_post=True)
                    if wc:
                        cand.append((100 + abs(c[0] - cx) + abs(c[2] - cz), c, d, wc))
        if cand:
            cand.sort(key=lambda t: t[0])
            _, c, d, wc = cand[0]
            _set_pane(ctx, wc, style); placed.append((ri, d, wc)); fills += 1
    # ---- 3d. 높은 방(천장 9칸↑: 탑 속·높은 홀)은 같은 열로 4칸마다 위에 창을 더
    extra = []
    for (ri, d, ws) in list(placed):
        dx, dz = d
        cols = {}
        for w in ws:
            u = w[2] if dx else w[0]
            cols.setdefault(u, []).append(w)
        for u, cs in cols.items():
            ys = sorted({w[1] for w in cs})
            y0 = ys[0]
            inner = min((w for w in cs if w[1] == y0), key=lambda w: w[0] * dx + w[2] * dz)
            c = (inner[0] - dx, y0 - 1, inner[2] - dz)
            if c not in set(rooms[ri]):
                continue
            h = _clear_h(B, *c)
            if h < 9:
                continue
            rows = tuple(yy - c[1] for yy in ys)
            k = 1
            step = len(rows) + 2
            while rows[-1] + step * k + 2 <= h - 1:
                nr = tuple(r + step * k for r in rows)
                wc = wall_cell(ctx, c, d, nr) or wall_cell(ctx, c, d, nr, allow_post=True)
                if wc:
                    _set_pane(ctx, wc, style)
                    extra.append((ri, d, wc))
                k += 1
    placed += extra
    # ---- 3e. 대칭 면: 한쪽에만 난 창은 맞은편에 같은 창을 내고(자리가 맞을 때), 안 되면 걷는다
    import symcheck
    FV = {'south': (0, 1), 'north': (0, -1), 'east': (1, 0), 'west': (-1, 0)}
    mir_add = mir_del = 0
    for face, (dx, dz) in FV.items():
        r = symcheck.scan_face(B, face)
        if not r:
            continue
        for (k, uy, p, q) in r[1]:
            if k != 'G' or not is_glass(B.get(p)) or p in [w for (_, _, ws) in placed for w in ws] and False:
                continue
            ins = (q[0] - dx, q[1], q[2] - dz)
            o1 = (q[0] + dx, q[1], q[2] + dz); o2 = (q[0] + 2 * dx, q[1], q[2] + 2 * dz)
            iv = B.get(ins)
            ok = (is_full(B.get(q)) and not is_post(B.get(q)) and (iv is None or passable(iv)) and not is_glass(iv)
                  and 'ladder' not in _nm(iv) and ins not in ctx.out and ctx.is_ext(o1) and ctx.is_ext(o2)
                  and passable(B.get(o1)) and passable(B.get(o2)) and not ctx.near_chimney(q[0], q[2])
                  and not any(any(t in _nm(B.get((q[0] + ax, q[1], q[2] + az))) for t in ('ladder', 'vine', 'torch', '_sign', 'banner'))
                              for ax, az in D4))
            if ok:
                B[q] = B[p]
                placed.append((-1, (dx, dz), [q]))
                mir_add += 1
            else:
                B[p] = B[q]
                mir_del += 1
                for i, (ri_, d_, ws_) in enumerate(placed):
                    if p in ws_:
                        placed[i] = (ri_, d_, [w for w in ws_ if w != p])
    # ---- 4. 판 잇기·덧문
    touched = {w for (_, _, ws) in placed for w in ws} | {p for (k, uy, p, q) in []}
    reconnect(B, touched)
    # ---- 4b. 마무리 검사: 새 창 중 외톨이·반쪽 판은 유리 블록으로, 앞뒤 다 막힌 판(entrycheck '막힘')은 벽으로 되돌림
    from entrycheck import window_issues
    fixed_b = fixed_w = 0
    for (p_, kind, _) in window_issues(B):
        if p_ not in touched or not is_glass(B.get(p_)):
            continue
        if kind in ('외톨이', '반쪽'):
            B[p_] = 'glass' if _nm(B[p_]) == 'glass_pane' else _nm(B[p_]).replace('_pane', '')
            fixed_b += 1
        elif kind == '막힘':
            nb = Counter(B.get((p_[0] + ax, p_[1], p_[2] + az)) for ax, az in D4)
            mat = next((v for v, _ in nb.most_common() if is_full(v)), 'stone_bricks')
            B[p_] = mat
            fixed_w += 1
    if fixed_b or fixed_w:
        reconnect(B, touched)
    if style['shutter']:
        add_shutters(B, placed, style['shutter'], ctx.out_full)
    no_win = [ri for ri in range(len(rooms)) if enclosed(ri) and not has_win(ri)]
    return {'마무리(유리블록·되돌림)': (fixed_b, fixed_w), '대칭 보탬·걷음': (mir_add, mir_del), '앞단계': pre, '메움': filled, '남긴 큰 유리': kept, '새 창 칸': len(touched), '창': len(placed), '보충': fills,
            '창 없는 방(9칸↑)': len(no_win), '원형': round_info, '유리': style['pane'], '덧문': style['shutter']}


def reconnect(B, cells):
    from entrycheck import _full_face
    OPP = {'north': 'south', 'south': 'north', 'east': 'west', 'west': 'east'}
    DD = {'north': (0, -1), 'south': (0, 1), 'east': (1, 0), 'west': (-1, 0)}
    todo = set(cells)
    for (x, y, z) in list(cells):
        for dx, dz in D4:
            todo.add((x + dx, y, z + dz))
    for p in todo:
        s = B.get(p)
        if not s:
            continue
        n = _nm(s)
        if not (n.endswith('glass_pane') or n == 'iron_bars'):
            continue
        x, y, z = p
        con = {}
        for d, (dx, dz) in DD.items():
            q = B.get((x + dx, y, z + dz))
            con[d] = 'true' if (q and _full_face(q, OPP[d])) else 'false'
        B[p] = f'{n}[east={con["east"]},north={con["north"]},south={con["south"]},waterlogged=false,west={con["west"]}]'


def add_shutters(B, placed, wood, out_air):
    """덧문 양식 건물: 새 창 양옆 바깥에 열린 다락문(창 높이만큼)."""
    FACE = {(0, 1): 'south', (0, -1): 'north', (1, 0): 'east', (-1, 0): 'west'}
    groups = {}
    for (_, d, ws) in placed:
        for w in ws:
            groups.setdefault(d, set()).add(w)
    for d, cells in groups.items():
        dx, dz = d
        sx, sz = abs(dz), abs(dx)
        for (x, y, z) in cells:
            if (x + dx, y, z + dz) not in out_air:
                continue
            for k in (1, -1):
                if (x + sx * k, y, z + sz * k) in cells:
                    continue
                q = (x + dx + sx * k, y, z + dz + sz * k)
                if q in B or q not in out_air:
                    continue
                B[q] = f'{wood}_trapdoor[facing={FACE[d]},half=bottom,open=true,powered=false,waterlogged=false]'
