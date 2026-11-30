"""12-21 3단계: 후보<회차>.npz 의 고칠 높이(fix)를 작업본에 쓴다(리전 단위, 이어하기 가능).
사용: 12-21_3_적용.py <회차>
 - 회차 1: 리전을 출발점에서 작업본으로 shutil.copy2(해시 같음 확인, QA\\12-21_시작해시.txt 에 적음) 뒤 그 위에 씀.
 - 회차 2↑: 작업본 위에 덧씀(작업본에 없는 리전이면 그때 복사).
 지표 재질: 그 열 원래 지표가 둘레 8칸에 있으면 그대로, 없으면 둘레 8칸 다수(거친 흙·안산암은 그 열 출발점 재질일 때만).
 눈: 원래 눈층이 있었거나 둘레 8칸 중 5칸↑ 눈층이면 눈층. 풀 덮개: 원래 덮개를 다시 얹고, 없던 잔디는 둘레 덮개 비율로."""
import sys, importlib.util, pathlib, json, collections, time, shutil, hashlib
sp = importlib.util.spec_from_file_location('k21', str(pathlib.Path(__file__).with_name('12-21_공통.py'))); K = importlib.util.module_from_spec(sp); sp.loader.exec_module(K)
import numpy as np
from scipy import ndimage as ndi
C, F, io, P, ED, W = K.C, K.F, K.io, K.P, K.ED, K.W
PASS = int(sys.argv[1]); SRC = '전' if PASS == 1 else '후'
BAN = K.BAN
SOIL = {'grass_block', 'podzol', 'mycelium'}
PLANTABLE = SOIL | {'dirt', 'coarse_dirt', 'rooted_dirt', 'moss_block', 'mud'}
FALLN = {'sand', 'red_sand', 'gravel'}


def sha(p): return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()


fix = np.load(ED / f'후보{PASS}.npz')['fix'].astype(np.int16)
M = K.mosaic(SRC); topn = M['top']; abn = M['ab']; Hg = M['hg'].astype(np.int32); nm = [str(n) for n in M['names']]
M0 = K.mosaic('전'); top0 = M0['top']; nm0 = [str(n) for n in M0['names']]; del M0
flagged = fix != 0
badname = np.array([n == 'air' or C.FLUID(n) or C.ART(n) or C.TREE(n) for n in nm] + [True])
P('고칠 열', int(flagged.sum()))


def state(name, snowy=False):
    if name in SOIL: return io.REG.get(name, snowy='true' if snowy else 'false')
    if name in ('deepslate', 'basalt', 'bone_block', 'quartz_pillar'): return io.REG.get(name, axis='y')
    return io.REG.get(name)


