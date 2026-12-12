from lib import *
key = lambda c: ((c[:, 0]+64)*8192+(c[:, 2]+64))*512+c[:, 1]+64
def inl(a, s):
    if not len(s): return np.zeros(len(a), bool)
    p = np.searchsorted(s, a); p[p == len(s)] = 0; return s[p] == a
C = {t: cells(t) for t in TAGS}; Kk = {t: key(C[t]) for t in TAGS}; R = {}
for i_, a in enumerate(TAGS):
    for b in TAGS[i_+1:]:
        n = len(np.intersect1d(Kk[a], Kk[b])); 
        if n: print('겹치는 칸', a, b, n)
for ti, tag in enumerate(TAGS):
    if len(sys.argv) > 1 and tag != sys.argv[1]: continue
    c = C[tag]; k = Kk[tag]; o_ = np.argsort(k); k, c = k[o_], c[o_]; later = np.unique(np.concatenate([Kk[t] for t in TAGS[ti+1:]]+[np.zeros(0, np.int64)])); cat = collections.Counter(); ex = collections.defaultdict(list); seen = np.zeros(len(k), bool); r = collections.Counter(); bad = collections.Counter(); be = []; bio = 0
    r['중복'] = len(k)-len(np.unique(k))
    for f in sorted(bk(tag).glob('*.mca')):
        a, b = [int(v) for v in f.name.split('.')[1:3]]; rb, rn = f.read_bytes(), (SNAP/f.name).read_bytes()
        for i in range(1024):
            pb, pn = io.payload(rb, i), io.payload(rn, i); X, Z = a*512+i % 32*16, b*512+i//32*16
            if pb is None or pn is None: r['청크 있고없음'] += (pb is None) != (pn is None); continue
            m = np.zeros(0, int)
            if pb != pn:
                A_, B_ = io.parse(pb)[1], io.parse(pn)[1]; vb, vn = io.chunk_volume(A_), io.chunk_volume(B_); d = np.argwhere(vb != vn); bio += bool((io.chunk_biomes(A_) != io.chunk_biomes(B_)).any())
                g = lambda q: {(io.gint(e, 'x'), io.gint(e, 'y'), io.gint(e, 'z')): e['id'][1] for e in q['block_entities'][1][1]} if 'block_entities' in q else {}
                eb, en = g(A_), g(B_); be += [[*q, eb.get(q), en.get(q)] for q in set(eb) | set(en) if eb.get(q) != en.get(q)]
                dk = ((X+d[:, 2]+64)*8192+(Z+d[:, 1]+64))*512+d[:, 0]; p = np.searchsorted(k, dk); p[p == len(k)] = 0; hit = k[p] == dk; seen[p[hit]] = True
                r['바뀐칸'] += len(d); w = p[hit]; o0, n0 = vb[tuple(d[hit].T)], vn[tuple(d[hit].T)]; r['전 다름'] += int((o0 != c[w, 3]).sum()); lt = inl(dk[hit], later); ok = n0 == c[w, 4]; r['설계와 같음'] += int(ok.sum()); r['뒤 묶음이 덮음'] += int((~ok & lt).sum())
                for u, v in zip(c[w, 4][~ok & ~lt], n0[~ok & ~lt]): bad[N[u]+'→'+N[v]] += 1
                q = ~hit; lt = inl(dk[q], later); r['기록 밖: 뒤 묶음 칸'] += int(lt.sum())
                for (y, z, x) in d[q][~lt]:
                    s = N[vb[y, z, x]]+'→'+N[vn[y, z, x]]+(' (속성)' if N[vb[y, z, x]] == N[vn[y, z, x]] else ''); cat[s] += 1
                    if len(ex[s]) < 4: ex[s].append((X+int(x), int(y)-64, Z+int(z)))
    r['목록인데 안 바뀜'] = int((~seen).sum()); R[tag] = dict(칸=len(k), **{a: int(v) for a, v in r.items()}, 설계와다름=dict(bad), 기록밖_그밖=dict(cat.most_common(30)), 기록밖수=sum(cat.values()), 예={a: v for a, v in list(ex.items())[:20]}, 블록엔티티=be[:10], 바이옴청크=bio); print(tag, json.dumps(R[tag], ensure_ascii=False)[:1800], flush=True)
json.dump(R, open(HERE/('a1_결과_'+(sys.argv[1] if len(sys.argv) > 1 else '모두')+'.json'), 'w', encoding='utf8'), ensure_ascii=False, indent=1)
# 설치 상자 겹침
if len(sys.argv) > 1 and sys.argv[1] != '평야_4_진흙줄': sys.exit()
_, root = io.parse(gzip.decompress((SD/'command_storage.dat').read_bytes())); bx = []
for e in root['data'][1]['contents'][1]['s'][1]['log'][1][1]:
    b = e['box'][1] if 'box' in e else e['ex'][1]; lab = e.get('label', e.get('id', (8, '?')))[1]; g = [io.gint(b, q) for q in ('x1', 'z1', 'x2', 'z2')]; bx.append((str(lab)[:40], min(g[0], g[2]), min(g[1], g[3]), max(g[0], g[2]), max(g[1], g[3])))
print('설치 기록', len(bx)); S = {}
for tag in TAGS:
    c = C[tag]; xz = np.unique(c[:, [0, 2]], axis=0); h = []
    for q in bx:
        for pad in (0, 8):
            n = int(((xz[:, 0] >= q[1]-pad) & (xz[:, 0] <= q[3]+pad) & (xz[:, 1] >= q[2]-pad) & (xz[:, 1] <= q[4]+pad)).sum())
            if n: h.append((q, pad, n)); break
    S[tag] = h; print(tag, '설치 상자 닿음(여백 0/8, 열 수)', h)
json.dump(S, open(HERE/'a1_상자.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
