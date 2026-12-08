"""정본검토 1·2: 백업 3개와 지금 정본을 청크 단위로 대조(읽기만).
단계 A: B0→B1 블록 = 구역 목록, 바이옴 불변
단계 B: B1→B2(또는 정본, r.2.x) 블록 불변, 바이옴 = 바이옴 목록 규칙
단계 C: B2→정본 블록 = 흔적 목록, 바이옴 불변
전체: 가장 이른 백업 → 정본 블록 = 구역 후 위에 흔적 후"""
import collections, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rc import *
Z = {(c['x'], c['y'], c['z']): c for c in zone()}
T = {(c['x'], c['y'], c['z']): c for c in trace()}
BI = {(c['x'], c['z']): c for c in bio()}
def by_chunk(d, key2=False):
    out = collections.defaultdict(list)
    for k in d:
        x, z = (k[0], k[1]) if key2 else (k[0], k[2])
        out[(x >> 9, z >> 9, ((z & 511) >> 4)*32+((x & 511) >> 4))].append(k)
    return out
ZC, TC, BC = by_chunk(Z), by_chunk(T), by_chunk(BI, True)
cnt = collections.Counter(); ex = collections.defaultdict(list)
def note(tag, item, n=30):
    cnt[tag] += 1
    if len(ex[tag]) < n: ex[tag].append(item)
pid_cache = {}
def pid(s):
    if s not in pid_cache: pid_cache[s] = parse_state(s)
    return pid_cache[s]
