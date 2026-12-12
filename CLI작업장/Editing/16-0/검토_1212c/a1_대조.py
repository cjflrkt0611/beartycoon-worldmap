# 전 리전 170개: 사본과 정본의 차이를 기록 목록(쓴 차례로 겹침)과 대조
from lib import *
key = lambda x, y, z: ((x+64)*8192+(z+64))*512+y+64
T = [t for t, _ in ORDER]; A = [cells(t) for t in T]; kk = np.concatenate([key(a[:, 0], a[:, 1], a[:, 2]) for a in A]); src = np.concatenate([np.full(len(a), i) for i, a in enumerate(A)]); ol = np.concatenate([a[:, 3] for a in A]); nw = np.concatenate([a[:, 4] for a in A]); del A
o = np.lexsort((src, kk)); kk, src, ol, nw = kk[o], src[o], ol[o], nw[o]; first = np.r_[True, kk[1:] != kk[:-1]]; last = np.r_[kk[1:] != kk[:-1], True]
p = np.nonzero(~first)[0]; print('두 목록에 든 칸', collections.Counter((T[a], T[b]) for a, b in zip(src[p-1], src[p])), '이음 어긋남(앞 후≠뒤 전)', int((nw[p-1] != ol[p]).sum()))
U, S1, S2, O1, N1 = kk[last], src[first], src[last], ol[first], nw[last]; R = {t: collections.Counter() for t in T}; out = collections.Counter(); ex = collections.defaultdict(list); be = []; bio = []; hm = 0; seen = np.zeros(len(U), bool); reg = collections.defaultdict(collections.Counter); lost = 0; ALL = []
WL = lut(lambda n: n in ('water', 'lava')); fluid = collections.Counter(); fx = []
for f in sorted(NOW.glob('*.mca')):
    ra, rb = f.read_bytes(), (OLD/f.name).read_bytes()
    if ra == rb: continue
    a, b = [int(v) for v in f.name.split('.')[1:3]]
    for i in range(1024):
        pn, po = io.payload(ra, i), io.payload(rb, i)
        if pn == po: continue
        if pn is None or po is None: lost += 1; continue
        X, Z = a*512+i % 32*16, b*512+i//32*16; qn, qo = io.parse(pn)[1], io.parse(po)[1]; vn, vo = io.chunk_volume(qn), io.chunk_volume(qo)
        if (io.chunk_biomes(qn) != io.chunk_biomes(qo)).any(): bio.append((X, Z))
        g = lambda q: {(io.gint(e, 'x'), io.gint(e, 'y'), io.gint(e, 'z')): e['id'][1] for e in q['block_entities'][1][1]} if 'block_entities' in q else {}
        e1, e2 = g(qo), g(qn); be += [(*s, e1.get(s), e2.get(s)) for s in set(e1) | set(e2) if e1.get(s) != e2.get(s)]
        d = np.argwhere(vn != vo); reg[f.name]['바뀐 칸'] += len(d)
        if not len(d): continue
        o_, n_ = vo[tuple(d.T)], vn[tuple(d.T)]; x, y, z = X+d[:, 2], d[:, 0]-64, Z+d[:, 1]; k = key(x, y, z); w = np.searchsorted(U, k); w[w == len(U)] = 0; hit = U[w] == k; seen[w[hit]] = True
        for s in np.unique(S2[w[hit]]): m = hit & (S2[w] == s); R[T[s]]['바뀐 칸'] += int(m.sum()); R[T[s]]['설계와 같음'] += int((n_[m] == N1[w[m]]).sum()); R[T[s]]['전이 다름'] += int((o_[m] != O1[w[m]]).sum())
        nl = np.array([N[v] for v in n_]); ool = np.array([N[v] for v in o_]); m = np.isin(ool, ['water', 'lava']) | np.isin(nl, ['water', 'lava'])
        for j in np.nonzero(m)[0]: fluid[(T[S2[w[j]]] if hit[j] else '기록 밖', ool[j], nl[j])] += 1; fx.append((int(x[j]), int(y[j]), int(z[j])))
        for j in np.nonzero(~hit)[0]:
            s = K[o_[j]][10:]+' → '+K[n_[j]][10:]; out[s] += 1; ALL.append((int(x[j]), int(y[j]), int(z[j]), K[o_[j]], K[n_[j]]))
            if len(ex[s]) < 3: ex[s].append((int(x[j]), int(y[j]), int(z[j])))
for s, t in enumerate(T): m = (S2 == s) & ~seen; R[t]['목록 칸'] = int((S2 == s).sum()); R[t]['안 바뀜(전=후)'] = int((m & (O1 == N1)).sum()); R[t]['안 바뀜(전≠후)'] = int((m & (O1 != N1)).sum())
for t in T: print(t, dict(R[t]))
print('청크 있고없음', lost, '바이옴 바뀐 청크', len(bio), bio[:5], '블록 엔티티', len(be), collections.Counter((b[3], b[4]) for b in be), be[:6]); print('기록 밖', sum(out.values()), out.most_common(25)); print({s: ex[s] for s, _ in out.most_common(12)}); print('물·용암', fluid, fx[:5])
json.dump(dict(묶음={t: dict(R[t]) for t in T}, 기록밖=ALL, 바이옴=bio, 블록엔티티=be, 물용암=[(*a, b) for a, b in fluid.items()], 물용암자리=fx[:400], 리전={a: dict(b) for a, b in reg.items()}), open(HERE/'a1_결과.json', 'w', encoding='utf8'), ensure_ascii=False)
# 설치 상자·폭포·던전
bx = boxes(); print('상자', len(bx))
for t in T:
    c = cells(t); xz = np.unique(c[:, [0, 2]], axis=0); h = []
    for q in bx:
        d = np.maximum(np.maximum(np.maximum(q[2]-xz[:, 0], xz[:, 0]-q[4]), 0), np.maximum(np.maximum(q[3]-xz[:, 1], xz[:, 1]-q[5]), 0))
        if d.min() <= 8: h.append((q, int(d.min()), int((d == 0).sum()), int((d <= 8).sum())))
    e = int(((c[:, 0] >= 1271) & (c[:, 0] <= 1350) & (c[:, 2] >= 2791) & (c[:, 2] <= 2854)).sum()); print(t, '상자 8칸 안', len(h), h[:4], '폭포 상자', e, '가장 가까운', )
