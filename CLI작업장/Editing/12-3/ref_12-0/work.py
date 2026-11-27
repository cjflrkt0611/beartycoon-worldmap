"""12-0 설계도 전수 검사 일꾼(읽기만). python -I -X utf8 work.py <i> <n> [key...]
check09.check + climbcheck.report + 이 검토용 덧검사(정문 점프·문 앞 2칸·2층 바깥문·사다리 위치·계단 위치·층고) → part_<i>.json"""
import sys, os, json, time, traceback
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import ld  # noqa: E402
import check09, climbcheck, passcheck as PC  # noqa: E402
from entrycheck import passable, nm, D4  # noqa: E402
from schemlib import Build  # noqa: E402
import windowplan as W  # noqa: E402

BIG = 40000


def is_glass(s):
    return bool(s) and 'glass' in s


def top_of(s, yy):
    n = nm(s)
    if n.endswith('_slab'):
        return yy + 0.5 if 'type=bottom' in s or 'type=' not in s else yy + 1.0
    if n.endswith('_stairs'):
        return yy + 0.5 if 'half=top' not in s else yy + 1.0
    if n.endswith(('_fence', '_wall', '_fence_gate')) and 'open=true' not in s:
        return yy + 1.5
    return yy + 1.0


def surf(B, x, z, yref):
    """yref(발 높이 칸)부터 아래로 4칸 안에서 처음 만나는 단단한 블록의 윗면 높이. y<0 빈칸이면 세계 땅(0)."""
    for yy in range(yref, yref - 5, -1):
        s = B.get((x, yy, z))
        if s is not None and not passable(s):
            return top_of(s, yy)
        if s is None and yy == -1:
            return 0.0
    return None


def sky_open(B, x, y, z, ymax):
    return all(passable(B.get((x, yy, z))) or is_glass(B.get((x, yy, z))) and False for yy in range(y + 2, ymax + 2))


def path_ok(B, x, z, h0, dx, dz, steps=3):
    """(x,z) 발 높이 h0 에서 (dx,dz) 로 steps 칸 걸을 때 점프(반 칸 넘는 오르내림) 없이 갈 수 있나. 반환 (ok, 걸린 단 차)."""
    h = h0
    cx, cz = x, z
    for k in range(steps):
        cx += dx; cz += dz
        yref = int(h) if h == int(h) else int(h)
        hn = surf(B, cx, cz, yref)
        if hn is None:
            return False, 9.0
        fy = int(hn) if hn == int(hn) else int(hn)
        if not (passable(B.get((cx, fy if hn == int(hn) else fy + 1, cz))) and passable(B.get((cx, (fy if hn == int(hn) else fy + 1) + 1, cz)))):
            return False, 8.0                                           # 발·머리 칸 막힘
        if abs(hn - h) > 0.5:
            return False, abs(hn - h)
        h = hn
    return True, 0.0


