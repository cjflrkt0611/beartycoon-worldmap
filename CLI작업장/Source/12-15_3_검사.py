"""12-15 3단계: 작업본을 출발점과 칸 단위로 비교(diff), 같은 검사 다시(again), 그림(fig).
사용: 12-15_3_검사.py diff | again | fig"""
import sys, importlib.util, pathlib, json, collections, time, hashlib, gzip
what = sys.argv[1]
sys.argv = ['x', 'none']
sp = importlib.util.spec_from_file_location('g15', str(pathlib.Path(__file__).with_name('12-15_2_고치기.py'))); G = importlib.util.module_from_spec(sp); sp.loader.exec_module(G)
K, C, F, io, P = G.K, G.C, G.F, G.io, G.P
import numpy as np
from scipy import ndimage as ndi
ED, PV, W, N, BIT = K.ED, K.PV, K.W, K.N, G.BIT
S8 = np.ones((3, 3), bool)
out = json.load(open(ED / '검사.json', encoding='utf8')) if (ED / '검사.json').exists() else {}

if what == 'diff':
    bits = np.zeros((W, W), np.uint8)
    for pz in sorted(ED.glob('결정*.npz')): bits |= np.load(pz)['bits']
    flagged = bits > 0
    M = K.mosaic('전'); f = K.find(M, '전', do_c=False); lock, fl = G.locks(M, f); lock2 = lock | fl
    box16 = np.zeros((W, W), bool)
    for (x0, x1, z0, z1) in C.boxes(): box16[max(0, z0 - 16):z1 + 17, max(0, x0 - 16):x1 + 17] = True
    exc = np.zeros((W, W), bool)
    for (x0, x1, z0, z1) in K.EXCL_CHUNKS: exc[z0:z1 + 1, x0:x1 + 1] = True
    st = collections.Counter(); regs = {}; pairs = collections.Counter(); after = collections.Counter(); bybit = collections.Counter(); dys = collections.defaultdict(list)
    for p in sorted(K.DST.glob('r.*.mca')):
        rx, rz = map(int, p.stem.split('.')[1:]); raw1 = p.read_bytes(); raw0 = (K.BASE / p.name).read_bytes(); rs = collections.Counter(); NX, NY, NZ, NA, NB = [], [], [], [], []
        for i in range(1024):
            p0, p1 = io.payload(raw0, i), io.payload(raw1, i)
            rs['청크0'] += p0 is not None; rs['청크1'] += p1 is not None
            if p0 is None or p1 is None or p0 == p1: continue
            _, r0 = io.parse(p0); _, r1 = io.parse(p1); v0, v1 = io.chunk_volume(r0), io.chunk_volume(r1); d = v0 != v1
            rs['바이옴 다른 청크'] += int(not np.array_equal(io.chunk_biomes(r0), io.chunk_biomes(r1)))
            be0 = len(r0['block_entities'][1][1]) if 'block_entities' in r0 else 0; be1 = len(r1['block_entities'][1][1]) if 'block_entities' in r1 else 0
            rs['블록 엔티티 수 다른 청크'] += be0 != be1
            if not d.any(): rs['칸 변화 없이 다시 쓴 청크'] += 1; continue
            rs['바뀐 청크'] += 1; T = C.tables(); nmr = np.array(io.REG.names)
            lz, lx = (i >> 5) * 16, (i & 31) * 16; gz0, gx0 = rz * 512 + lz, rx * 512 + lx
            ys, zs, xs = np.nonzero(d); Zg, Xg = zs + gz0, xs + gx0
            NX.append(Xg); NY.append(ys - 64); NZ.append(Zg); NA.append(v0[d]); NB.append(v1[d])
            rs['바뀐 칸'] += len(ys)
            rs['고치기로 정한 열 밖 변경'] += int((~flagged[Zg, Xg]).sum())
            rs['잠금 열(건물+16·인공+2·나무·랜드마크·제외 청크·맵 밖) 변경'] += int(lock[Zg, Xg].sum())
            rs['유체 옆 1칸 열 변경'] += int(fl[Zg, Xg].sum())
            rs['건물 상자(+16) 변경'] += int(box16[Zg, Xg].sum()); rs['제외 청크(M4 자리) 변경'] += int(exc[Zg, Xg].sum())
            rs['물·용암 칸 변경'] += int(T['fluid'][v0[d]].sum()); rs['새 유체 칸'] += int(T['fluid'][v1[d]].sum())
            rs['나무 칸 변경'] += int((T['tree'][v0[d]] | T['tree'][v1[d]]).sum()); rs['인공 칸 변경'] += int((T['art'][v0[d]] | T['art'][v1[d]]).sum())
            t3 = np.zeros_like(d); tr0 = T['tree'][v0]
            for dy in (1, 2, 3): t3[:-dy] |= tr0[dy:]
            rs['나무 밑 3칸 변경'] += int((d & t3).sum())
            g1 = T['ground'][v1]; a1 = T['air'][v1]; ba = np.zeros_like(d); ba[1:] = a1[:-1]
            g0 = T['ground'][v0]; a0 = T['air'][v0]; ba0 = np.zeros_like(d); ba0[1:] = a0[:-1]
            rs['새 고체 칸 밑이 공기'] += int((d & g1 & ba).sum())
            # 고치면서 새로 생긴 뜬 것: 바뀐 열에서 (고체·덮개 밑 공기) 가 전보다 늘어난 칸
            colm = d.any(0)
            fl1 = ((g1 | (T['plant'][v1] & ~T['tallp'][v1])) & ba)[:, colm].sum(); fl0 = ((g0 | (T['plant'][v0] & ~T['tallp'][v0])) & ba0)[:, colm].sum()
            rs['바뀐 열의 "밑이 공기인 고체·덮개" 전'] += int(fl0); rs['바뀐 열의 "밑이 공기인 고체·덮개" 후'] += int(fl1)
            rs['Y240 넘는 새 고체'] += int((d & g1 & (np.arange(384)[:, None, None] - 64 > 240)).sum())
            for tag_, mk in (('밑공기', d & g1 & ba), ('Y240넘음', d & g1 & (np.arange(384)[:, None, None] - 64 > 240))):
                for yy, zz_, xx_ in zip(*np.nonzero(mk)):
                    print('  상세', tag_, int(xx_ + gx0), int(yy - 64), int(zz_ + gz0), io.REG.keys[int(v0[yy, zz_, xx_])][:40], '→', io.REG.keys[int(v1[yy, zz_, xx_])][:40], '밑(전/후)', io.REG.keys[int(v0[yy - 1, zz_, xx_])][:25], io.REG.keys[int(v1[yy - 1, zz_, xx_])][:25], '열 최고 고체(전/후)', int(np.nonzero(g0[:, zz_, xx_])[0].max() - 64), int(np.nonzero(g1[:, zz_, xx_])[0].max() - 64), flush=True)
            newn = nmr[v1[d]]; oldn = nmr[v0[d]]
            rs['새 거친 흙·안산암'] += int((np.isin(newn, ['coarse_dirt', 'andesite']) & (newn != oldn)).sum()); rs['새 자작 블록'] += int(np.char.find(newn.astype(str), 'birch').__ge__(0).sum())
            u, c = np.unique(v0[d].astype(np.int64) * 100000 + v1[d], return_counts=True)
            for uu, cc in zip(u, c): pairs[(str(nmr[uu // 100000]), str(nmr[uu % 100000]))] += int(cc)
            hms = r1['Heightmaps'][1]
            rs['높이 지도·빛 처리 안 된 청크'] += int(not ('WORLD_SURFACE' in hms and 'MOTION_BLOCKING' not in hms and r1['isLightOn'][1] == bytes(1)))
            bb = bits[gz0:gz0 + 16, gx0:gx0 + 16]
            for nm_, bv in BIT.items(): bybit[nm_] += int((d & ((bb & bv) > 0)[None]).sum())
        keys_ = np.array(io.REG.keys)
        if NX: np.savez_compressed(ED / f'바뀐칸_{p.stem}.npz', x=np.concatenate(NX).astype(np.int32), y=np.concatenate(NY).astype(np.int16), z=np.concatenate(NZ).astype(np.int32), 전=keys_[np.concatenate(NA)].astype(str), 후=keys_[np.concatenate(NB)].astype(str))
        else: np.savez_compressed(ED / f'바뀐칸_{p.stem}.npz', x=np.zeros(0, np.int32), y=np.zeros(0, np.int16), z=np.zeros(0, np.int32), 전=np.zeros(0, str), 후=np.zeros(0, str))
        regs[p.name] = dict(rs, 해시=G.sha(p)); st.update(rs); P(p.name, {k: v for k, v in rs.items() if v and k not in ('청크0', '청크1')})
    P('합계', dict(st)); P('유형별 바뀐 칸', dict(bybit)); P('전→후 상위', pairs.most_common(30))
    changed = [n for n, r in regs.items() if r.get('바뀐 칸', 0)]
    (K.ROOT / 'CLI작업장/산출물/12-15_변경리전.txt').write_text(chr(10).join(changed) + chr(10), encoding='utf8')
    with open(K.QA / '12-15_저장해시.txt', 'w', encoding='utf8') as fh:
        for n, r in regs.items(): fh.write(n + chr(9) + r['해시'] + chr(9) + ('바뀜' if n in changed else '복사만') + chr(10))
    out['diff'] = dict(합계=dict(st), 유형별칸=dict(bybit), 전후=[(a, b, c) for (a, b), c in pairs.most_common(60)], 리전=regs, 바뀐리전=changed)
    json.dump(out, open(ED / '검사.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1, default=str)

if what == 'again':
    K.scan('후'); M1 = K.mosaic('후', force=True); M0 = K.mosaic('전')
    f0 = K.find(M0, '전'); f1 = K.find(M1, '후', cache=False)
    bits = np.zeros((W, W), np.uint8)
    for pz in sorted(ED.glob('결정*.npz')): bits |= np.load(pz)['bits']
    flagged = bits > 0; near = ndi.binary_dilation(flagged, iterations=2)
    res = {}
    def cls(rows, kind):
        tgt = [r for r in rows if r[4] == '' and r[3] <= 3 and (r[5] == '평탄 속' or r[3] >= 2)]
        return dict(전체=len(rows), 표시없음=sum(1 for r in rows if r[4] == ''), 대상유형=len(tgt), 깊이1=sum(1 for r in rows if r[4] == '' and r[3] == 1), 깊이2_3=sum(1 for r in rows if r[4] == '' and 2 <= r[3] <= 3), 깊이4=sum(1 for r in rows if r[4] == '' and r[3] >= 4),
                    평탄속=sum(1 for r in rows if r[4] == '' and r[5] == '평탄 속'), 뜬블록=sum(1 for r in rows if r[4] == '뜬 블록')), tgt
    for key, rk, Rk in (('A', 'rowsA', 'RA'), ('B', 'rowsB', 'RB')):
        c0, t0 = cls(f0[rk], key); c1, t1 = cls(f1[rk], key)
        newf = [r for r in f1[rk] if r[4] == '' and f0[Rk][r[1], r[0]] < 1 and near[r[1], r[0]]]      # 고친 칸 2칸 안에 새로 생긴 것
        newt = [r for r in newf if r[3] <= 3 and (r[5] == '평탄 속' or r[3] >= 2)]
        fixed = [r for r in t0 if flagged[r[1], r[0]]]; left = [r for r in t1 if f0[Rk][r[1], r[0]] >= 1]
        res[key] = dict(전=c0, 후=c1, 대상유형_준비율=round(100 * (1 - c1['대상유형'] / max(1, c0['대상유형'])), 2), 고친자리에_남은것=sum(1 for r in t1 if flagged[r[1], r[0]]),
                        새로생긴_전체=len(newf), 새로생긴_대상유형=len(newt), 새로생긴_깊이분포=dict(collections.Counter(r[3] for r in newf)), 지역별_후_대상유형=dict(collections.Counter(r[6] for r in t1).most_common()))
        P(key, json.dumps(res[key], ensure_ascii=False))
    # C
    c70_0 = [r for r in f0['rowsC'] if r[4] >= 70]; c70_1 = [r for r in f1['rowsC'] if r[4] >= 70]; c60_1 = [r for r in f1['rowsC'] if 60 <= r[4] < 70]; c60_0 = [r for r in f0['rowsC'] if 60 <= r[4] < 70]
    cm = (bits & BIT['C']) > 0; d0 = f0['dep']; d1 = f1['dep']
    H0, H1 = f0['Hs'], f1['Hs']
    flat = 0; big = 0
    lab, n = ndi.label(cm, S8)
    for sl in ndi.find_objects(lab):
        z0, z1, x0, x1 = sl[0].start, sl[0].stop, sl[1].start, sl[1].stop; m = cm[z0:z1, x0:x1]; hh = H1[z0:z1, x0:x1]
        for v in np.unique(hh[m]):
            lb, k = ndi.label(m & (hh == v)); sz = np.bincount(lb.ravel())[1:]; flat += int((sz > 16).sum()); big = max(big, int(sz.max()) if len(sz) else 0)
    res['C'] = dict(점수70_전=len(c70_0), 점수70_후=len(c70_1), 점수60_70_전=len(c60_0), 점수60_70_후=len(c60_1), 준비율=round(100 * (1 - len(c70_1) / max(1, len(c70_0))), 2),
                    메운칸=int(cm.sum()), 메운칸의_닫힌오목깊이_전_최대평균=[int(d0[cm].max()), round(float(d0[cm].mean()), 2)], 후=[int(d1[cm].max()), round(float(d1[cm].mean()), 2)], 후에도_깊이2넘는_메운칸=int((d1[cm] >= 2).sum()),
                    메운면_16칸넘는_평면=flat, 메운면_가장큰_평면=big, 후_70넘는_자리=[(r[0], r[1], r[4], r[2], r[3]) for r in c70_1][:20])
    P('C', json.dumps(res['C'], ensure_ascii=False))
    # E
    lobby = G.zone_lobby()
    for k in ('E1', 'E4', 'E6', 'E7'):
        res[k] = dict(전=len(f0[k]), 후=len(f1[k]), 로비_전=sum(1 for r in f0[k] if r[3] == '로비'), 로비_후=sum(1 for r in f1[k] if r[3] == '로비'))
    res['E1']['뜬 모래·자갈 칸 전후'] = [int(M0['fall'].astype(int).sum()), int(M1['fall'].astype(int).sum())]; res['E4']['받침 없는 덮개 칸 전후'] = [int(M0['cov'].astype(int).sum()), int(M1['cov'].astype(int).sum())]
    res['E7']['껍질 밑 빈칸 열 전후(로비)'] = [int((f0['E7mask'] & lobby).sum()), int((f1['E7mask'] & lobby).sum())]; res['E6']['뜬 덩어리 열 전후(로비)'] = [int((f0['E6mask'] & lobby).sum()), int((f1['E6mask'] & lobby).sum())]
    P('E', json.dumps({k: res[k] for k in ('E1', 'E4', 'E6', 'E7')}, ensure_ascii=False))
    # 물·용암
    res['유체'] = dict(수면열_전후=[int(f0['fluidcol'].sum()), int(f1['fluidcol'].sum())], 끊긴유체벽칸_전후=[int(M0['fls'].astype(int).sum()), int(M1['fls'].astype(int).sum())], 뜬유체칸_전후=[int(M0['flo'].astype(int).sum()), int(M1['flo'].astype(int).sum())], 수면높이다른열=int(((M0['hf'] != M1['hf']) & (f0['fluidcol'] | f1['fluidcol'])).sum()))
    P('유체', res['유체'])
    # 높이 변화
    dH = (f1['H'].astype(int) - f0['H'].astype(int)); hv = {}
    for nm_, bv in BIT.items():
        m = (bits & bv) > 0
        if m.any(): a = dH[m]; hv[nm_] = dict(열=int(m.sum()), 바뀐열=int((a != 0).sum()), 최대올림=int(a.max()), 최대내림=int(a.min()), 중앙값_절댓값=float(np.median(np.abs(a[a != 0]))) if (a != 0).any() else 0, 분포=dict(sorted(collections.Counter(a.tolist()).items())))
    res['높이변화'] = hv; res['고친열밖_높이바뀐열'] = int(((dH != 0) & ~flagged & f0['valid']).sum()); res['바뀐열_최고Y'] = int(f1['H'][flagged].max())
    P('높이 변화', json.dumps(hv, ensure_ascii=False)); P('고친 열 밖 높이 바뀐 열', res['고친열밖_높이바뀐열'])
    res['리전'] = dict(청크_전=int(M0['chunks']), 청크_후=int(M1['chunks']), 읽기오류_후=int(M1['err']))
    # 확인 자리(/tp): 유형별 5곳, 바뀐 뒤 판독(발밑 고체·위 2칸 공기는 지도 'ab' 가 공기·풀인 열)
    nm1 = M1['names']; tps = {}
    def stand(x, z):
        best = None
        for dz in range(-2, 3):
            for dx in range(-2, 3):
                Z, X = z + dz, x + dx
                if f1['fluidcol'][Z, X] or M1['tree'][Z, X]: continue
                if str(nm1[M1['ab'][Z, X]]) != 'air': continue
                d_ = abs(dz) + abs(dx)
                if best is None or d_ < best[0]: best = (d_, X, int(f1['H'][Z, X]) + 1, Z, str(nm1[M1['top'][Z, X]]))
        return best
    import csv
    def pick(rows, key, n=5):
        zs = ['북부 툰드라', '바람 고원', '로비', '중앙 들판', '황혼의 숲', '화산', '사막']; o = []
        for zn in zs:
            c = [r for r in rows if r[-1] == zn]
            if c: o.append(sorted(c, key=key)[0])
            if len(o) >= n: break
        return o
    A_ = list(csv.reader(open(ED / '고친자리_A.csv', encoding='utf-8-sig')))[1:]; B_ = list(csv.reader(open(ED / '고친자리_B.csv', encoding='utf-8-sig')))[1:]; Fl = list(csv.reader(open(ED / '고친자리_B뜬블록.csv', encoding='utf-8-sig')))[1:]
    dec = json.load(open(ED / '결정.json', encoding='utf8'))
    res['단계별'] = {pz.stem: json.load(open(pz, encoding='utf8'))['통계'] for pz in sorted(ED.glob('결정*.json'))}
    sets = dict(A=[(int(r[0]), int(r[1]), f'깊이 {r[3]} {r[4]}', r[5]) for r in pick(A_, lambda r: -int(r[3]))], B=[(int(r[0]), int(r[1]), f'높이 {r[3]} {r[4]}', r[5]) for r in pick(B_, lambda r: -int(r[3]))],
                뜬블록=[(int(r[0]), int(r[1]), '뜬 블록', r[2]) for r in pick(Fl, lambda r: 0)], C=[(c['x'], c['z'], f"그릇 {c['그릇']}개 {c['칸']}칸 최대 +{c['최대올림']}", F.zone_of(c['x'], c['z'])) for c in sorted(dec['C'], key=lambda c: -c['칸'])[:5]],
                E1=[(r[0], r[1], f'뜬 모래·자갈 {r[2]}칸', r[3]) for r in sorted(f0['E1'], key=lambda r: -r[2]) if flagged[max(0, r[1] - 2):r[1] + 3, max(0, r[0] - 2):r[0] + 3].any()][:5],
                E6=[(r[0], r[1], f'뜬 잔디 단 {r[2]}열', r[3]) for r in sorted(f0['E6'], key=lambda r: -r[2]) if r[3] == '로비'][:5], E7=[(r[0], r[1], f'껍질 밑 빈칸 {r[2]}열', r[3]) for r in sorted(f0['E7'], key=lambda r: -r[2]) if r[3] == '로비'][:5],
                E4=[(r[0], r[1], f'받침 없는 덮개 {r[2]}칸', r[3]) for r in sorted(f0['E4'], key=lambda r: -r[2])][:5])
    for k, lst in sets.items():
        tps[k] = []
        for x, z, what_, zn in lst:
            s_ = stand(x, z)
            if s_: tps[k].append(dict(tp=f'/tp @s {s_[1]} {s_[2]} {s_[3]}', 발밑=s_[4], 자리=f'({x},{z}) {what_}', 지역=zn, 전높이=int(f0['H'][z, x]), 후높이=int(f1['H'][z, x])))
        P(k, tps[k])
    res['tp'] = tps; res['그림자리'] = {k: [(a, b, c, d) for a, b, c, d in v] for k, v in sets.items()}
    out['again'] = res
    json.dump(out, open(ED / '검사.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1, default=str)

if what == 'fig':
    from PIL import Image, ImageDraw, ImageFont
    FONT = ImageFont.truetype(r'C:\Windows\Fonts\malgun.ttf', 13)
    M0 = K.mosaic('전'); M1 = K.mosaic('후'); bits = np.zeros((W, W), np.uint8)
    for pz in sorted(ED.glob('결정*.npz')): bits |= np.load(pz)['bits']
    import csv
    A_ = list(csv.reader(open(ED / '고친자리_A.csv', encoding='utf-8-sig')))[1:]; B_ = list(csv.reader(open(ED / '고친자리_B.csv', encoding='utf-8-sig')))[1:]; Fl = list(csv.reader(open(ED / '고친자리_B뜬블록.csv', encoding='utf-8-sig')))[1:]
    dec = json.load(open(ED / '결정.json', encoding='utf8')); f0 = K.find(M0, '전', do_c=False)
    ZS = ['북부 툰드라', '북부 툰드라', '바람 고원', '바람 고원', '로비', '로비', '중앙 들판', '중앙 들판']
    def pick8(rows, key, zi):
        o = []; used = []
        for zn in ZS:
            c = sorted([r for r in rows if r[zi] == zn], key=key)
            for r in c:
                x, z = int(r[0]), int(r[1])
                if all(abs(x - a) + abs(z - b) > 150 for a, b in used): o.append((x, z, zn, r)); used.append((x, z)); break
        return o
    sets = {'A_구멍': [(x, z, f'{zn} 깊이 {r[3]} · {r[4]}') for x, z, zn, r in pick8(A_, lambda r: -int(r[3]), 5)], 'B_돌출': [(x, z, f'{zn} 높이 {r[3]} · {r[4]}') for x, z, zn, r in pick8(B_, lambda r: -int(r[3]), 5)] ,
            'C_그릇': [(c['x'], c['z'], f"{F.zone_of(c['x'], c['z'])} 그릇 {c['그릇']}개 최대 +{c['최대올림']}") for c in (sorted(dec['C'], key=lambda c: -c['그릇'] * 1000 - c['칸'])[:5] + [c for c in dec['C'] if F.zone_of(c['x'], c['z']) != '바람 고원'][:3])],
            'E_그밖': [(r[0], r[1], f'E1 뜬 모래·자갈 {r[2]}칸') for r in sorted(f0['E1'], key=lambda r: -r[2])[:2]] + [(r[0], r[1], f'E6 뜬 잔디 단 {r[2]}열') for r in sorted(f0['E6'], key=lambda r: -r[2]) if r[3] == '로비'][:2] + [(r[0], r[1], f'E7 껍질 밑 빈칸 {r[2]}열') for r in sorted(f0['E7'], key=lambda r: -r[2]) if r[3] == '로비'][:2] + [(int(r[0]), int(r[1]), f'B 뜬 블록 {r[2]}') for r in Fl[:1]] + [(r[0], r[1], f'E4 받침 없는 덮개 {r[2]}칸') for r in sorted(f0['E4'], key=lambda r: -r[2])[:1]]}
    nm0, nm1 = M0['names'], M1['names']
    def topimg(M, nm, x, z, r=24, sc=5):
        h = np.where(M['hf'] > M['hg'], M['hf'], M['hg'])[z - r:z + r, x - r:x + r].astype(np.float32); t = M['top'][z - r:z + r, x - r:x + r]
        CT = np.array([C.color_of(str(n)) for n in nm], np.float32); im = CT[t]
        hn = (h - h.min()) / max(1.0, h.max() - h.min()); im = im * (0.45 + 0.75 * hn[..., None])
        sh = np.clip(1 + 0.10 * (h - np.roll(h, 1, 0)) + 0.07 * (h - np.roll(h, 1, 1)), .55, 1.4)[..., None]; im = np.clip(im * sh, 0, 255).astype(np.uint8)
        im = np.repeat(np.repeat(im, sc, 0), sc, 1); b = (bits[z - r:z + r, x - r:x + r] > 0); bm = np.repeat(np.repeat(b, sc, 0), sc, 1); ed = bm & ~ndi.binary_erosion(bm)
        return im, ed
    for name, lst in sets.items():
        rows = []
        for x, z, cap in lst:
            a, ed = topimg(M0, nm0, x, z); b, _ = topimg(M1, nm1, x, z); a = a.copy(); a[ed] = (255, 40, 40)
            y = int(max(M1['hg'][z, x], M0['hg'][z, x])) - 64
            eye = (x - 9.5, y + 5.5, z + 11.5); look = (x + .5, y, z + .5); x0, z0 = x - 60, z - 60; y0 = max(-64, y - 40); y1 = min(320, y + 40)
            V0 = C.load_box(K.BASE, x0, x + 60, z0, z + 60, y0, y1); V1 = C.load_box(K.region_path('', '전').parent if False else K.DST, x0, x + 60, z0, z + 60, y0, y1) if all((K.DST / f'r.{rx}.{rz}.mca').exists() for rx in {x0 >> 9, (x + 59) >> 9} for rz in {z0 >> 9, (z + 59) >> 9}) else None
            if V1 is None:      # 작업본에 없는 리전이 끼면 출발점에서 읽고 그 위에 작업본 것만 덮는다
                V1 = V0.copy()
                for rx in {x0 >> 9, (x + 59) >> 9}:
                    for rz in {z0 >> 9, (z + 59) >> 9}:
                        if (K.DST / f'r.{rx}.{rz}.mca').exists():
                            ax0, ax1, az0, az1 = max(x0, rx * 512), min(x + 60, rx * 512 + 512), max(z0, rz * 512), min(z + 60, rz * 512 + 512)
                            V1[:, az0 - z0:az1 - z0, ax0 - x0:ax1 - x0] = C.load_box(K.DST, ax0, ax1, az0, az1, y0, y1)
            e0 = np.array(C.eye_img(V0, (x0, y0, z0), eye, look, size=(360, 240), maxd=70)); e1 = np.array(C.eye_img(V1, (x0, y0, z0), eye, look, size=(360, 240), maxd=70))
            hgt = 240; row = Image.new('RGB', (240 * 2 + 360 * 2 + 18, hgt + 20), (255, 255, 255)); d_ = ImageDraw.Draw(row)
            row.paste(Image.fromarray(a), (0, 20)); row.paste(Image.fromarray(b), (246, 20)); row.paste(Image.fromarray(e0), (492, 20)); row.paste(Image.fromarray(e1), (858, 20))
            d_.text((2, 2), f'({x},{z}) {cap} — 전 위에서(빨강=고친 칸) / 후 위에서 / 전 비스듬히 / 후 비스듬히(같은 시점)', fill=(0, 0, 0), font=FONT)
            rows.append(row)
        im = Image.new('RGB', (rows[0].width, sum(r.height for r in rows)), (255, 255, 255)); yy = 0
        for r in rows: im.paste(r, (0, yy)); yy += r.height
        im.save(PV / f'{name}_전후.png'); P('그림', name, len(rows))
