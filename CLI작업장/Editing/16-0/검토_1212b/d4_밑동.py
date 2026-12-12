from field import *
O = {}
for k, f in (('들', '나무_합친'), ('1c', '나무_1c'), ('4', '나무_4')):
    V, B, X0, Z0 = load(k); hv = ground(V); nat = (kinds(V) == 1) & ~lut(lambda n: n.endswith('_leaves'))[V]; W = lut(lambda n: n.endswith(('_log','_wood')))[V]; j = json.load(open(E16/f'평야/{f}.json', encoding='utf8')); j = j['나무'] if isinstance(j, dict) else j
    cells_ = set(); tr = []; two = 0
    for t in j:
        z, x = t['z']-Z0, t['x']-X0; h = hv[z, x]
        if not W[h+1:h+4, z-1:z+2, x-1:x+2].any(): continue
        n = 0; mx = 0
        for a in range(z-3, z+4):
            for b in range(x-3, x+4):
                if not W[h+1, a, b]: continue
                y = h; g = 0
                while y > h-6 and not nat[y, a, b]: cells_.add((b+X0, int(y)+Y0, a+Z0)); y -= 1; g += 1
                n += g > 0; mx = max(mx, g)
        if n: tr.append((n, mx, t['x'], int(h)+Y0+1, t['z'], t['t']))
    tr.sort(reverse=True); O[k] = dict(나무=len(j), 뜬밑동나무=len(tr), 세칸이상=sum(a[0] >= 3 for a in tr), 메울칸=len(cells_), 틈={g: sum(a[1] == g for a in tr) for g in (1,2,3,4,5,6)}, 나무목록=tr, 칸=sorted(cells_)); print(k, {a: (b if not isinstance(b, list) else b[:8]) for a, b in O[k].items()}, '메울 자리 지금 블록', collections.Counter(N[V[y-Y0, c-Z0, b-X0]] for b, y, c in cells_).most_common(6))
json.dump(O, open(HERE/'뜬밑동_목록.json', 'w', encoding='utf8'), ensure_ascii=False)
