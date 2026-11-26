"""10-2 경유지 '옛 왕국 흔적' 설계 묶음 bt_kd_* (2026-11-25 사용자 "추천안대로 제작").

출발 시안: review/claude/10-2_옛왕국흔적_시안/kingdom_mock.py (K1–K4·crest·paving) — 흰 대리석 계열로 다시 짬.
모든 흔적에 같은 '왕국 문장'(날개 달린 해 + 왕관 톱니, 금·깎은 석영)을 새긴다. 자작나무 계열 쓰지 않음.

  큰 흔적 4종: kd_milestone(왕의 길 이정표) · kd_colossus(쓰러진 거상) · kd_arch(무너진 개선문) · kd_aqueduct(옛 수도교 조각)
  덧입힌 판 15종: kd_way_<원래 key> = 게임 설계도 bt_way2_w1–w15 를 그대로 두고(원래 상자 안 칸 변경 0)
                 상자 둘레 2–6칸에 문장 돌 1–2 + 옛 포장 조각 + 쓰러진 기둥 토막. 길(남쪽 앞)·지나는 통로·물길·문·우물 둘레 3칸은 비움.

좌표: +X 동, +Z 남(앞·길 쪽), y=-1 땅 윗면, 원점 = 앞 가운데 땅 위.

실행(모두 python -I -X utf8 -B <이 파일> <모드>):
  orig             : 게임 설계도 폴더의 bt_way2_w*.schem 을 Editing/10-2/orig/ 로 복사(shutil.copy2) + 해시 → orig/_해시.json
  snap [key...]    : 규칙(rules.apply_rules)까지 → Editing/10-2/snap/<key>.pkl
  check [key...]   : check09.check + climbcheck.report + 재질 창 + 지나다님 → Editing/10-2/qa/검사.json
  schem [key...]   : Editing/10-2/schem/bt_<key>.schem + 26.2 이름·속성 + 왕복 → Editing/10-2/qa/설계도.json
  pics [key...]    : Preview/10-2/<key>.png + <key>_정면도.png (+ 덧입힌 판은 원래와 겹친 정면도) + kd_모음.png
"""
import sys
sys.dont_write_bytecode = True
import math, os, json, pickle, time, glob, shutil, hashlib  # noqa: E402

REV = r'C:\Users\처리\Desktop\베어타이쿤 월드맵\review\claude'
sys.path.insert(0, os.path.join(REV, '07-2_마을건축'))
sys.path.insert(0, os.path.join(REV, '07-1_경유구조물'))
from kit2 import Build, st, stairs, slab  # noqa: E402
import schemlib as _sl  # noqa: E402

WS = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))          # CLI작업장
ED = os.path.join(WS, 'Editing', '10-2')
SNAP = os.path.join(ED, 'snap')
SCHEM = os.path.join(ED, 'schem')
ORIG = os.path.join(ED, 'orig')
QA = os.path.join(ED, 'qa')
PRE = os.path.join(WS, 'Preview', '10-2')
GAME_SCH = os.path.expandvars(r'%APPDATA%\.minecraft\shader-instance-26.2\config\worldedit\schematics')
JAR = r'C:\Users\처리\AppData\Roaming\.minecraft\versions\26.2\26.2.jar'
PROPS = os.path.join(REV, '07-1_경유구조물', '블록속성_26.2_학원수도원팔레트.json')
GROUP = '옛 왕국 흔적'

_sl.COL.update({'gold_block': (240, 200, 60), 'calcite': (226, 224, 218), 'chiseled_quartz_block': (214, 206, 190),
                'quartz_pillar': (232, 228, 220), 'quartz_block': (238, 234, 228), 'quartz_stairs': (238, 234, 228),
                'quartz_slab': (238, 234, 228), 'smooth_stone': (160, 160, 160), 'smooth_stone_slab': (160, 160, 160),
                'moss_carpet': (96, 128, 54), 'vine': (72, 140, 40), 'cracked_stone_bricks': (118, 116, 112),
                'stone_bricks': (124, 122, 120), 'mossy_stone_bricks': (104, 122, 96), 'polished_andesite': (140, 142, 140),
                'gravel': (128, 122, 118), 'coarse_dirt': (119, 85, 59), 'grass_block': (100, 150, 70), 'dirt': (120, 86, 58),
                'cobblestone': (122, 122, 122), 'mossy_cobblestone': (100, 118, 92), 'water': (60, 100, 200),
                'spruce_log': (58, 37, 16), 'stripped_spruce_log': (115, 89, 52), 'spruce_planks': (114, 84, 48),
                'podzol': (91, 63, 24), 'andesite': (136, 136, 136), 'stone': (125, 125, 125)})

Q = 'quartz_block'
CAL = 'calcite'
SMS = 'smooth_stone'
CQ = 'chiseled_quartz_block'
GOLD = 'gold_block'
MOSS = 'moss_carpet'
CRK = 'cracked_stone_bricks'


def QP(a='y'):
    return f'quartz_pillar[axis={a}]'


def vine(face):
    return st('vine', east=face == 'east', north=face == 'north', south=face == 'south', west=face == 'west', up=False)


OPPF = {'north': 'south', 'south': 'north', 'east': 'west', 'west': 'east'}
DIRV = {'north': (0, -1), 'south': (0, 1), 'east': (1, 0), 'west': (-1, 0)}


# ====================================================================== 왕국 문장
# 작은 문장 5×4 (du -2..2, dv -1..2): 금 해 + 깎은 석영 날개(끝이 위로) + 금 왕관 톱니
CREST_S = {(0, -1): CQ,
           (-2, 0): CQ, (-1, 0): CQ, (0, 0): GOLD, (1, 0): CQ, (2, 0): CQ,
           (-2, 1): CQ, (0, 1): GOLD, (2, 1): CQ,
           (-1, 2): GOLD, (0, 2): CQ, (1, 2): GOLD}
# 큰 문장 9×5 (du -4..4, dv 0..4)
CREST_L = {}
for _du, _dv, _m in ((-2, 4, GOLD), (0, 4, GOLD), (2, 4, GOLD),
                     (-4, 3, CQ), (-2, 3, GOLD), (-1, 3, GOLD), (0, 3, GOLD), (1, 3, GOLD), (2, 3, GOLD), (4, 3, CQ),
                     (-4, 2, CQ), (-3, 2, CQ), (-1, 2, GOLD), (0, 2, GOLD), (1, 2, GOLD), (3, 2, CQ), (4, 2, CQ),
                     (-3, 1, CQ), (-2, 1, CQ), (-1, 1, GOLD), (0, 1, CQ), (1, 1, GOLD), (2, 1, CQ), (3, 1, CQ),
                     (0, 0, GOLD)):
    CREST_L[(_du, _dv)] = _m


def crest(b, x, y, z, face='south', big=False, frame=1):
    """왕국 문장을 면에 새김(면 칸 자체를 바꿈). (x,y,z)=문장 가운데 아래(dv=0) 칸. face: south/north/east/west = 세운 면,
    up = 누운 면(왕관이 북쪽). frame: 문장 사각형 둘레를 석영 블록으로 먼저 깔아 둘레 재질이 3가지를 넘지 않게."""
    pat = CREST_L if big else CREST_S
    us = [k[0] for k in pat]; vs = [k[1] for k in pat]
    prot = getattr(b, '_protect', None)
    if prot is None:
        b._protect = prot = set()

    def P(du, dv):
        if face in ('south', 'north'):
            return (x + du, y + dv, z)
        if face in ('east', 'west'):
            return (x, y + dv, z + du)
        return (x + du, y, z - dv)                                            # up
    for du in range(min(us) - frame, max(us) + frame + 1):
        for dv in range(min(vs) - frame, max(vs) + frame + 1):
            p = P(du, dv)
            if p in b.b:
                b.b[p] = Q
            prot.add(p)
    for (du, dv), m in pat.items():
        b.b[P(du, dv)] = m


# ====================================================================== 재질 창(3×3) 검사·보정
SUF = ('_stairs', '_slab', '_wall')