def door_extra(B, ymax):
    """정문 점프·문 앞뒤 2칸·위층 바깥문 발판."""
    jump, two, upper = [], [], []
    import entrycheck
    for (x, y, z, f) in entrycheck.doors(B):
        dx, dz = D4.get(f, (0, 1))
        ext = []
        for k in (1, -1):
            ok = False
            for t in range(1, 7):
                cx, cz = x + dx * k * t, z + dz * k * t
                if not (passable(B.get((cx, y, cz))) and passable(B.get((cx, y + 1, cz)))):
                    break
                if sky_open(B, cx, y, cz, ymax):
                    ok = True; break
            if ok:
                ext.append(k)
        # 문 앞뒤 2칸(둘째 칸) 발·머리
        for k in (1, -1):
            cx, cz = x + dx * k * 2, z + dz * k * 2
            s0 = B.get((cx, y, cz))
            step = s0 is not None and not passable(s0) and top_of(s0, y) <= y + 0.5 and passable(B.get((cx, y + 2, cz)))
            if not step and not (passable(s0) and passable(B.get((cx, y + 1, cz)))):
                c1 = (x + dx * k, z + dz * k)
                side_free = any(passable(B.get((c1[0] + sx, y, c1[1] + sz))) and passable(B.get((c1[0] + sx, y + 1, c1[1] + sz)))
                                for sx, sz in ((dz, dx), (-dz, -dx)))
                two.append(dict(문=[x, y, z], 쪽='앞' if k == 1 else '뒤', 칸=[cx, y, cz], 블록=B.get((cx, y, cz)) or B.get((cx, y + 1, cz)),
                                옆빠짐=side_free))
        h0 = surf(B, x, z, y - 1) if not passable(B.get((x, y - 1, z))) else y
        h0 = float(y) if h0 is None else h0
        for k in ext:
            fx, fz = x + dx * k, z + dz * k
            h1 = surf(B, fx, fz, y)
            drop = None if h1 is None else h0 - h1
            if y >= 3 and (h1 is None or (drop is not None and drop >= 2)):
                # 바깥으로 열린 위층 문인데 문 앞에 발판 없음
                upper.append(dict(문=[x, y, z], 앞칸=[fx, y, fz], 낙차=None if drop is None else round(drop, 1)))
                continue
            if y > 3:
                continue
            best = None
            for (ddx, ddz) in ((dx * k, dz * k),):
                ok, d = path_ok(B, x, z, h0, ddx, ddz, 3)
                if ok:
                    best = 'ok'; break
                # 첫 칸에서 옆으로 꺾기
                if h1 is not None and abs(h1 - h0) <= 0.5:
                    for sx, sz in ((dz, dx), (-dz, -dx)):
                        ok2, d2 = path_ok(B, fx, fz, h1, sx, sz, 2)
                        if ok2:
                            best = 'ok'; break
                if best != 'ok':
                    best = d
            if best != 'ok':
                jump.append(dict(문=[x, y, z], 쪽='앞' if k == 1 else '뒤', 단차=best, 발밑=h0, 앞칸높이=h1))
    return jump, two, upper