AIRS = None
carve_bio = collections.Counter()
for rn in REGS:
    fn = rn+'.mca'; rx, rz = map(int, rn.split('.')[1:3])
    r0 = (B0/fn).read_bytes() if (B0/fn).exists() else None
    r1 = (B1/fn).read_bytes() if (B1/fn).exists() else None
    r2 = (B2/fn).read_bytes() if (B2/fn).exists() else None
    r3 = (CUR/fn).read_bytes()
    first = r0 if r0 is not None else r2
    cnt['리전'] += 1
    for i in range(1024):
        ps = [io.payload(r, i) if r is not None else None for r in (r0, r1, r2, r3)]
        pf = io.payload(first, i)
        if (pf is None) != (ps[3] is None): note('청크 있음/없음 다름', (rn, i)); continue
        if pf is None: continue
        avail = [p for p in ps if p is not None]
        if all(p == avail[0] for p in avail): continue
        cnt['바이트 다른 청크'] += 1
        cz, cx = divmod(i, 32); X, Zc = rx*512+cx*16, rz*512+cz*16
        roots = [io.parse(p)[1] if p is not None else None for p in ps]
        vols = [io.chunk_volume(r) if r is not None else None for r in roots]
        bios = [io.chunk_biomes(r) if r is not None else None for r in roots]
        vf = vols[0] if vols[0] is not None else vols[2]; v3 = vols[3]
        key = (rx, rz, i)
        # ---- 전체 블록 대조
        exp = vf.copy(); listed = np.zeros(vf.shape, bool)
        for k in ZC.get(key, []):
            exp[k[1]+64, k[2]-Zc, k[0]-X] = pid(Z[k]['후']); listed[k[1]+64, k[2]-Zc, k[0]-X] = True
            if vols[0] is not None and not match(vols[0][k[1]+64, k[2]-Zc, k[0]-X], Z[k]['전']):
                note('구역 목록 전 ≠ 백업', dict(x=k[0], y=k[1], z=k[2], 목록전=Z[k]['전'], 백업=io.REG.keys[vols[0][k[1]+64, k[2]-Zc, k[0]-X]]))
        for k in TC.get(key, []):
            exp[k[1]+64, k[2]-Zc, k[0]-X] = pid(T[k]['후']); listed[k[1]+64, k[2]-Zc, k[0]-X] = True
            vb = vols[2] if vols[2] is not None else None
            if vb is not None and not match(vb[k[1]+64, k[2]-Zc, k[0]-X], T[k]['전']):
                note('흔적 목록 전 ≠ 흔적 백업', dict(x=k[0], y=k[1], z=k[2], 목록전=T[k]['전'], 백업=io.REG.keys[vb[k[1]+64, k[2]-Zc, k[0]-X]]))
        ch = vf != v3
        for a, z, x in np.argwhere(ch & ~listed):
            note('목록 밖 변경', dict(x=X+int(x), y=int(a)-64, z=Zc+int(z), 전=io.REG.keys[vf[a, z, x]], 후=io.REG.keys[v3[a, z, x]]))
        for a, z, x in np.argwhere(listed & (exp != v3)):
            tag = '후 불일치(바뀜)' if ch[a, z, x] else '목록인데 안 바뀜'
            note(tag, dict(x=X+int(x), y=int(a)-64, z=Zc+int(z), 기대=io.REG.keys[exp[a, z, x]], 지금=io.REG.keys[v3[a, z, x]]))
        cnt['바뀐 칸(전체)'] += int(ch.sum()); cnt['목록 칸(이 청크들)'] += int(listed.sum())
        # ---- 단계별
        if vols[0] is not None and vols[1] is not None:
            zl = np.zeros(vf.shape, bool)
            for k in ZC.get(key, []): zl[k[1]+64, k[2]-Zc, k[0]-X] = True
            d = vols[0] != vols[1]; cnt['A 바뀐 칸'] += int(d.sum()); cnt['A 목록 밖'] += int((d & ~zl).sum())
            if (bios[0] != bios[1]).any(): note('A 바이옴 바뀜(블록 단계)', (rn, i))
        bb = vols[2] if vols[2] is not None else (v3 if vols[1] is not None else None)
        bbio = bios[2] if vols[2] is not None else bios[3]
        if vols[1] is not None:
            if (vols[1] != bb).any(): note('B 블록 바뀜(바이옴 단계)', (rn, i, int((vols[1] != bb).sum())))
        if vols[2] is not None:
            tl = np.zeros(vf.shape, bool)
            for k in TC.get(key, []): tl[k[1]+64, k[2]-Zc, k[0]-X] = True
            d = vols[2] != v3; cnt['C 바뀐 칸'] += int(d.sum()); cnt['C 목록 밖'] += int((d & ~tl).sum())
            if (bios[2] != bios[3]).any(): note('C 바이옴 바뀜(흔적 단계)', (rn, i))
        # ---- 바이옴 대조(B 단계)
        if vols[1] is not None:
            b1, b2 = bios[1], bbio
            gi = ground_top(vols[1]); inplan = np.zeros(16, bool)   # 4x4 칸 (bz*4+bx)
            for (bx_, bz_) in BC.get(key, []):
                c = BI[(bx_, bz_)]; bx, bz = (bx_ & 15) >> 2, (bz_ & 15) >> 2; inplan[bz*4+bx] = True
                g = gi[bz*4:bz*4+4, bx*4:bx*4+4]; y4s = max(0, (int(g.min())-8)//4); y4t = min(95, (int(g.max())+1)//4)
                w0, w1 = bid(c['전']), bid(c['후']); idx = lambda y4: (y4//4, ((y4 % 4) << 4) | (bz << 2) | bx)
                surf0 = b1[idx(y4t)]; surf = b2[idx(y4t)]
                cnt['바이옴 칸'] += 1
                if surf == w1: cnt['지표 = 후'] += 1
                else: note('지표 ≠ 후', dict(x=bx_, z=bz_, 지표Y=y4t*4-64, 전=c['전'], 후=c['후'], 쓰기전=io.BIO.names[surf0], 지금=io.BIO.names[surf]))
                if surf0 not in (w0, w1): note('쓰기 전 지표가 전·후 둘 다 아님', dict(x=bx_, z=bz_, 전=c['전'], 실제=io.BIO.names[surf0]))
                fl = c.get('바닥'); yb = y4s if fl is None else max(0, min(y4s, (int(fl)+64)//4))
                for y4 in range(96):
                    o, n = b1[idx(y4)], b2[idx(y4)]
                    if y4 >= y4s:
                        e = w1 if o == w0 else o
                    elif y4 >= yb: e = w1
                    else: e = o
                    if n != e: note('바이옴 칸 높이별 규칙 어긋남', dict(x=bx_, z=bz_, Y=y4*4-64, 전값=io.BIO.names[o], 기대=io.BIO.names[e], 지금=io.BIO.names[n]))
                    if n != o: cnt['바뀐 4x4x4'] += 1
                if y4s*4-64 > 0 and fl is None: pass
            # 목록 밖 4x4 기둥
            for col in range(16):
                if inplan[col]: continue
                bz, bx = divmod(col, 4)
                for sec in range(24):
                    for yy in range(4):
                        j = (yy << 4) | (bz << 2) | bx
                        cnt['목록 밖 4x4x4 본 수'] += 1
                        if b1[sec, j] != b2[sec, j]: note('목록 밖 바이옴 바뀜', dict(x=X+bx*4, z=Zc+bz*4, Y=(sec*4+yy)*4-64, 전=io.BIO.names[b1[sec, j]], 지금=io.BIO.names[b2[sec, j]]))
        # ---- 틈 파낸 공기 칸의 바이옴(지금) vs 그 기둥 지표 바이옴
        if vols[2] is not None or vols[1] is not None:
            gsrc = vols[1] if vols[1] is not None else vols[2]; gi = ground_top(gsrc); b3 = bios[3]
            for k in TC.get(key, []):
                c = T[k]
                if not c['왜'].startswith('틈') or pid(c['후']) != io.AIR: continue
                x, y, z = k[0]-X, k[1], k[2]-Zc; bx, bz = x >> 2, z >> 2
                y4t = min(95, (int(gi[bz*4:bz*4+4, bx*4:bx*4+4].max())+1)//4)
                s = b3[y4t//4, ((y4t % 4) << 4) | (bz << 2) | bx]; here = b3[((y+64)//4)//4, ((((y+64)//4) % 4) << 4) | (bz << 2) | bx]
                below = b3[((y+63)//4)//4, ((((y+63)//4) % 4) << 4) | (bz << 2) | bx]
                cnt['틈 공기 칸'] += 1
                if here == s: cnt['틈 공기 칸 바이옴 = 지표'] += 1
                else:
                    note('틈 공기 칸 바이옴 ≠ 지표', dict(x=k[0], y=y, z=k[2], 지표=io.BIO.names[s], 여기=io.BIO.names[here], 틈=c['왜'].split()[0], 바이옴목록=((k[0] >> 2) << 2, (k[2] >> 2) << 2) in BI), 200)
                    carve_bio[(c['왜'].split()[0], io.BIO.names[s], io.BIO.names[here])] += 1
                if below != s: cnt['틈 공기 바로 밑 칸 바이옴 ≠ 지표'] += 1
        # ---- 블록 엔티티
        def bes(r): return sorted((io.gint(e, 'x'), io.gint(e, 'y'), io.gint(e, 'z'), e['id'][1]) for e in r.get('block_entities', (9, (0, [])))[1][1])
        rf = roots[0] if roots[0] is not None else roots[2]
        if bes(rf) != bes(roots[3]): note('블록 엔티티 변화', dict(청크=(X, Zc), 전만=[b for b in bes(rf) if b not in bes(roots[3])], 후만=[b for b in bes(roots[3]) if b not in bes(rf)]))
        if not ch.any() and (bios[0] if bios[0] is not None else bios[2]).tolist() == bios[3].tolist(): cnt['블록·바이옴 같고 다른 자료만 다른 청크'] += 1
    print(rn, dict(cnt), flush=True)
# 목록 칸 수 확인
res = dict(통계=dict(cnt), 구역목록=len(Z), 흔적목록=len(T), 겹침=len(set(Z) & set(T)), 바이옴목록=len(BI), 틈공기_바이옴어긋남_묶음={' / '.join(k): v for k, v in carve_bio.items()}, 예=dict(ex))
dump(res, 'd1_대조.json')
print(json.dumps({k: v for k, v in res.items() if k != '예'}, ensure_ascii=False, indent=1))