def fam(s):
    n = _sl.name_of(s)
    for suf in SUF:
        if n.endswith(suf):
            base = n[:-len(suf)]
            if base == 'quartz':
                return Q
            if base.endswith('_brick') or base.endswith('stone_brick'):
                return base + 's'
            return base
    if n.startswith('quartz_pillar'):
        return 'quartz_pillar'
    return n


OVER = ('moss_carpet', 'vine')
PRIO = [Q, CAL, SMS, CRK, 'stone_bricks', 'mossy_stone_bricks', 'cobblestone', 'mossy_cobblestone']
SWAP = set(PRIO)
N6 = ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))


def _exposed(B, p):
    x, y, z = p
    for dx, dy, dz in N6:
        if y + dy < -1:
            continue                                                         # 땅 윗면(y-1) 아래는 땅속 = 막힘
        q = B.get((x + dx, y + dy, z + dz))
        if q is None or _sl.name_of(q) not in _sl.FULL:
            return True
    return False


def _windows(cells):
    W = set()
    for (x, y, z) in cells:
        for a in range(3):
            for c in range(3):
                W.add(('xy', z, x - a, y - c))
                W.add(('zy', x, z - a, y - c))
                W.add(('xz', y, x - a, z - c))
    return W


def _win_cells(w):
    pl, k, a0, c0 = w
    for a in range(a0, a0 + 3):
        for c in range(c0, c0 + 3):
            yield (a, c, k) if pl == 'xy' else (k, c, a) if pl == 'zy' else (a, k, c)


def mix_windows(B, scope=None):
    """보이는 칸(옆이 비었거나 꽉 차지 않은 칸)만 세어, 세 축 평면의 3×3 창에 재질(계열) 4가지 이상인 창 목록."""
    scope = set(B) if scope is None else scope
    vis = {p for p in scope if p in B and _exposed(B, p)}
    bad = []
    for w in _windows(vis):
        fs = {fam(B[p]) for p in _win_cells(w) if p in vis}
        if len(fs) > 3:
            bad.append((w, sorted(fs)))
    return bad, len(vis)


def tame(b, scope=None, passes=20):
    """3×3 창 재질 4가지↑ 이면 그 창에서 가장 적은 바꿀 수 있는 재질을 고친다: 이끼 카펫·덩굴은 걷고,
    꽉 찬 돌(석영·방해석·매끈한 돌·금 간 돌…)은 그 창에서 가장 많은 돌로. 문장(b._protect)·금은 건드리지 않음. 반환: 고친 칸 수."""
    prot = getattr(b, '_protect', set())
    B = b.b
    n = 0
    for _ in range(passes):
        sc = set(B) if scope is None else {p for p in scope if p in B}
        bad, _v = mix_windows(B, sc)
        if not bad:
            break
        for w, _fs in bad:
            cells = [p for p in _win_cells(w) if p in B and p in sc and _exposed(B, p)]
            cnt = {}
            for p in cells:
                cnt.setdefault(fam(B[p]), []).append(p)
            if len(cnt) <= 3:
                continue
            cands = []
            for f, ps in cnt.items():
                if any(p in prot for p in ps) or f == GOLD:
                    continue
                if f in OVER or (f in SWAP and all(_sl.name_of(B[p]) == f for p in ps)):
                    cands.append((f == Q, len(ps), f))                       # 몸 재질(석영)은 마지막에만 바꿈(되돌이 방지)
            cands.sort()
            for _q, _c, f in cands:
                if f in OVER:
                    for p in cnt[f]:
                        del B[p]; n += 1
                    break
                tg = [g for g in PRIO if g != f and g in cnt]                 # 몸 재질(석영)로 먼저: 옆 창에 새 재질을 만들지 않게
                if not tg:
                    continue
                g = tg[0]
                for p in cnt[f]:
                    B[p] = g; n += 1
                break
    return n


# ====================================================================== 공통 도구
def paving_blob(b, cells, rng, moss=0.12, kerb=CAL, main=SMS, heave=1):
    """옛 포장 조각(y=-1): 가장자리(이웃 적은 칸) = 방해석 경계석, 안 = 매끈한 돌 판. 들뜬 판 heave 개(반 블록 y0)."""
    cs = set(cells)
    for (x, z) in cs:
        nb = sum((x + dx, z + dz) in cs for dx, dz in DIRV.values())
        b.set(x, -1, z, kerb if nb <= 2 else main)
    inner = sorted(p for p in cs if sum((p[0] + dx, p[1] + dz) in cs for dx, dz in DIRV.values()) == 4)
    rng.shuffle(inner)
    for (x, z) in inner[:heave]:
        b.set(x, 0, z, slab('smooth_stone'))
    for (x, z) in sorted(cs):
        if (x, 0, z) not in b.b and rng.random() < moss:
            b.set(x, 0, z, MOSS)


def blob(rng, cx, cz, n, stretch=(1.0, 1.0), forbid=None):
    """(cx,cz)에서 자라는 굽은 덩어리 n칸. stretch=(x,z) 길쭉함."""
    out = {(cx, cz)}
    front = [(cx, cz)]
    tries = 0
    while len(out) < n and tries < n * 40:
        tries += 1
        x, z = rng.choice(sorted(out))
        dx, dz = rng.choice(((1, 0), (-1, 0), (0, 1), (0, -1)))
        if rng.random() > (stretch[0] if dx else stretch[1]):
            continue
        q = (x + dx, z + dz)
        if forbid and forbid(*q):
            continue
        out.add(q)
    return out


def rubble(b, rng, cells, mats, hmax=2, moss=0.15):
    """무너진 돌 더미: 가운데가 높고 가장자리가 낮게. cells=(x,z) 목록."""
    cs = sorted(cells)
    if not cs:
        return
    cx = sum(p[0] for p in cs) / len(cs); cz = sum(p[1] for p in cs) / len(cs)
    r = max(1.0, max(math.hypot(x - cx, z - cz) for x, z in cs))
    for (x, z) in cs:
        h = int(round((1 - math.hypot(x - cx, z - cz) / r) * hmax + rng.random() * 0.8))
        y0 = 0
        while (x, y0, z) in b.b:
            y0 += 1
        for y in range(y0, y0 + max(1, h)):
            b.set(x, y, z, b.pick(mats))
        top = y0 + max(1, h)
        if rng.random() < moss and (x, top, z) not in b.b:
            b.set(x, top, z, MOSS)


def vines_on(b, rng, count, faces=('north',), y_min=1, max_len=4, mats=None):
    """face 쪽 바깥면에 늘어진 덩굴(붙는 면이 꽉 찬 블록일 때만)."""
    cand = []
    for (x, y, z), s in b.b.items():
        if y < y_min or _sl.name_of(s) not in _sl.FULL or (mats and fam(s) not in mats):
            continue
        for f in faces:
            dx, dz = DIRV[f]
            q = (x + dx, y, z + dz)
            if q not in b.b:
                cand.append((q, OPPF[f]))
    cand.sort()
    rng.shuffle(cand)
    put = 0
    for (q, face) in cand:
        if put >= count:
            break
        x, y, z = q
        L = rng.randint(1, max_len)
        dx, dz = DIRV[face]
        k = 0
        while k < L:
            c = (x, y - k, z)
            if c in b.b or c[1] < y_min or _sl.name_of(b.b.get((c[0] + dx, c[1], c[2] + dz), 'air')) not in _sl.FULL:
                break
            b.b[c] = vine(face)
            k += 1
        put += 1 if k else 0


def moss_tops(b, rng, chance, y_min=1, region=None):
    for (x, y, z), s in list(b.b.items()):
        if y < y_min or _sl.name_of(s) not in _sl.FULL or (x, y + 1, z) in b.b:
            continue
        if region and not region(x, y, z):
            continue
        if rng.random() < chance:
            b.b[(x, y + 1, z)] = MOSS


def finish(b):
    b.connect()
    return b


def mixw(rng, a=Q, b2=CAL, pa=0.6):
    return a if rng.random() < pa else b2