def ladder_extra(B):
    bad = []
    IN = PC.FACING_IN
    for (x, z, f, run) in PC.ladders(B):
        if len(run) < 2:
            continue
        ix, iz = IN.get(f, (0, 1))
        ym = run[len(run) // 2]
        sx, sz = x + ix, z + iz
        sup = B.get((sx, ym, sz))
        if sup is None or passable(sup):
            bad.append(dict(사다리=[x, run[0], z], 길이=len(run), 이유='뒤 받침 없음'))
            continue
        nb = 0
        for ddx, ddz in D4.values():
            q = (sx + ddx, ym, sz + ddz)
            if (q[0], q[2]) == (x, z):
                continue
            s = B.get(q)
            if s is not None and not passable(s):
                nb += 1
        # 사다리 칸 양옆(벽 방향과 직각) 칸 비었는지
        side = sum(1 for ddx, ddz in ((iz, ix), (-iz, -ix)) if passable(B.get((x + ddx, ym, z + ddz))))
        if nb == 0 and side == 2:
            bad.append(dict(사다리=[x, run[0], z], 길이=len(run), 이유='홀로 선 기둥에 매달림(방 한가운데)'))
    return bad


def stair_extra(B, rooms_cells):
    out = []
    for comp in climbcheck.stair_runs(B):
        covered = sum(1 for c in comp if any(not passable(B.get((c[0], c[1] + k, c[2]))) for k in range(2, 9))) >= len(comp) / 2
        if not covered:
            continue
        win = []
        touch = 0
        for (x, y, z) in comp:
            for yy in (y, y + 1, y + 2):
                for ddx, ddz in D4.values():
                    s = B.get((x + ddx, yy, z + ddz))
                    if is_glass(s) and (x + ddx, yy, z + ddz) not in win:
                        # 유리 너머가 바깥(창)이어야 창으로 셈
                        win.append((x + ddx, yy, z + ddz))
            for ddx, ddz in D4.values():
                s = B.get((x + ddx, y + 1, z + ddz))
                if s is not None and not passable(s) and not nm(s).endswith(('_stairs', '_slab')) and not is_glass(s):
                    touch += 1
        top = max(comp, key=lambda c: c[1])
        ent = dict(계단맨위=list(top), 단수=len(comp))
        if win:
            ent['창가림'] = [list(w) for w in win[:4]]; ent['창칸수'] = len(win)
        if touch == 0 and len(comp) >= 3:
            ent['벽에안붙음'] = True
        if len(ent) > 2:
            out.append(ent)
    return out


def room_heights(B):
    b = Build('c', 1); b.b = B
    ctx = W.Ctx(b)
    rooms = [c for c in W._rooms(b, ctx) if len(c) >= 9]
    FURN = climbcheck.FURN
    low, high, info = [], [], []
    for comp in rooms:
        y = comp[0][1]
        hs = sorted(W._clear_h(B, x, y, z, cap=16) for (x, _, z) in comp)
        hmax = hs[-1]; hmed = hs[len(hs) // 2]
        furn = sum(1 for (x, _, z) in comp for yy in (y, y + 1) if any(t in (B.get((x, yy, z)) or '') for t in FURN))
        info.append((y, len(comp), hmed, hmax, furn))
        if hmax < 3 and furn:
            low.append(dict(바닥=list(comp[len(comp) // 2]), 칸=len(comp), 층고=hmax, 살림=furn))
        if hmed > 7 and hmed < 16:
            high.append(dict(바닥=list(comp[len(comp) // 2]), 칸=len(comp), 층고중간=hmed, 층고최대=hmax))
    return low, high, len(rooms), set(c for comp in rooms for c in comp)


def shape_info(B):
    up = {p: s for p, s in B.items() if p[1] >= 0}
    if not up:
        up = B
    hm = {}
    for (x, y, z), s in up.items():
        if (x, z) not in hm or y > hm[(x, z)]:
            hm[(x, z)] = y
    xs = [p[0] for p in hm]; zs = [p[1] for p in hm]
    x0, z0 = min(xs), min(zs)
    return dict(폭동서=max(xs) - x0 + 1, 폭남북=max(zs) - z0 + 1, 높이=max(hm.values()) + 1, 바닥칸=len(hm),
                hm=[[x - x0, z - z0, h] for (x, z), h in hm.items()])


def run(key, path):
    t = time.time()
    B, info = ld.load(path)
    r = {'경로': path, '설계도정보': {k: v for k, v in info.items()}, '블록': len(B)}
    if not B:
        r['오류'] = '빈 설계도'; return r
    ymax = max(p[1] for p in B)
    r['모양'] = shape_info(B)
    try:
        r['check09'] = check09.check(dict(B), key)
    except Exception as e:
        r['check09'] = {'오류': repr(e), 'tb': traceback.format_exc()[-800:]}
    try:
        cr = climbcheck.report(B, rooms_too=len(B) <= 60000)
        r['오르기'] = {'위층방': cr['위층방'], '못닿는방': cr['못닿는방'], '사다리': cr['사다리'], '계단': cr['계단']}
        if len(B) > 60000:
            r['오르기']['큰배치'] = '방 검사 생략'
    except Exception as e:
        r['오르기'] = {'오류': repr(e), 'tb': traceback.format_exc()[-800:]}
    try:
        j, two, up = door_extra(B, ymax)
        r['정문점프'] = j; r['문앞2칸'] = two; r['위층바깥문'] = up
    except Exception as e:
        r['문덧검사오류'] = repr(e) + traceback.format_exc()[-600:]
    try:
        r['사다리위치'] = ladder_extra(B)
    except Exception as e:
        r['사다리위치오류'] = repr(e)
    if len(B) <= BIG:
        try:
            low, high, nroom, cells = room_heights(B)
            r['층고낮음'] = low; r['층고높음'] = high; r['방수'] = nroom
            r['계단위치'] = stair_extra(B, cells)
        except Exception as e:
            r['방덧검사오류'] = repr(e) + traceback.format_exc()[-600:]
    else:
        try:
            r['계단위치'] = stair_extra(B, set())
        except Exception as e:
            r['방덧검사오류'] = repr(e)
        r['큰배치'] = True
    r['초'] = round(time.time() - t, 1)
    return r


if __name__ == '__main__':
    i, n = int(sys.argv[1]), int(sys.argv[2])
    only = set(sys.argv[3:])
    fl = ld.file_list()
    keys = [k for k in fl if (not only or k in only)]
    out = os.path.join(HERE, f'part_{i}.json' if not only else f'part_t{i}.json')
    res = json.load(open(out, encoding='utf-8')) if os.path.exists(out) else {}
    for idx, k in enumerate(keys):
        if not only and idx % n != i:
            continue
        if k in res and 'check09' in res[k]:
            continue
        try:
            res[k] = run(k, fl[k])
        except Exception as e:
            res[k] = {'경로': fl[k], '오류': repr(e), 'tb': traceback.format_exc()[-800:]}
        print(k, res[k].get('초'), res[k].get('오류', ''), flush=True)
        json.dump(res, open(out, 'w', encoding='utf-8'), ensure_ascii=False, indent=0, default=str)
