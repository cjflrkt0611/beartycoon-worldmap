"""대칭 검사·보수(11/21 사용자 "대칭 형태 구조물이면 창이나 문이 대칭으로 설치되어 있는지 확인·수정. 예: 로비 진입로 망루").

면(동서남북)마다 밖에서 본 가장 앞 블록을 모아(정면도) 면의 가운데 축으로 접어 본다.
- 몸체(유리·문을 뺀 꽉 찬 블록의 모양·깊이)가 90% 이상 겹치면 '대칭 면'.
- 대칭 면에서 창(유리)·문이 한쪽에만 있으면: 창은 반대쪽 같은 깊이 벽에 같은 창을 낸다(안쪽이 비어 있을 때).
  문은 반대쪽에 문을 하나 더 낼 수 없으면(안이 막힘) 문을 가운데 축으로 옮긴다(축이 벽이고 안이 비었을 때).
반환: fix_symmetry(b) -> (고친 수, 남은 비대칭 수, 대칭 면 수)
"""
from entrycheck import passable, nm

FACES = {'south': (0, 1), 'north': (0, -1), 'east': (1, 0), 'west': (-1, 0)}


def _kind(s):
    n = nm(s)
    if 'glass' in n:
        return 'G'
    if n.endswith('_door'):
        return 'D'
    return 'W'


def facade(B, face):
    """{(u, y): (깊이, 블록칸)} — u 는 면을 따라가는 좌표, 깊이는 밖으로 나온 정도."""
    dx, dz = FACES[face]
    out = {}
    for (x, y, z), s in B.items():
        if y < 0 or s is None:
            continue
        if passable(s) and not nm(s).endswith('_door'):
            continue
        n = nm(s)
        if n.endswith(('_trapdoor', '_fence', '_wall', 'lantern', 'chain', '_banner', '_sign')) or 'stairs' in n or 'slab' in n:
            continue                                     # 덧문·난간·계단 등 장식은 정면도에서 뺌
        u = x if dz else z
        d = x * dx + z * dz
        if (u, y) not in out or d > out[(u, y)][0]:
            out[(u, y)] = (d, (x, y, z))
    return out


def _axis(F):
    us = [u for (u, y) in F]
    return (min(us) + max(us)) / 2 if us else 0


def scan_face(B, face):
    F = facade(B, face)
    if len(F) < 30:
        return None
    c = _axis(F)
    same = tot = 0
    for (u, y), (d, p) in F.items():
        m = (round(2 * c - u), y)
        if (2 * c - u) != round(2 * c - u):
            return None
        tot += 1
        if m in F and F[m][0] == d:
            same += 1
    if tot == 0 or same / tot < 0.9:
        return None
    bad = []
    for (u, y), (d, p) in F.items():
        k = _kind(B[p])
        if k == 'W':
            continue
        m = (int(2 * c - u), y)
        if m in F and F[m][0] == d and _kind(B[F[m][1]]) == 'W':
            bad.append((k, (u, y), p, F[m][1]))
    return c, bad


def _mirror_state(s, face):
    """창·문 블록을 면의 축으로 뒤집은 상태(문 경첩 반대)."""
    if 'hinge=left' in s:
        return s.replace('hinge=left', 'hinge=right')
    if 'hinge=right' in s:
        return s.replace('hinge=right', 'hinge=left')
    return s


def fix_symmetry(b):
    B = b.b
    fixed = left = nsym = 0
    for face, (dx, dz) in FACES.items():
        r = scan_face(B, face)
        if r is None:
            continue
        nsym += 1
        c, bad = r
        for (k, (u, y), p, q) in bad:
            if k == 'G':
                inside = (q[0] - dx, q[1], q[2] - dz)
                iv = B.get(inside) or ''
                if (iv == '' or 'glass' in iv) and 'ladder' not in iv:     # 안쪽이 빈칸일 때만(사다리·가구가 기댄 벽은 그대로)
                    B[q] = _mirror_state(B[p], face); fixed += 1
                else:
                    left += 1
        # 문: 아랫쪽 반 기준
        doors = [(k, uy, p, q) for (k, uy, p, q) in bad if k == 'D' and 'half=lower' in (B.get(p) or '')]
        for (k, (u, y), p, q) in doors:
            up_p = (p[0], p[1] + 1, p[2]); up_q = (q[0], q[1] + 1, q[2])
            ins = [(q[0] - dx, q[1] + t, q[2] - dz) for t in (0, 1)]
            outs = [(q[0] + dx, q[1] + t, q[2] + dz) for t in (0, 1)]
            if (all(passable(B.get(c_)) for c_ in ins + outs) and not passable(B.get((outs[0][0], q[1] - 1, outs[0][2]))) and
                    _kind(B.get(up_q, 'x')) == 'W'):
                B[q] = _mirror_state(B[p], face); B[up_q] = _mirror_state(B[up_p], face); fixed += 1
                continue
            # 가운데 축으로 옮기기
            if c == int(c):
                ax = (int(c), q[1], q[2]) if dz else (q[0], q[1], int(c))
                ax_up = (ax[0], ax[1] + 1, ax[2])
                ins = [(ax[0] - dx, ax[1] + t, ax[2] - dz) for t in (0, 1)]
                outs = [(ax[0] + dx, ax[1] + t, ax[2] + dz) for t in (0, 1)]
                if (_kind(B.get(ax, 'x')) == 'W' and _kind(B.get(ax_up, 'x')) == 'W' and
                        all(passable(B.get(c_)) for c_ in ins + outs)):
                    wall = B.get(ax)
                    B[ax] = B[p]; B[ax_up] = B[up_p]
                    B[p] = wall; B[up_p] = B.get(ax_up, wall) if False else wall
                    fixed += 1
                    continue
            left += 1
    return fixed, left, nsym


def report(b):
    B = b.b
    out = {}
    for face in FACES:
        r = scan_face(B, face)
        if r:
            out[face] = len(r[1])
    return out
