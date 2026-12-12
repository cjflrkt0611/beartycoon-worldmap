# 백업 ↔ 지금 사본, 칸 목록 대조. 기록 밖 바뀐 칸을 종류로 나눔.
from lib import *
tags = sys.argv[1:] or list(JOBS); R = json.load(open(HERE/'s1_결과.json', encoding='utf8')) if (HERE/'s1_결과.json').exists() else {}
def base(k): return k.split('[')[0].split(':')[1]
def sd(k):   # distance 만 다른가 비교용
    return ','.join(p for p in k.replace(']', '').replace('[', ',').split(',') if not p.startswith('distance='))
for tag in tags:
    t0 = time.time(); cl = cells(tag); W = {(c['x'], c['y'], c['z']): (ps(c['전']), ps(c['후'])) for c in cl}
    D = {}; be = []; nch = 0; bio = 0; other = collections.Counter()
    for f in sorted(bk(tag).glob('*.mca')):
        a, b = [int(v) for v in f.name.split('.')[1:3]]; rb = f.read_bytes(); rn = (SNAP/f.name).read_bytes()
        for i in range(1024):
            pb, pn = io.payload(rb, i), io.payload(rn, i)
            if pb == pn: continue
            if pb is None or pn is None: other['청크 있고없음'] += 1; continue
            B, M = io.parse(pb)[1], io.parse(pn)[1]; vb, vn = io.chunk_volume(B), io.chunk_volume(M); X, Z = a*512+i % 32*16, b*512+i//32*16; nch += 1
            for y, z, x in np.argwhere(vb != vn): D[(int(X+x), int(y-64), int(Z+z))] = (int(vb[y, z, x]), int(vn[y, z, x]))
            if (io.chunk_biomes(B) != io.chunk_biomes(M)).any(): bio += 1
            g = lambda r: {(io.gint(e, 'x'), io.gint(e, 'y'), io.gint(e, 'z')): e['id'][1] for e in r['block_entities'][1][1]} if 'block_entities' in r else {}
            eb, en = g(B), g(M); be += [[*k, eb.get(k), en.get(k)] for k in set(eb) | set(en) if eb.get(k) != en.get(k)]
    out = {k: v for k, v in D.items() if k not in W}; same = diff = dist = 0; bad = []; pre = 0
    for k, (p, q) in W.items():
        b0, n0 = D.get(k, (None, None))
        if b0 is None: now = p if p != q else q; 
        else: now = n0
        if b0 is not None and b0 != p: pre += 1
        if now == q: same += 1
        elif sd(K[now]) == sd(K[q]): dist += 1
        else: diff += 1; bad.append([*k, K[p], K[q], K[now]])
    cat = collections.Counter(); ex = collections.defaultdict(list)
    for k, (p, q) in out.items():
        kp, kq = K[p], K[q]
        c = '잎 distance 만' if sd(kp) == sd(kq) else f'{base(kp)}→{base(kq)}' + (' (속성만)' if base(kp) == base(kq) else '')
        cat[c] += 1; ex[c].append(k)
    R[tag] = dict(칸목록=len(cl), 중복=len(cl)-len(W), 바이트다른청크=nch, 실제바뀐칸=len(D), 설계와똑같음=same, distance만다름=dist, 설계와다름=diff, 백업이전블록과다름=pre, 다른예=bad[:60],
        기록밖=len(out), 기록밖종류=dict(cat.most_common(60)), 기록밖예={c: v[:6] for c, v in ex.items()}, 블록엔티티바뀜=be[:40], 블록엔티티수=len(be), 바이옴바뀐청크=bio, 기타=dict(other))
    print(tag, json.dumps({k: v for k, v in R[tag].items() if k not in ('기록밖예',)}, ensure_ascii=False)[:5000], round(time.time()-t0)); print('예', json.dumps({c: v[:2] for c, v in list(ex.items())[:40]}, ensure_ascii=False)[:2500], flush=True)
json.dump(R, open(HERE/'s1_결과.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