# ====================================================================== K1 왕의 길 이정표 (9×9×16)
def k_milestone(seed=1001):
    b = Build('왕의 길 이정표', seed)
    rng = b.rng
    # 발치 옛 포장(9×9, 북동쪽이 깨져 풀이 드러남)
    cells = set()
    for x in range(-4, 5):
        for z in range(-4, 5):
            d = max(abs(x), abs(z))
            lost = (x + (-z)) >= 5 or (d == 4 and rng.random() < 0.35)
            if d <= 3 or not lost:
                if not ((x + (-z)) >= 6):
                    cells.add((x, z))
    paving_blob(b, cells, rng, moss=0.0, heave=0)
    for (x, z) in ((3, -3), (2, -4), (4, -1)):                               # 깨진 쪽 들뜬 판·조각
        b.set(x, 0, z, slab('smooth_stone')) if (x, -1, z) in b.b else None
    # 계단 단(7×7 반 블록 테, 한 모서리 깨짐) + 받침(5×5×4)
    for x in range(-3, 4):
        for z in range(-3, 4):
            if max(abs(x), abs(z)) == 3 and not (x >= 2 and z <= -2):
                b.set(x, 0, z, slab('smooth_stone'))
    for x in range(-2, 3):
        for z in range(-2, 3):
            for y in range(0, 4):
                b.set(x, y, z, Q)
    crest(b, 0, 1, 2, 'south', frame=0)                                     # 받침 남쪽 = 문장
    for (f, xs, zs) in (('west', (-2,), range(-1, 2)), ('east', (2,), range(-1, 2)), ('north', range(-1, 2), (-2,))):
        for x in xs:
            for z in zs:
                b.set(x, 2, z, CQ)                                           # 받침 세 면 글 띠
    for x in range(-2, 3):                                                   # 받침 윗 테(거꾸로 계단 처마, 남북)
        b.set(x, 3, 3, stairs('quartz', 'north', 'top'))
    # 몸통(3×3, 위로 가며 동쪽으로 한 칸 기움), y4..12 / 글 띠 y7 / 위 갓돌
    for y in range(4, 13):
        lean = 1 if y >= 9 else 0
        for x in range(-1, 2):
            for z in range(-1, 2):
                if y == 7:
                    s = CQ
                elif y <= 6:
                    s = CAL if (x + z + y) % 3 else Q
                else:
                    s = mixw(rng, Q, CAL, 0.55)
                b.set(x + lean, y, z, s)
    for (x, z) in ((2, -1), (2, 1)):                                         # 기운 쪽 아래 금 간 이음(한 칸 들어감)
        b.set(x, 9, z, None)
    # 꼭대기 왕관: 갓돌 y13(1×1 석영 + 둘레 금 고리), y14 금 톱니 네 모서리, y15 금 꼭지
    cx = 1
    b.set(cx, 13, 0, CQ)
    for dx in (-1, 0, 1):
        for dz in (-1, 0, 1):
            if (dx, dz) != (0, 0):
                b.set(cx + dx, 13, dz, GOLD)
    for (dx, dz) in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
        b.set(cx + dx, 14, dz, GOLD)
    b.set(cx, 14, 0, CQ)
    b.set(cx, 15, 0, GOLD)
    b._protect = getattr(b, '_protect', set()) | {(cx + dx, y, dz) for dx in (-1, 0, 1) for dz in (-1, 0, 1) for y in (13, 14, 15)}
    # 떨어진 조각(깨진 북동쪽): 받침 모서리 조각·몸통 조각
    for (x, y, z, s) in ((3, 0, -4, Q), (4, 0, -3, CAL), (4, 1, -3, slab('quartz')), (-4, 0, 3, CAL)):
        b.set(x, y, z, s)
    moss_tops(b, rng, 0.35, 1, region=lambda x, y, z: y <= 4)
    vines_on(b, rng, 4, ('north',), y_min=1, max_len=3, mats={Q})
    return finish(b)


# ====================================================================== K2 쓰러진 거상 (30×22×16)
def lying_head(b, hx, hy, hz):
    """뺨을 땅에 대고 옆으로 누운 왕관 머리. 얼굴은 남쪽(+z, 길 쪽)을 보고, 정수리·왕관은 서쪽, 턱·수염은 동쪽.
    얼굴 축: 이마→턱 = +x, 귀→귀 = y(위아래). 얼굴 면 zf 에 눈(움푹)·눈썹·코(솟음)·입(움푹)·아랫입술을 새김."""
    rx, ry, rz = 5.6, 4.6, 4.3
    zf = hz + 2
    head = set()
    for x in range(hx - 7, hx + 8):
        for y in range(-1, hy + 6):
            for z in range(hz - 6, zf + 1):
                if ((x - hx) / rx) ** 2 + ((y - hy) / ry) ** 2 + ((z - hz) / rz) ** 2 <= 1.0:
                    head.add((x, y, z))
    for (x, y, z) in head:
        hair = z <= hz - 1 or x <= hx - 4
        b.set(x, y, z, CAL if hair else Q)
    face = {(x, y) for (x, y, z) in head if z == zf}

    def F(x, y, dz, s):                                                      # 얼굴 면 기준 놓기(dz: 0 = 면, 1 = 앞으로 솟음)
        if (x, y) in face or dz > 0:
            b.set(x, y, zf + dz, s)
    for sy in (1, -1):
        for x in (hx - 1, hx):                                               # 눈(2×2 움푹)
            for y in (hy + sy, hy + 2 * sy):
                if (x, y) in face:
                    F(x, y, 0, None)
                    b.set(x, y, zf - 1, SMS)                                 # 눈동자(움푹한 안쪽 회색)
        for y in (hy + sy, hy + 2 * sy, hy + 3 * sy):                        # 눈썹(솟음)
            if (hx - 2, y) in face:
                F(hx - 2, y, 1, Q)
    for x in range(hx - 1, hx + 3):                                          # 코 등줄기 + 코끝(두 칸 솟음) + 콧방울
        F(x, hy, 1, Q)
    F(hx + 2, hy, 2, Q)
    for y in (hy - 1, hy + 1):
        F(hx + 2, y, 1, Q)
    for y in range(hy - 2, hy + 3):                                          # 입(움푹, 안쪽 회색) + 아랫입술(솟음)
        if (hx + 3, y) in face:
            F(hx + 3, y, 0, None)
            b.set(hx + 3, y, zf - 1, SMS)
    for y in range(hy - 1, hy + 2):
        F(hx + 4, y, 1, Q)
    for x in range(hx + 4, hx + 9):                                          # 수염(턱 아래 동쪽, 끝이 가늘게)
        w = 3.4 - (x - (hx + 4)) * 0.7
        for y in range(0, hy + 4):
            if abs(y - hy) > w:
                continue
            for z in range(hz - 2, zf + (1 if (x + y) % 2 else 0) + 1):
                if (x, y, z) not in b.b:
                    b.set(x, y, z, CAL)
    for (x, z) in ((hx - 1, hz - 1), (hx, hz - 1), (hx - 1, hz), (hx, hz)):  # 위쪽 귀(혹)
        t = max(y for (xx, y, zz) in head if xx == x and zz == z)
        b.set(x, t + 1, z, Q)
    # 왕관: 이마 둘레 금 띠(x = hx-3·hx-4 보이는 칸) + 정수리 쪽(서)으로 뻗은 톱니(가운데 길게)
    band = [(x, y, z) for (x, y, z) in head if x in (hx - 3, hx - 4) and y >= 0 and _exposed(b.b, (x, y, z))]
    for p in band:
        b.set(*p, GOLD)
    ring = [(x, y, z) for (x, y, z) in band if x == hx - 4]
    for k in range(8):
        a = 2 * math.pi * k / 8
        ty, tz = hy + 3.3 * math.sin(a), hz + 3.1 * math.cos(a)
        if ty < 0.5 or not ring:
            continue
        x, y, z = min(ring, key=lambda p: (p[1] - ty) ** 2 + (p[2] - tz) ** 2)
        L = 3 if k in (1, 2, 3) else 2
        for d in range(1, L + 1):
            b.set(x - d, y, z, GOLD)
    return head



