"""특수 건축물 증축(11/21 사용자 "2배 증축" → 2차 "기존의 1.5배로", "한 건물에 같은 장식·양식 반복 지양").

통째로 블록을 2배로 키우면 문·창·계단이 거인용이 되므로, 건물의 되풀이되는 마디(창 한 칸 + 기둥 같은 같은 모양의
세로 띠)를 찾아 그 마디를 이어 붙여 늘린다(지붕 마루 방향이면 지붕도 그대로 이어짐).
- 축(x 또는 z)마다 마디 후보 [a, a+p) (p = 3..9)를 훑어, a 단면과 a+p 단면의 모양(빈칸·유리·문·계단·반블록·벽)이
  거의 같고(이어 붙여도 이음매가 안 보임) 마디 안에 문·사다리·역할 블록·굴뚝 불이 없는 곳을 고른다.
- 고른 마디를 되풀이해 그 축 길이를 2배로(바닥 면적 2배). 이음매가 깔끔한 축이 둘 다면 각 축을 약 1.41배씩.
- 가운데 기준을 지키게 늘린 만큼 반을 반대로 옮긴다.
반환: enlarge(b) -> (축, 마디 시작, 마디 길이, 되풀이 수) 또는 None
"""
import math
from entrycheck import passable, nm

DECOR = ('lantern', 'flower_pot', 'potted_', 'banner', 'candle', 'skull', 'head', 'end_rod', 'lightning_rod', 'iron_chain',
         'bell', 'decorated_pot', 'item_frame', 'armor_stand', 'campfire', 'cobweb', 'vine', 'sea_pickle')
SPECIAL = ('_door', 'ladder', 'anvil', 'brewing_stand', 'cauldron', 'smoker', 'campfire', 'banner', 'bell', 'grindstone',
           'smithing_table', 'lectern', 'blast_furnace', 'chest', 'barrel', '_sign')


def _cls(s):
    if s is None:
        return 0
    n = nm(s)
    if n.endswith('_door'):
        return 'D'
    if 'glass' in n or n == 'iron_bars':
        return 'G'
    if n.endswith('_stairs'):
        return 'S' + s.split('facing=')[1][:1] if 'facing=' in s else 'S'
    if n.endswith('_slab'):
        return 'H' + ('t' if 'type=top' in s else 'b' if 'type=bottom' in s else 'd')
    if passable(s):
        return 'P'
    return 'W'


def _slices(B, axis):
    sl = {}
    for (x, y, z), s in B.items():
        if y < 1:                                       # 땅·기단 잡블록(재·자갈 흩뿌림)은 비교에서 뺌
            continue
        c = _cls(s)
        if c == 'P':                                    # 풀·꽃·횃불 같은 지나갈 수 있는 소품도 뺌
            continue
        u, w = (x, z) if axis == 'x' else (z, x)
        sl.setdefault(u, {})[(y, w)] = c
    return sl


def _diff(A, C):
    keys = set(A) | set(C)
    if not keys:
        return 1.0
    return sum(1 for k in keys if A.get(k, 0) != C.get(k, 0)) / len(keys)