AIR = io.AIR; DIRT = io.REG.get('dirt'); STONE = io.REG.get('stone'); SNOWL = io.REG.get('snow', layers='1')
done = np.zeros((W, W), np.int8); tot = collections.Counter(); skipc = collections.Counter(); matc = collections.Counter()
hf = open(K.QA / '12-21_시작해시.txt', 'a', encoding='utf8')
for rz in range(12):
    for rx in range(12):
        sl = (slice(rz * 512, rz * 512 + 512), slice(rx * 512, rx * 512 + 512))
        if not flagged[sl].any(): continue
        fn = f'r.{rx}.{rz}.mca'; mark = ED / f'적용기록{PASS}_r.{rx}.{rz}.json'
        src = K.BASE / fn; dst = K.DST / fn
        if mark.exists():
            dd = json.load(open(mark, encoding='utf8')); tot.update(dd.get('tot', {})); continue      # 이어하기: done 은 아래에서 npy 로 채움
        if not dst.exists():
            shutil.copy2(src, dst); h = sha(dst); assert h == sha(src)
            hf.write(fn + chr(9) + h + chr(9) + '출발점=사본' + chr(9) + time.strftime('%Y-%m-%d %H:%M:%S') + chr(10)); hf.flush()
        raw = dst.read_bytes(); patches = {}; t0 = time.time(); fb = fix[sl]; rt = collections.Counter(); dreg = np.zeros((512, 512), np.int8)
        for i in range(1024):
            lz, lx = (i >> 5) * 16, (i & 31) * 16
            if not fb[lz:lz + 16, lx:lx + 16].any(): continue
            pl = io.payload(raw, i)
            if pl is None: continue
            name, root = io.parse(pl); Pv = io.chunk_volume(root); v = Pv.copy(); T = C.tables(); names_ = io.REG.names
            gz0, gx0 = rz * 512 + lz, rx * 512 + lx

            def plant_stack(col, y):
                ys = []
                while y < 383 and T['plant'][col[y]] and not T['fluid'][col[y]]: ys.append(y); y += 1
                return ys
            for cz_, cx_ in zip(*np.nonzero(fb[lz:lz + 16, lx:lx + 16])):
                Zg, Xg = int(gz0 + cz_), int(gx0 + cx_); dlt = int(fix[Zg, Xg]); col = v[:, cz_, cx_]
                grd = T['ground'][col]; hg0 = int(383 - np.argmax(grd[::-1])) if grd.any() else 0
                if hg0 != Hg[Zg, Xg]: skipc['지면 높이가 지도와 다름'] += 1; continue
                if T['art'][col].any() or T['tree'][col].any(): skipc['인공·나무가 있는 열'] += 1; continue
                y0, y1 = min(hg0, hg0 + dlt) - 1, max(hg0, hg0 + dlt) + 2
                # 옆 4칸(같은 청크 안)과 그 열의 손댈 높이 ±1 에 유체가 있으면 건너뜀
                fl_ = T['fluid'][v[y0:y1 + 1, max(0, cz_ - 1):cz_ + 2, max(0, cx_ - 1):cx_ + 2]].any()
                if fl_: skipc['손댈 높이 옆에 유체'] += 1; continue
                cur = names_[col[hg0]]
                # 둘레 8칸 지표(바꿀 열 빼고)
                z0, z1, x0, x1 = Zg - 1, Zg + 2, Xg - 1, Xg + 2
                rt_ = topn[z0:z1, x0:x1].ravel().copy(); rf = flagged[z0:z1, x0:x1].ravel().copy(); rt_ = np.delete(rt_, 4); rf = np.delete(rf, 4)
                ra = np.delete(abn[z0:z1, x0:x1].ravel(), 4)
                good = ~badname[rt_] & ~rf
                ringn = [nm[int(a)] for a in rt_[good]]
                orig = nm0[int(top0[Zg, Xg])]
                if cur in ringn and (cur not in BAN or cur == orig): tm = cur; matc['원래 재질 유지'] += 1
                else:
                    cnt = collections.Counter(ringn)
                    cand = [n for n, _ in cnt.most_common() if (n not in BAN or n == orig)]
                    if not cand: skipc['둘레에 쓸 재질 없음'] += 1; continue
                    tm = cand[0]; matc[f'{cur}→{tm}'] += 1
                abnames = [nm[int(a)] for a in ra]
                hadsnow = names_[col[hg0 + 1]] == 'snow'
                ringsnow = sum(1 for a in abnames if a == 'snow')
                snow = hadsnow or ringsnow >= 5
                if tm == 'snow_block' and not hadsnow: snow = False
                ps = plant_stack(col, hg0 + 1); oldcov = int(col[ps[0]]) if len(ps) == 1 and not T['snow'][col[ps[0]]] else None
                if dlt > 0:
                    tgt = hg0 + dlt; seg = col[hg0 + 1:tgt + 2]
                    if not (T['air'][seg] | T['plant'][seg]).all() or T['fluid'][seg].any() or T['tree'][seg].any(): skipc['메울 자리에 다른 블록'] += 1; continue
                    for y in ps: col[y] = AIR
                    if cur in SOIL: col[hg0] = DIRT
                    if tm in PLANTABLE: sub = DIRT
                    elif tm in FALLN: sub = state(tm)
                    elif cur in BAN or T['fall'][col[hg0]] or cur in SOIL: sub = STONE
                    else: sub = int(col[hg0])
                    col[hg0 + 1:tgt] = sub
                    try: col[tgt] = state(tm, snowy=snow)
                    except Exception: skipc['상태 못 만든 재질 ' + tm] += 1; v[:, cz_, cx_] = Pv[:, cz_, cx_]; continue
                    tot['메운 열'] += 1
                else:
                    tgt = hg0 + dlt; seg = col[tgt + 1:hg0 + 1]
                    if T['art'][seg].any() or T['tree'][seg].any() or T['fluid'][seg].any() or not T['ground'][col[tgt]]: skipc['깎을 자리에 다른 블록'] += 1; continue
                    if tm in FALLN and not T['ground'][col[tgt - 1]]: skipc['밑이 비어 모래·자갈 못 놓음'] += 1; continue
                    for y in ps: col[y] = AIR
                    col[tgt + 1:hg0 + 1] = AIR
                    try: col[tgt] = state(tm, snowy=snow)
                    except Exception: skipc['상태 못 만든 재질 ' + tm] += 1; v[:, cz_, cx_] = Pv[:, cz_, cx_]; continue
                    tot['깎은 열'] += 1
                # 위: 눈층 / 풀 덮개
                if snow: col[tgt + 1] = SNOWL; tot['눈층'] += 1
                elif tm in PLANTABLE:
                    if oldcov is not None and not T['tallp'][oldcov]: col[tgt + 1] = oldcov; tot['원래 덮개 다시'] += 1
                    elif tm == 'grass_block':
                        rp = [int(a) for a in ra if nm[int(a)] != 'air' and C.PLANT(nm[int(a)]) and nm[int(a)] != 'snow']
                        if rp and ((Xg * 73856093) ^ (Zg * 19349663)) % 8 < len(rp):
                            pn = collections.Counter(nm[a] for a in rp).most_common(1)[0][0]
                            try:
                                if not T['tallp'][io.REG.get(pn)]: col[tgt + 1] = io.REG.get(pn); tot['둘레 덮개로 심음'] += 1
                            except Exception: pass
                dreg[Zg - rz * 512, Xg - rx * 512] = dlt
            ch = v != Pv
            if not ch.any(): continue
            for t in ('fluid_ticks', 'block_ticks', 'block_entities'):
                if t in root:
                    et, arr = root[t][1]
                    keep = [e for e in arr if not ch[io.gint(e, 'y') + 64, io.gint(e, 'z') % 16, io.gint(e, 'x') % 16]]
                    if len(keep) != len(arr): root[t] = (9, (et, keep))
            io.store_volume(root, v, Pv)
            airt = C.tables()['air']; na = ~airt[v]; t_ = 384 - np.argmax(na[::-1], axis=0); t_[~na.any(0)] = 0
            hms = root['Heightmaps'][1]; hms['WORLD_SURFACE'] = (12, io.pack_heightmap(t_))
            for kk in ('MOTION_BLOCKING', 'MOTION_BLOCKING_NO_LEAVES', 'OCEAN_FLOOR'): hms.pop(kk, None)
            for sec in root['sections'][1][1]:
                for kk in ('BlockLight', 'SkyLight'): sec.pop(kk, None)
            root['isLightOn'] = (1, b'\x00')
            patches[i] = io.serialize(name, root); rt['바뀐 칸'] += int(ch.sum()); rt['바뀐 청크'] += 1
        if patches: io.write_region(dst, raw, patches)
        done[sl] = dreg
        P(fn, dict(rt), '%.0f초' % (time.time() - t0))
        tot.update(rt)
        np.save(ED / f'적용{PASS}_r.{rx}.{rz}.npy', dreg)
        json.dump(dict(tot=dict(rt)), open(mark, 'w', encoding='utf8'), ensure_ascii=False)
hf.close()
# 이어하기로 건너뛴 리전의 done 을 npy 에서 다시 채움
for p in ED.glob(f'적용{PASS}_r.*.npy'):
    rx, rz = int(p.stem.split('.')[1]), int(p.stem.split('.')[2])
    done[rz * 512:rz * 512 + 512, rx * 512:rx * 512 + 512] = np.load(p)
np.savez_compressed(ED / f'결정{PASS}.npz', fix=done)
res = dict(합계=dict(tot), 건너뜀=dict(skipc), 재질=dict(matc.most_common(40)), 고칠열=int(flagged.sum()), 고친열=int((done != 0).sum()))
json.dump(res, open(ED / f'적용{PASS}.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
P(json.dumps(res, ensure_ascii=False, indent=1))