def k_colossus(seed=1002):
    b = Build('쓰러진 거상', seed)
    rng = b.rng
    X0, X1, Z0, Z1 = -13, 0, -17, -6                                         # 받침
    # 둘레 옛 광장 포장(받침 앞·서쪽, 머리 쪽은 풀밭)
    cells = set()
    for x in range(-15, 6):
        for z in range(-21, 1):
            if X0 <= x <= X1 and Z0 <= z <= Z1:
                continue
            d = max(X0 - x, x - X1, Z0 - z, z - Z1, 0)
            keep = d <= 3 and (x < 2 or rng.random() < 0.3) and rng.random() < (0.92 if d <= 1 else 0.7)
            if keep:
                cells.add((x, z))
    paving_blob(b, cells, rng, moss=0.08, heave=3)
    # 받침: y0 매끈한 돌 단(반 블록 테), y1..5 몸(석영·방해석), y5 위 판, 남쪽 큰 문장, 세 면 글 띠
    for x in range(X0 - 1, X1 + 2):
        for z in range(Z0 - 1, Z1 + 2):
            edge = x in (X0 - 1, X1 + 1) or z in (Z0 - 1, Z1 + 1)
            if edge:
                if not (x >= X1 - 1 and z <= Z0 + 1):                        # 북동 모서리 단 깨짐
                    front = z == Z1 + 1 and abs(x - (X0 + X1) // 2) <= 6         # 문장 앞 단은 석영(둘레 재질 3가지)
                    b.set(x, 0, z, slab('quartz' if front else 'smooth_stone'))
            else:
                b.set(x, 0, z, SMS)
    for x in range(X0, X1 + 1):
        for z in range(Z0, Z1 + 1):
            for y in range(1, 6):
                band = y == 4 and (x in (X0, X1) or z == Z0)
                b.set(x, y, z, CQ if band else (Q if (x * 7 + z * 3 + y * 5) % 5 else CAL))
    crest(b, (X0 + X1) // 2, 1, Z1, 'south', big=True, frame=1)
    for x in range(X0, X1 + 1):                                              # 남쪽 윗 처마
        if not (-9 <= x <= -4):
            b.set(x, 5, Z1 + 1, stairs('quartz', 'north', 'top'))
    # 두 다리(발 + 발목 + 정강이·종아리, 무릎에서 부러짐). 굵기가 높이 따라 바뀜(발목 가늘고 종아리 굵게, B19).
    # 왼(서)다리는 무릎 위까지, 오른(동)다리는 종아리 중간에서 비스듬히 부러짐.
    legs = ((-10, 15, 0), (-3, 11, 1))
    Y = 6
    for (lx, top, slant) in legs:
        lz = -11
        for x in range(lx - 2, lx + 2):                                      # 발(4폭×6길이) + 발가락 경사 + 발가락 사이 홈
            for z in range(lz - 1, lz + 5):
                b.set(x, Y, z, Q)
            b.set(x, Y, lz + 5, stairs('quartz', 'north') if x != lx - 1 else slab('quartz'))
        for x in range(lx - 2, lx + 2):                                      # 샌들 끈(깎은 석영) 발등 가로
            b.set(x, Y + 1, lz + 2, CQ)
        b.set(lx - 1, Y + 1, lz + 1, CQ); b.set(lx, Y + 1, lz + 1, CQ)
        for y in range(Y + 1, top + 1):
            r = y - Y
            rx_ = 1.3 if r <= 2 else 1.8 if r <= 4 else 2.3 if r <= 7 else 1.9  # 발목 → 정강이 → 종아리 → 무릎
            rz_ = 1.4 if r <= 2 else 1.9 if r <= 4 else 2.6 if r <= 7 else 2.1
            cz = lz - 1 + (0.4 if 4 < r <= 7 else 0)                          # 종아리는 뒤(북)로 불룩
            for x in range(lx - 4, lx + 4):
                for z in range(lz - 5, lz + 3):
                    if ((x - (lx - 0.5)) / rx_) ** 2 + ((z - cz) / rz_) ** 2 > 1.0:
                        continue
                    cut = top - (1 if (x * 3 + z) % 4 == 0 else 0) - (int((x - lx) * slant) if slant else 0)
                    if y > cut:
                        continue
                    if y == Y + 1 and z >= lz + 1:
                        continue                                             # 발등 끈 자리
                    b.set(x, y, z, Q if (x + y + z) % 4 else CAL)
        moss_tops(b, rng, 0.5, top - 3, region=lambda x, y, z, lx=lx: abs(x - lx) <= 3 and -16 <= z <= -8)
    # 부러진 동쪽 다리 무릎 위 조각(받침 위·옆으로 떨어짐) — 무너진 곳 한 곳에 모음
    for (x, y, z, s) in ((-1, 6, -14, Q), (0, 6, -14, CAL), (-1, 6, -15, Q), (0, 6, -15, Q), (-1, 7, -14, Q),
                         (2, 0, -13, CAL), (3, 0, -13, Q), (2, 1, -13, Q), (2, 0, -14, Q), (3, 0, -14, CAL)):
        b.set(x, y, z, s)
    hx, hz = 8, -10
    lying_head(b, hx, 4, hz)
    b._protect = getattr(b, '_protect', set()) | {p for p, s in b.b.items() if s == GOLD}
    b._protect |= {(x, y, z) for (x, y, z) in b.b if abs(x - hx) <= 8 and abs(z - hz) <= 6}   # 머리는 재질 보정 안 함(표정 유지)
    # 부러진 홀(앞 풀밭에 두 동강) + 금 구슬 끝
    for x in range(-2, 5):
        b.set(x, 0, -2, QP('x'))
    for x in range(6, 10):
        b.set(x, 0, -3, QP('x'))
    b.set(10, 0, -3, CQ); b.set(11, 0, -3, GOLD); b.set(11, 1, -3, GOLD)
    b._protect |= {(11, 0, -3), (11, 1, -3), (10, 0, -3)}
    # 떨어진 팔 토막(머리 북쪽): 둥근 단면(지름 4) 아래팔이 남북으로 누움, 손목 쪽 주먹, 팔꿈치 쪽 부러진 면
    for z in range(-21, -15):
        for x in range(2, 7):
            for y in range(0, 4):
                if (x - 4) ** 2 + (y - 1.2) ** 2 * 1.3 <= 3.2 + (0.8 if z == -16 else 0):
                    if z == -21 and (x + y) % 2:
                        continue                                             # 부러진 면 들쭉날쭉
                    b.set(x, y, z, CAL if (x + z) % 3 == 0 else Q)
    for x in range(3, 6):                                                    # 주먹(손가락 마디 = 계단)
        for y in range(0, 3):
            b.set(x, y, -15, Q)
        b.set(x, 2, -14, stairs('quartz', 'north'))
        b.set(x, 1, -14, Q); b.set(x, 0, -14, Q)
    face_box = lambda x, z: abs(x - hx) <= 7 and abs(z - hz) <= 6           # noqa: E731
    moss_tops(b, rng, 0.25, 1, region=lambda x, y, z: x >= 2 and not face_box(x, z))
    moss_tops(b, rng, 0.2, 1, region=lambda x, y, z: face_box(x, z) and y <= 3)
    vines_on(b, rng, 10, ('north',), y_min=2, max_len=3, mats={Q, CAL})
    return finish(b)


# ====================================================================== K3 무너진 개선문 (26×12×20)
def k_arch(seed=1003):
    b = Build('무너진 개선문', seed)
    rng = b.rng
    ZA, ZB = -8, -3                                                          # 문 몸 깊이(6)
    # 포장(앞·뒤, 아치 밑은 꼭 깔림)
    cells = set()
    for x in range(-13, 13):
        for z in range(-11, 1):
            if ZA <= z <= ZB and not (-4 <= x <= 4):
                continue
            under = -4 <= x <= 4
            if under or rng.random() < (0.75 if abs(x) <= 8 else 0.35):
                cells.add((x, z))
    paving_blob(b, cells, rng, moss=0.0, heave=0)
    for x in range(-4, 5):                                                   # 아치 밑 통로 = 매끈한 돌 판 꽉
        for z in range(-11, 1):
            b.set(x, -1, z, SMS)

    def pier(x0, x1, ytop, broken=False):
        for x in range(x0 - 1, x1 + 2):                                      # 받침 단(반 칸 넓게)
            for z in range(ZA - 1, ZB + 2):
                if x in (x0 - 1, x1 + 1) or z in (ZA - 1, ZB + 1):
                    if not (-4 <= x <= 4):
                        b.set(x, 0, z, slab('smooth_stone'))
        for x in range(x0, x1 + 1):
            for z in range(ZA, ZB + 1):
                for y in range(0, ytop + 1):
                    face = z in (ZA, ZB)
                    if y <= 1:
                        s = SMS
                    elif face and (x - x0) in (1, x1 - x0 - 1) and y <= 12:
                        s = QP('y') if y <= 11 else CQ                       # 붙은 기둥 + 깎은 기둥머리
                    else:
                        s = Q if face else (Q if (x + y + z) % 3 else CAL)
                    b.set(x, y, z, s)
    pier(-11, -5, 15)
    pier(5, 11, 7, broken=True)
    # 오른(동)기둥 윗면 들쭉날쭉 + 속 금 간 벽돌 드러남
    for x in range(5, 12):
        for z in range(ZA, ZB + 1):
            h = 7 - ((x - 5) * 2 + (z * 3) % 3) // 3
            for y in range(max(2, h), 8):
                b.set(x, y, z, None)
            if 2 < h <= 7 and 0 < x - 5 < 6 and ZA < z < ZB:
                b.set(x, h - 1, z, CRK)
    # 아치(반지름 4.5 안쪽, 6.5 바깥, 가운데 x=0, 받침 y9) — 서쪽 반 + 쐐기돌 + 동쪽 두 칸만 남음
    for x in range(-4, 5):
        for y in range(9, 16):
            r = math.hypot(x, y - 9 + 0.5)
            for z in range(ZA, ZB + 1):
                if r >= 4.6 and (x <= 1 or (x == 2 and y >= 14)):
                    face = z in (ZA, ZB)
                    b.set(x, y, z, Q if face else CAL)
    for x in range(-4, 2):                                                   # 아치 밑면(안쪽) 방해석
        for y in range(9, 15):
            for z in range(ZA, ZB + 1):
                if (x, y, z) in b.b and (x, y - 1, z) not in b.b and z not in (ZA, ZB):
                    b.set(x, y, z, CAL)
    # 처마(y15, 거꾸로 계단, 남북) + 다락(y16..19, 서쪽에서 동쪽으로 계단처럼 무너짐)
    for x in range(-12, 3):
        for (z, f) in ((ZB + 1, 'north'), (ZA - 1, 'south')):
            if x <= 1:
                b.set(x, 15, z, stairs('quartz', f, 'top'))
    for x in range(-11, 2):
        for z in range(ZA, ZB + 1):
            b.set(x, 15, z, Q)
            ytop = 19 if x <= -5 else 19 - ((x + 5) * 2) // 3
            for y in range(16, ytop + 1):
                band = y == 17 and z in (ZA, ZB)
                b.set(x, y, z, CQ if band and x <= -6 else (Q if (x + y) % 4 else CAL))
    crest(b, 0, 14, ZB + 0, 'south', frame=0)                                # 쐐기돌 문장(남쪽 면)
    crest(b, 0, 14, ZA, 'north', frame=0)                                    # 뒤(북쪽)도 같은 문장
    # 무너진 돌 더미(동쪽 기둥 둘레·앞 동쪽) — 아치 밑(x -4..4)에는 없음
    pile = set()
    for x in range(5, 13):
        for z in range(-11, 1):
            if (ZA <= z <= ZB and x <= 11):
                continue
            d = math.hypot(x - 9, (z + 5.5) * 0.8)
            if d < 6.5 and rng.random() < 0.85:
                pile.add((x, z))
    for x in range(12, 13):
        for z in range(-9, -1):
            pile.add((x, z))
    rubble(b, rng, pile, {Q: 4, CAL: 3, CRK: 1}, hmax=3, moss=0.2)
    for (x, y, z, s) in ((7, 8, -5, stairs('quartz', 'east', 'top')), (12, 0, -10, slab('quartz')), (6, 0, 0, Q)):
        b.set(x, y, z, s) if (x, y - 1, z) in b.b or y == 0 else None
    # 아치 밑 통로 비움(y0..3, x -4..4)
    for x in range(-4, 5):
        for z in range(-11, 1):
            for y in range(0, 4):
                b.set(x, y, z, None)
    moss_tops(b, rng, 0.3, 2)
    vines_on(b, rng, 12, ('north', 'east'), y_min=3, max_len=4, mats={Q, CAL})
    return finish(b)


# ====================================================================== K4 옛 수도교 조각 (36×6×14)
def k_aqueduct(seed=1004):
    b = Build('옛 수도교 조각', seed)
    rng = b.rng
    ZA, ZB = -4, -1
    piers = [(-17, -15), (-9, -7), (-1, 1), (7, 9), (15, 17)]
    opens = [(-14, -10), (-6, -2), (2, 6), (10, 14)]
    BROKEN = 2                                                               # 세 번째 아치 무너짐
    for x in range(-17, 18):
        for z in range(ZA, ZB + 1):
            for y in range(0, 10):
                inside = None
                for i, (a0, a1) in enumerate(opens):
                    if a0 <= x <= a1:
                        inside = i
                c = None if inside is None else (opens[inside][0] + opens[inside][1]) / 2
                if inside is not None:
                    r = math.hypot(x - c, max(0, y - 5) * 1.0)
                    if y < 5 or r < 2.6:
                        continue
                face = z in (ZA, ZB)
                if y <= 1:
                    s = SMS
                elif y == 5 and inside is None and face:
                    s = CQ                                                   # 아치 받침돌 띠(기둥 면)
                else:
                    s = Q if (face and (x + y) % 3) else CAL
                b.set(x, y, z, s)
    for (a0, a1) in piers:                                                   # 기둥 발치 버팀(남북 한 칸)
        for x in range(a0, a1 + 1):
            for z in (ZA - 1, ZB + 1):
                b.set(x, 0, z, SMS)
                b.set(x, 1, z, slab('smooth_stone'))
    # 물길: 바닥 y9 매끈한 돌, 벽 y10..12(z ZA·ZB), 갓돌 y13 반 블록, 홈 z -3..-2 비움
    for x in range(-17, 18):
        for z in range(ZA, ZB + 1):
            b.set(x, 9, z, SMS if z in (-3, -2) else Q)
            for y in range(10, 13):
                b.set(x, y, z, (Q if (x + y) % 3 else CAL) if z in (ZA, ZB) else None)
            if z in (ZA, ZB):
                b.set(x, 13, z, slab('quartz'))
    # 무너진 세 번째 아치: 위 몸·물길을 걷고 양쪽 기둥 윗면 들쭉날쭉
    a0, a1 = opens[BROKEN]
    for x in range(a0 - 2, a1 + 3):
        for z in range(ZA - 1, ZB + 2):
            if a0 <= x <= a1:
                lim = 0 if True else 0
                for y in range(2, 14):
                    b.set(x, y, z, None)
            else:
                k = (a0 - x) if x < a0 else (x - a1)                          # 끊긴 끝에서 거리 1..2
                cut = 7 + k * 2 + ((z * 5 + x) % 3)
                for y in range(cut, 14):
                    b.set(x, y, z, None)
    for x in range(a0 - 2, a1 + 3):                                          # 끊긴 면에 속 금 간 벽돌
        for z in range(ZA, ZB + 1):
            col = [y for y in range(2, 14) if (x, y, z) in b.b]
            if col and (x in (a0 - 1, a1 + 1)):
                b.set(x, max(col), z, CRK)
    pile = set()
    for x in range(a0 - 1, a1 + 2):
        for z in range(ZA - 2, ZB + 3):
            if math.hypot(x - (a0 + a1) / 2, (z + 2.5) * 1.4) < 4.2 and rng.random() < 0.9:
                pile.add((x, z))
    rubble(b, rng, pile, {CAL: 3, Q: 2, CRK: 2, SMS: 1}, hmax=3, moss=0.25)
    for x in range(-17, 18):                                                 # 갓돌 빠짐: 서쪽 끝은 계단처럼 무너지고 군데군데 빠짐
        for z in (ZA, ZB):
            gone = x <= -16 or (x * 7 + z * 3) % 11 == 0
            if gone:
                b.set(x, 13, z, None)
                if x == -17:
                    b.set(x, 12, z, None)
    for (x, z) in ((-18, -2), (-18, -3), (18, -3)):                          # 양 끝 끊긴 자리 조각
        b.set(x, 0, z, CAL)
    b.set(-18, 1, -3, slab('quartz'))
    crest(b, -8, 7, ZB, 'south', frame=0)                                    # 둘째 기둥 위 남쪽 면 문장
    crest(b, 12, 8, ZB, 'south', frame=0) if False else None
    # 물길 홈 바닥 이끼 + 덩굴
    for x in range(-17, 18):
        for z in (-3, -2):
            if (x, 9, z) in b.b and (x, 10, z) not in b.b and rng.random() < 0.3:
                b.set(x, 10, z, MOSS)
    vines_on(b, rng, 22, ('north', 'south'), y_min=3, max_len=5, mats={Q, CAL})
    moss_tops(b, rng, 0.25, 2, region=lambda x, y, z: y < 9 or (a0 - 3 <= x <= a1 + 3))
    return finish(b)


# ====================================================================== 덧입힌 판(작은 흔적 세트)
WAYS = [('way2_w1_signpost', '갈림길 이정표'), ('way2_w2_well', '길가 우물'), ('way2_w3_pavilion', '여행자 쉼터 정자'),
        ('way2_w4_camp', '여행자 야영지'), ('way2_w5_stone_bridge', '작은 돌 아치 다리'), ('way2_w6_plank_bridge', '나무 다리'),
        ('way2_w7_statue', '길가 기사 성상'), ('way2_w8_cairn', '돌무덤 케른'), ('way2_w9_ruin_arch', '폐허 아치 문'),
        ('way2_w10_coach_stop', '마차 정류장'), ('way2_w11_pilgrim_altar', '순례자 제단'), ('way2_w12_checkpoint', '검문 초소'),
        ('way2_w13_stone_circle', '거석 고리'), ('way2_w14_hut', '여행자 오두막'), ('way2_w15_waterwheel', '물레방아')]
# 길이 구조물을 지나는 것(다리·아치·초소·고리 문): 가운데 남북 통로 (가운데 x, 반폭)
THROUGH = {'way2_w5_stone_bridge': (0, 2), 'way2_w6_plank_bridge': (0, 2), 'way2_w9_ruin_arch': (0.5, 4.5),
           'way2_w12_checkpoint': (0.5, 1.5), 'way2_w13_stone_circle': (0.5, 3)}
CLEAR = 3                                                                    # 길·입구·우물 둘레 비울 칸


def load_orig(key):
    return _sl.read_schem(os.path.join(ORIG, 'bt_' + key + '.schem'))


def zones(key, O):
    """덧붙임 금지 판정과 근거. 반환 (forbid(x,z)->이유 또는 None, 상자, 정보)."""
    xs = [p[0] for p in O]; zs = [p[2] for p in O]
    box = (min(xs), max(xs), min(zs), max(zs))
    front = box[3]
    doors = [(x, z) for (x, y, z), s in O.items() if '_door' in s and 'half=lower' in s]
    water = [(x, z) for (x, y, z), s in O.items() if _sl.name_of(s) == 'water']
    wells = [(x, z) for (x, z) in water] if key == 'way2_w2_well' else []
    river = None
    if water and key != 'way2_w2_well':
        wz = [z for _, z in water]
        river = (min(wz), max(wz))
    thr = THROUGH.get(key)

    def forbid(x, z):
        if box[0] <= x <= box[1] and box[2] <= z <= box[3]:
            return '원래 상자'
        d = max(box[0] - x, x - box[1], box[2] - z, z - box[3], 0)
        if d < 2 or d > 6:
            return '둘레 2–6칸 밖'
        if z > front - CLEAR:
            return '앞 길 3칸'
        if thr and abs(x - thr[0]) <= thr[1] + CLEAR:
            return '지나는 길 3칸'
        if river and river[0] - 1 <= z <= river[1] + 1:
            return '물길·물가 1칸'
        for (dx_, dz_) in doors:
            if max(abs(x - dx_), abs(z - dz_)) <= CLEAR:
                return '문 3칸'
        for (wx, wz) in wells:
            if max(abs(x - wx), abs(z - wz)) <= CLEAR + 1:
                return '우물 둘레 3칸'
        return None
    info = {'상자': box, '문': doors, '물길z': river, '우물물칸': len(wells), '지나는길': thr}
    return forbid, box, info


def el_crest_stone(rng, standing=True, big=False):
    """문장 박힌 돌. 서 있는 것: 폭 5(큰 경유지는 5·7)×두께 2×높이 5–6(큰 경유지 6–7), 남쪽 면 문장, 한쪽 윗모서리 깨짐.
    누운 것: 폭 5×길이 7, 문장이 위."""
    e = Build('e', rng.randint(0, 9999))
    e._protect = set()
    if standing:
        w = rng.choice((5, 7)) if big else 5
        h = rng.choice((6, 7)) if big else rng.choice((5, 6))
        hw = w // 2
        brk = rng.choice((-1, 1))
        for u in range(-hw, hw + 1):
            for t in (0, -1):
                e.set(u, -1, t, Q)
                for v in range(0, h):
                    cut = (u * brk >= hw - (v - (h - 3))) if v >= h - 2 else False
                    if cut:
                        continue
                    tt = t - (1 if v >= h - 2 and rng.random() < 0.0 else 0)
                    e.set(u, v, tt, Q)
        crest(e, 0, 2 if h >= 6 else 1, 0, 'south', frame=0)
        e.set(0, h, -1, MOSS) if (0, h - 1, -1) in e.b else None
    else:
        for u in range(-2, 3):
            for v in range(-3, 4):
                e.set(u, -1, v, Q)
                if abs(v) <= 3:
                    e.set(u, 0, v, Q)
        crest(e, 0, 0, 1, 'up', frame=0)
        e.set(-2, 0, -3, None); e.set(2, 1, 3, MOSS)
    return e


def el_column(rng):
    """쓰러진 기둥 토막: 받침(깎은 석영) 위 부러진 밑동 + 넘어진 몸통(길이 4–6, 끝에 기둥머리)."""
    e = Build('e', rng.randint(0, 9999))
    e._protect = set()
    L = rng.randint(4, 6)
    hs = rng.randint(1, 3)
    e.set(0, 0, 0, CQ)
    for y in range(1, 1 + hs):
        e.set(0, y, 0, QP('y'))
    for k in range(2, 2 + L):
        e.set(k, 0, 0, QP('x'))
    e.set(2 + L, 0, 0, CQ)
    for k in sorted(rng.sample(range(2, 2 + L), 2)):
        e.set(k, 1, 0, MOSS)
    return e


def el_paving(rng, n):
    e = Build('e', rng.randint(0, 9999))
    e._protect = set()
    cs = blob(rng, 0, 0, n, stretch=(1.0, 0.45))
    paving_blob(e, cs, rng, moss=0.12, heave=1)
    return e


def rot(e, k):
    """Build 를 y 축으로 k×90° 돌림(블록 방향 포함)."""
    from kit2 import rot_state, rot_xz
    o = Build('e', 1)
    o._protect = set()
    for (x, y, z), s in e.b.items():
        nx, nz = rot_xz(x, z, k)
        o.b[(nx, y, nz)] = rot_state(s, k)
        if (x, y, z) in e._protect:
            o._protect.add((nx, y, nz))
    return o


def place(b, e, forbid, taken, rng, prefer, tries=100000):
    """요소 e 를 금지·겹침 없이, 다른 요소와 3칸 띄워 놓는다. prefer(x,z) 작을수록 좋은 자리. 반환 놓은 칸 또는 None."""
    fx = {(x, z) for (x, y, z) in e.b}
    box = b._box
    cands = []
    for ax in range(box[0] - 9, box[1] + 10):
        for az in range(box[2] - 9, box[3] + 10):
            cands.append((prefer(ax, az) + rng.random() * 3, ax, az))
    cands.sort()
    for _, ax, az in cands[:tries]:
        ok = True
        for (x, z) in fx:
            q = (x + ax, z + az)
            if forbid(*q) or any(max(abs(q[0] - t[0]), abs(q[1] - t[1])) < 3 for t in taken):
                ok = False
                break
        if not ok:
            continue
        cells = []
        for (x, y, z), s in e.b.items():
            p = (x + ax, y, z + az)
            b.b[p] = s
            cells.append(p)
            if (x, y, z) in e._protect:
                b._protect.add(p)
        for (x, z) in fx:
            taken.add((x + ax, z + az))
        return cells, (ax, az)
    return None


def make_way(key, name, seed):
    O = load_orig(key)
    b = Build(f'옛 왕국 흔적 — {name}' if False else f'{name}(옛 왕국 흔적)', seed)
    b.b = dict(O)
    b._protect = set()
    forbid, box, info = zones(key, O)
    b._box = box
    b._orig = dict(O)
    b._info = info
    rng = b.rng
    big = len(O) >= 1000
    taken = set()
    log = []
    cx = (box[0] + box[1]) / 2.0
    zfront = box[3]

    def side_pref(sgn, zpref):
        return lambda x, z: abs((x - cx) * sgn - ((box[1] - box[0]) / 2.0 + 4)) + abs(z - zpref) * 0.6

    sgn = rng.choice((-1, 1))
    plan = [('문장 돌', el_crest_stone(rng, True, big), side_pref(sgn, zfront - 5))]
    if big:
        plan.append(('문장 돌(누움)', el_crest_stone(rng, False), side_pref(-sgn, (box[2] + zfront) / 2)))
    plan.append(('옛 포장 조각', el_paving(rng, rng.randint(12, 20) if big else rng.randint(9, 14)), side_pref(sgn, zfront - 9)))
    plan.insert(1, ('쓰러진 기둥 토막', el_column(rng), lambda x, z: abs(z - (box[2] - 4)) + abs(x - cx) * 0.3))
    if big:
        plan.append(('옛 포장 조각', el_paving(rng, rng.randint(8, 12)), side_pref(-sgn, box[2] + 2)))
    for (label, e, pref) in plan:
        done = None
        for k in rng.sample(range(4), 4) if label != '문장 돌' else [0]:
            e2 = rot(e, k) if k else e
            done = place(b, e2, forbid, taken, rng, pref)
            if done:
                break
        if not done and label == '문장 돌':                                   # 남쪽 면이 안 맞으면 돌려서라도
            for k in (1, 3, 2):
                done = place(b, rot(e, k), forbid, taken, rng, pref)
                if done:
                    break
        log.append({'요소': label, '자리': done[1] if done else None, '칸': len(done[0]) if done else 0})
    b._log = log
    return finish(b)


# ====================================================================== 목록
BIGS = [('kd_milestone', '옛 왕국 1. 왕의 길 이정표', k_milestone),
        ('kd_colossus', '옛 왕국 2. 쓰러진 거상', k_colossus),
        ('kd_arch', '옛 왕국 3. 무너진 개선문', k_arch),
        ('kd_aqueduct', '옛 왕국 4. 옛 수도교 조각', k_aqueduct)]
DESIGNS = list(BIGS)
for _i, (_k, _n) in enumerate(WAYS):
    DESIGNS.append(('kd_way_' + _k, f'옛 왕국 덧입힘 {_i + 1}. {_n}', (lambda k=_k, n=_n, s=2000 + _i: make_way(k, n, s))))


# ====================================================================== 파이프라인
def norm(b):
    for k_, v_ in list(b.b.items()):
        if v_ is None:
            del b.b[k_]
            continue
        if '[' not in v_ and (v_ in ('basalt', 'polished_basalt', 'hay_block', 'bone_block', 'quartz_pillar') or v_.endswith(('_log', '_wood', '_stem'))):
            b.b[k_] = v_ + '[axis=y]'
    return b


def _floating_new(b, scope):
    fl = set(b.floating())
    n = 0
    for p in list(fl):
        if p in scope:
            b.b.pop(p, None); n += 1
    return n


def build(key, title, fn):
    import rules
    import leakcheck
    b = fn()
    prot = set(getattr(b, '_protect', set()))
    orig = getattr(b, '_orig', None)
    norm(b)
    g1 = leakcheck.repair_half_gaps(b)
    rr = rules.apply_rules(b, title, key)
    norm(b)
    g2 = leakcheck.repair_half_gaps(b)
    norm(b)
    b._protect = prot
    restored = 0
    if orig is not None:                                                     # 원래 상자 안은 원래 그대로(칸마다)
        x0, x1, z0, z1 = b._box
        ys = [p[1] for p in orig]
        for p in list(b.b):
            if x0 <= p[0] <= x1 and z0 <= p[2] <= z1 and p not in orig:
                del b.b[p]; restored += 1
        for p, s in orig.items():
            if b.b.get(p) != s:
                b.b[p] = s; restored += 1
        scope = {p for p in b.b if p not in orig}
    else:
        scope = None
    tm = tame(b, scope)
    g3 = leakcheck.repair_half_gaps(b) if orig is None else 0
    fl = _floating_new(b, scope if scope is not None else set(b.b))
    if orig is not None:
        for p, s in orig.items():
            if b.b.get(p) != s:
                b.b[p] = s; restored += 1
    rr['반칸틈 보수'] = [g1, g2, g3]
    rr['재질창 보정칸'] = tm
    rr['뜬 새 블록 걷음'] = fl
    if orig is not None:
        rr['원래칸 되돌림'] = restored
        rr['덧붙임'] = getattr(b, '_log', [])
        rr['금지 근거'] = {k: (list(v) if isinstance(v, tuple) else v) for k, v in b._info.items()}
    return b, rr


def _sel(args):
    only = set(args)
    return [d for d in DESIGNS if not only or d[0] in only]


def cmd_orig(args):
    os.makedirs(ORIG, exist_ok=True)
    out = {}
    for k, _n in WAYS:
        src = os.path.join(GAME_SCH, 'bt_' + k + '.schem')
        dst = os.path.join(ORIG, 'bt_' + k + '.schem')
        shutil.copy2(src, dst)
        h1 = hashlib.sha256(open(src, 'rb').read()).hexdigest()
        h2 = hashlib.sha256(open(dst, 'rb').read()).hexdigest()
        out[k] = {'원본': src, '해시': h1, '복사본같음': h1 == h2, '수정시각': time.strftime('%Y-%m-%d %H:%M:%S', time.localtime(os.path.getmtime(src)))}
        print(k, h1[:12], h1 == h2, out[k]['수정시각'])
    json.dump(out, open(os.path.join(ORIG, '_해시.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)


def cmd_snap(args):
    os.makedirs(SNAP, exist_ok=True)
    for key, title, fn in _sel(args):
        t = time.time()
        b, rr = build(key, title, fn)
        d = {'g': GROUP, 'key': key, 'title': title, 'b': dict(b.b), 'rules': rr, 'protect': sorted(b._protect)}
        if hasattr(b, '_orig'):
            d['orig'] = b._orig; d['box'] = b._box
        pickle.dump(d, open(os.path.join(SNAP, key + '.pkl'), 'wb'))
        (x0, y0, z0), (x1, y1, z1) = b.bounds()
        print(key, '크기', [x1 - x0 + 1, z1 - z0 + 1, y1 + 1], '블록', len(b.b), f'{time.time() - t:.1f}s',
              {k: v for k, v in rr.items() if k not in ('금지 근거',)}, flush=True)


def passage_way(d):
    """덧입힌 판: 새 블록 중 금지 칸(길·통로·물길·문·우물 둘레 3칸·원래 상자) 수, 원래 상자 안 칸 차이."""
    B, O = d['b'], d['orig']
    key = d['key'][len('kd_way_'):]
    forbid, box, info = zones(key, O)
    new = [p for p in B if p not in O]
    why = {}
    for (x, y, z) in new:
        r = forbid(x, z)
        if r:
            why[r] = why.get(r, 0) + 1
    x0, x1, z0, z1 = box
    ys = [p[1] for p in O] + [p[1] for p in B]
    diff = 0
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            for y in range(min(ys), max(ys) + 1):
                if B.get((x, y, z)) != O.get((x, y, z)):
                    diff += 1
    import passcheck
    ro = passcheck.walk_reach(O)
    rn = passcheck.walk_reach(B)
    inbox = lambda p: x0 <= p[0] <= x1 and z0 <= p[2] <= z1           # noqa: E731
    lost = [p for p in ro if inbox(p) and p not in rn]
    return {'새블록': len(new), '금지칸 새블록': why, '원래상자 칸차이': diff, '원래블록': len(O),
            '원래에서 걸어 닿던 칸 잃음': len(lost), '잃은예': lost[:3]}


def passage_arch(B):
    bad = [(x, y, z) for x in range(-4, 5) for z in range(-11, 1) for y in (0, 1) if (x, y, z) in B]
    noground = [(x, z) for x in range(-4, 5) for z in range(-11, 1) if (x, -1, z) not in B]
    clear = min(min([y for y in range(0, 20) if (x, y, z) in B] or [99]) for x in range(-3, 4) for z in range(-8, -2))
    return {'아치밑 y0·1 막힌칸': len(bad), '막힌예': bad[:3], '아치밑 발밑없음': len(noground), '아치밑 최소 빈높이': clear}


def cmd_check(args):
    import check09
    import climbcheck
    os.makedirs(QA, exist_ok=True)
    outp = os.path.join(QA, '검사.json')
    res = json.load(open(outp, encoding='utf-8')) if os.path.exists(outp) and args else {}
    for key, title, fn in _sel(args):
        d = pickle.load(open(os.path.join(SNAP, key + '.pkl'), 'rb'))
        B = d['b']
        t = time.time()
        try:
            r = check09.check(B, key)
        except Exception as e:
            r = {'오류': repr(e)}
        if 'orig' in d:                                                      # 원래 설계 자체의 값(덧입힘 전후 비교용)
            try:
                r0 = check09.check(d['orig'], key)
                r['원래값'] = {k: r0.get(k) for k in ('문문제', '뜬블록', '반칸틈', '사다리', '창없는방')}
            except Exception as e:
                r['원래값'] = {'오류': repr(e)}
            r['지나다님'] = passage_way(d)
            scope = {p for p in B if p not in d['orig']}
        else:
            scope = None
            if key == 'kd_arch':
                r['지나다님'] = passage_arch(B)
        bad, nvis = mix_windows(B, scope)
        r['재질창'] = {'보이는칸': nvis, '4가지↑창': len(bad), '예': [(list(w), f) for w, f in bad[:3]]}
        try:
            c = climbcheck.report(B, rooms_too=len(B) <= 60000)
            r['오르기'] = {k: (len(v) if isinstance(v, list) else v) for k, v in c.items()}
        except Exception as e:
            r['오르기'] = {'오류': repr(e)}
        xs = [p[0] for p in B]; ys = [p[1] for p in B]; zs = [p[2] for p in B]
        r['크기(동서·남북·높이)'] = [max(xs) - min(xs) + 1, max(zs) - min(zs) + 1, max(ys) + 1]
        r['금칸'] = sum(1 for s in B.values() if s == GOLD)
        r['깎은석영칸'] = sum(1 for s in B.values() if s == CQ)
        r['제목'] = title; r['규칙'] = d.get('rules')
        res[key] = r
        print(key, f'{time.time() - t:.1f}s', {a: v for a, v in r.items() if a not in ('원형', '규칙', '제목')}, flush=True)
        json.dump(res, open(outp, 'w', encoding='utf-8'), ensure_ascii=False, indent=0, default=str)


def _props():
    real = json.load(open(PROPS, encoding='utf-8'))
    WOODS = ['oak', 'spruce', 'jungle', 'acacia', 'dark_oak', 'mangrove', 'cherry', 'pale_oak', 'bamboo', 'crimson', 'warped']
    COLORS = ['white', 'orange', 'magenta', 'light_blue', 'yellow', 'lime', 'pink', 'gray', 'light_gray', 'cyan', 'purple',
              'blue', 'brown', 'green', 'red', 'black']
    for w in WOODS:
        for suf, src in (('_hanging_sign', 'spruce_hanging_sign'), ('_wall_sign', 'spruce_wall_sign'), ('_sign', 'spruce_sign')):
            if src in real:
                real.setdefault(w + suf, real[src])
        for suf in ('_door', '_stairs', '_slab', '_fence', '_trapdoor', '_fence_gate'):
            if 'spruce' + suf in real:
                real.setdefault(w + suf, real['spruce' + suf])
    for c in COLORS:
        real.setdefault(c + '_bed', [['facing', 'occupied', 'part']])
    p = os.path.join(QA, '_속성기준.json')
    os.makedirs(QA, exist_ok=True)
    json.dump(real, open(p, 'w', encoding='utf-8'))
    return p


def cmd_schem(args):
    os.makedirs(SCHEM, exist_ok=True)
    props = _props()
    outp = os.path.join(QA, '설계도.json')
    res = json.load(open(outp, encoding='utf-8')) if os.path.exists(outp) and args else {}
    for key, title, fn in _sel(args):
        d = pickle.load(open(os.path.join(SNAP, key + '.pkl'), 'rb'))
        b = Build(title.split('. ', 1)[-1], 1)
        b.b = dict(d['b'])
        errs = _sl.validate([_sl.bare(v) for v in b.b.values()], JAR, props)
        path = os.path.join(SCHEM, 'bt_' + key + '.schem')
        W, H, L, npal = b.save_schem(path)
        back = _sl.read_schem(path)
        want = {k: (v if '{T=' in v else _sl.bare(v)) for k, v in b.b.items()}
        same = back == want
        r = {'설계도': path, '크기(가로X·높이·세로Z)': [W, H, L], '팔레트': npal, '이름속성오류': errs, '왕복일치': same}
        if 'orig' in d:                                                      # 저장한 설계도에서 원래 블록이 그대로인지 한 번 더
            O = d['orig']
            r['원래블록 다름(저장본)'] = sum(1 for p, s in O.items() if back.get(p) != s)
            r['표지판글'] = sum(1 for v in back.values() if '{T=' in v)
        res[key] = r
        print(key, [W, H, L], '오류', len(errs), errs[:4], '왕복', same, r.get('원래블록 다름(저장본)', ''), flush=True)
    json.dump(res, open(outp, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)


def cmd_pics(args):
    import render09
    from PIL import Image
    os.makedirs(PRE, exist_ok=True)
    ims = []
    for key, title, fn in _sel(args):
        d = pickle.load(open(os.path.join(SNAP, key + '.pkl'), 'rb'))
        B = d['b']
        xs = [p[0] for p in B]; ys = [p[1] for p in B]; zs = [p[2] for p in B]
        W, L, Hh = max(xs) - min(xs) + 1, max(zs) - min(zs) + 1, max(ys) + 1
        big = max(W, L)
        a = 13 if big <= 24 else 10 if big <= 40 else 7
        p = os.path.join(PRE, key + '.png')
        BU = {(x, y + 1, z): s for (x, y, z), s in B.items() if y >= -1}     # 땅 윗면(y-1) 포장도 보이게 한 칸 올려 그림
        _sl.render(BU, p, f'{title}  {W}×{L}×높이 {Hh}  (땅 윗면 포함)', a=a)
        render09.elev_sheet(B, os.path.join(PRE, key + '_정면도.png'), f'{title}  {W}×{L}×높이 {Hh}',
                            before=d.get('orig'))
        print(key, 'png', flush=True)
    if args:
        return
    for key, title, fn in DESIGNS:
        im = Image.open(os.path.join(PRE, key + '.png')).convert('RGB')
        im.thumbnail((900, 700))
        ims.append(im)
    cols = 4
    cw = max(i.width for i in ims); ch = max(i.height for i in ims)
    rows = (len(ims) + cols - 1) // cols
    sheet = Image.new('RGB', (cw * cols, ch * rows), 'white')
    for i, im in enumerate(ims):
        sheet.paste(im, ((i % cols) * cw, (i // cols) * ch))
    sheet.save(os.path.join(PRE, 'kd_모음.png'))
    print('모음', sheet.size)


if __name__ == '__main__':
    mode, rest = sys.argv[1], sys.argv[2:]
    {'orig': cmd_orig, 'snap': cmd_snap, 'check': cmd_check, 'schem': cmd_schem, 'pics': cmd_pics}[mode](rest)