def best_seam(B, axis, tol=0.06):
    sl = _slices(B, axis)
    us = sorted(sl)
    if not us:
        return None
    u0, u1 = us[0], us[-1]
    L = u1 - u0 + 1
    special = {}
    for (x, y, z), s in B.items():
        if s is not None and any(t in s for t in SPECIAL):
            u = x if axis == 'x' else z
            special[u] = special.get(u, 0) + 1
    # 지붕 위로 튀어나온 장식(뾰족 장식·지붕창 꼭대기·굴뚝): 옆 칸보다 2칸 이상 높은 꼭대기
    spikes = {}
    tops = {}
    for (x, y, z), s_ in B.items():
        if s_ is None:
            continue
        u, w = (x, z) if axis == 'x' else (z, x)
        if y > tops.get((u, w), -99):
            tops[(u, w)] = y
    for (u, w), t in tops.items():
        if t > max(tops.get((u, w - 1), -99), tops.get((u, w + 1), -99), tops.get((u - 1, w), -99), tops.get((u + 1, w), -99)) + 1:
            spikes[u] = spikes.get(u, 0) + 1
    decor = {}
    for (x, y, z), s_ in B.items():
        if s_ is not None and any(t in s_ for t in DECOR):
            u = x if axis == 'x' else z
            decor[u] = decor.get(u, 0) + 1
    best = None
    for p in range(3, 10):
        for a in range(u0 + 3, u1 - 3 - p + 1):
            if a + p > u1 - 3:
                break
            d = _diff(sl.get(a, {}), sl.get(a + p, {}))
            if d > tol:
                continue
            sp = sum(special.get(u, 0) for u in range(a, a + p))
            orn = sum(spikes.get(u, 0) + decor.get(u, 0) for u in range(a, a + p))   # 되풀이되면 눈에 띄는 장식
            score = d + sp * 0.5 + orn * 0.1 + abs((a + p / 2) - (u0 + u1) / 2) / L * 0.02
            if best is None or score < best[0]:
                best = (score, a, p, d, sp)
    return (best, L) if best else (None, L)


def stretch(B, axis, a, p, reps):
    """[a, a+p) 마디를 reps 번 더 이어 붙임. a+p 부터 뒤는 reps*p 만큼 밀림."""
    out = {}
    shift = reps * p
    for (x, y, z), s in B.items():
        u = x if axis == 'x' else z
        if u >= a + p:
            u2 = u + shift
            out[(u2, y, z) if axis == 'x' else (x, y, u2)] = s
        else:
            out[(x, y, z)] = s
        if a <= u < a + p:
            if s is not None and (any(t in s for t in DECOR) or '_sign' in s):
                continue                                   # 이어 붙인 마디에는 장식을 되풀이하지 않음(11/21 "같은 장식 반복 지양")
            for j in range(1, reps + 1):
                u2 = u + j * p
                out[(u2, y, z) if axis == 'x' else (x, y, u2)] = s
    # 가운데 맞춤
    h = shift // 2
    return {((x - h, y, z) if axis == 'x' else (x, y, z - h)): s for (x, y, z), s in out.items()}


def enlarge(b, factor=1.5):
    B = b.b
    seams = {}
    tol = 0.06
    for tol in (0.06, 0.10, 0.14, 0.20):
        for axis in ('x', 'z'):
            seams[axis] = best_seam(B, axis, tol)
        if any(seams[ax][0] for ax in seams):
            break
    good = [ax for ax in ('x', 'z') if seams[ax][0] and seams[ax][0][4] == 0]
    if not good:
        good = [ax for ax in ('x', 'z') if seams[ax][0]]
    if not good:
        return None
    done = []
    # 한 축만 늘려 목표 배율에 가장 가까운 축(마디 길이 때문에 맞지 않으면 두 축을 나눠서)
    def got(ax, f):
        r_, L_ = seams[ax]
        reps_ = max(1, int(round(L_ * (f - 1) / r_[2])))
        return 1 + reps_ * r_[2] / L_
    one = min(good, key=lambda ax: abs(got(ax, factor) - factor))
    if abs(got(one, factor) - factor) <= 0.1 or len(good) < 2:
        plan = [(one, factor)]
    else:
        f_each = math.sqrt(factor)
        plan = [(ax, f_each) for ax in good]
    for ax, f in plan:
        r, L = best_seam(B, ax, tol)
        if not r:
            continue
        _, a, p, d, sp = r
        reps = max(1, int(round(L * (f - 1) / p)))
        B = stretch(B, ax, a, p, reps)
        done.append((ax, a, p, reps, round(d, 3)))
    b.b = B
    for p_ in b.floating():                             # 마디 경계에서 잘린 장식 줄(깃발 줄 등) 외톨이 정리
        b.b.pop(p_, None)
    return done
