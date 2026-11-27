"""12-0 b1.py 의 바닥 겹침 계산식만 옮김(같은 식)."""


def tf(hm, t):
    out = {}
    for x, z, h in hm:
        a, b = x, z
        if t & 4: a = -a
        for _ in range(t & 3): a, b = -b, a
        out[(a, b)] = h
    mx = min(p[0] for p in out); mz = min(p[1] for p in out)
    return {(a - mx, b - mz): h for (a, b), h in out.items()}


def sim(A, Bm):
    best = (0, 0, 0)
    a = {(x, z): h for x, z, h in A}
    for t in range(8):
        b = tf(Bm, t)
        inter = set(a) & set(b)
        uni = set(a) | set(b)
        iou = len(inter) / len(uni)
        if not inter:
            continue
        m = sum(1 for p in inter if abs(a[p] - b[p]) <= 1) / len(inter)
        if iou * m > best[0] * best[1]:
            best = (iou, m, t)
    return best
