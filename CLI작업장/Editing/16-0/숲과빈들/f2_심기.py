"""19-5 바람 고원 밑 숲 심기(세계 쓰기 0). 무리.npz 의 밑동 자리에 기존 맵 나무 도감(15-2 s3_배정.py 의 load_lib: 자작 계열·특수블록 나무 뺌)을 심어 칸 목록을 만든다.
→ 고원밑숲_칸.json (칸마다 x,y,z,전,후), 고원밑숲_심기수치.json
 - 128칸 창마다 정본을 읽고(둘레 24), 앞 창에서 심은 칸을 얹은 뒤 심음. 전 = 정본 지금 블록.
 - 잎은 모두 persistent=true. 원목은 공기·풀·꽃·눈 한 겹 자리만, 잎은 빈 자리만(땅·벽을 파지 않음). 막힌 잎이 15% 넘거나 다른 나무와 3% 넘게 겹치면 다른 나무·자리.
 - 나무 전체 발자국(모든 열)이 고원 밑 A–D 칸+8, 설치 상자+8, 흙길·인공+2, 물, 폭포 동굴 입구 30칸, 고원 윗면(Y175↑)에 닿으면 안 심음.
 - 밑동: 맨 아래 원목 밑이 땅이어야 함(3칸까지 원목으로 내려 이음, 물이면 안 심음). 심은 뒤 원목에 안 닿은 잎 덩어리는 걷음."""
import sys, json, math, random, collections, time, importlib.util
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing\16-0\숲과빈들')
import c0_공통 as C
io, L = C.io, C.L
spec = importlib.util.spec_from_file_location('s3', C.WS/'Editing/15-2/나무/s3_배정.py'); s3 = importlib.util.module_from_spec(spec); spec.loader.exec_module(s3)
s3.load_lib()
LIB = s3.LIB
SHAPES_OD = {'둥근형', '우산형(넓게 퍼짐)'}
BADW = ('jungle', 'acacia', 'mangrove', 'cherry', 'pale_oak', 'birch', 'crimson', 'warped', 'azalea')      # 참나무·짙은 참나무·가문비 재목만
for t in list(LIB):
    if any(any(b_ in io.REG.names[int(i)] for b_ in BADW) for i in np.unique(LIB[t]['b'])): del LIB[t]
def pool(fam, cls):
    ci = s3.CORDER.index(cls)
    for step in (0, -1, 1):
        if not (0 <= ci+step < 3): continue          # 소·중·대만(거대 이상 안 씀: 평범한 고원 밑 들, B9)
        c_ = s3.CORDER[ci+step]
        out = [t for t, d in LIB.items() if d['fam'] == fam and d['cls'] == c_ and not d['special'] and (d['shape'] == '원뿔형' if fam == 'spruce' else d['shape'] in SHAPES_OD)]
        if out: return out
    return []
m = np.load(C.HERE/'무리.npz'); CL, P = m['CL'], m['P']; MX0, MZ0 = [int(v) for v in m['origin']]; ABCD8 = m['ABCD8']; PLAT = m['PLAT']
P = P.copy(); P[:, 0] += MX0; P[:, 1] += MZ0          # 무리.npz 의 밑동은 판독 배열 칸 번호 → 세계 좌표
d = C.load('바람'); SZ, SX = CL.shape
BOX8, _ = C.box_mask(MX0, MZ0, SZ, SX, 8)
ZZ, XX = np.mgrid[MZ0:MZ0+SZ, MX0:MX0+SX]
CANF = ABCD8 | BOX8 | nd.binary_dilation(d['PATH'] | d['ART'], np.ones((5, 5), bool)) | (np.hypot(XX-C.M2[0], ZZ-C.M2[2]) < 30) | PLAT | (d['G'] >= 175) | d['WAT']
ZONE_OF = {}
info = json.load(open(C.HERE/'무리_수치.json', encoding='utf8'))
for z_ in ('가', '라', '다'):
    for mm in info[z_]['무리']: ZONE_OF[mm['번호']] = z_
def zone_of(x, z, cid):
    if cid in ZONE_OF: return ZONE_OF[cid]
    return '다' if x > 5480 else '라' if z < 1620 else '가'
rnd = random.Random(1611)
def pick_fam(zn, snowy, z):
    if snowy: return 'spruce'
    r = rnd.random()
    if zn == '라': return 'spruce' if r < 0.75 else 'oak'
    if zn == '가': return 'oak' if r < 0.55 else 'dark' if r < 0.85 else 'spruce'
    sp = 0.35 if z < 1650 else 0.18
    return 'spruce' if r < sp else 'dark' if r < sp+0.1 else 'oak'
def pick_cls(core):
    r = rnd.random()
    if core < 0: return '소' if r < 0.5 else '중'
    if core > 0.6: return '소' if r < 0.2 else '중' if r < 0.7 else '대'
    return '소' if r < 0.45 else '중' if r < 0.9 else '대'
PERS = {}
def pers(i):
    if i in PERS: return PERS[i]
    nmx = io.REG.names[i]
    if nmx.endswith('_leaves'):
        pr = dict(io.REG.props[i]); pr['persistent'] = 'true'; PERS[i] = io.REG.get('minecraft:'+nmx, **pr)
    else: PERS[i] = i
    return PERS[i]
WIN, MG = 128, 24
pts = P[:, :2].astype(int)
tiles = sorted({(int(x)//WIN*WIN, int(z)//WIN*WIN) for x, z in pts}, key=lambda t: (t[1], t[0]))
CELLS = {}          # (x,y,z) -> [전 id, 후 id]
st = collections.Counter(); placed = []; USE = collections.Counter(); t0 = time.time()
for (wx, wz) in tiles:
    V0, (X0, Z0) = L.read_box(wx-MG, wz-MG, wx+WIN+MG-1, wz+WIN+MG-1)
    HY, HZ, HX = V0.shape
    V = V0.copy()
    for (x, y, z), (a, b) in CELLS.items():
        if X0 <= x < X0+HX and Z0 <= z < Z0+HZ: V[y+64, z-Z0, x-X0] = b
    Vp = V.copy()
    K = s3.luts()
    Hg = s3.ground(V, K)
    sel = [i for i, (x, z) in enumerate(pts) if wx <= x < wx+WIN and wz <= z < wz+WIN]
    for i in sel:
        x, z, core, cid = int(P[i, 0]), int(P[i, 1]), float(P[i, 2]), int(P[i, 3])
        zn = zone_of(x, z, cid); snowy = bool(d['SNOW'][z-MZ0, x-MX0])
        fam = pick_fam(zn, snowy, z); cls = pick_cls(core)
        cands = pool(fam, cls)
        if not cands: st['후보없음'] += 1; continue
        rnd.shuffle(cands); cands.sort(key=lambda t: USE[t]); cands = cands[:5]; rnd.shuffle(cands)
        done = False
        for t in cands:
            dl = LIB[t]; rr = rnd.randrange(4); vx, vz, vb = s3.variant(t, rr)
            islog = K['LOG'][vb]
            for dx, dz in [(0, 0), (1, 0), (-1, 0), (0, 1), (0, -1), (2, 1), (-1, 2)]:
                ax, az = x+dx-X0, z+dz-Z0
                gy = Hg[az, ax]
                if gy <= 0: continue
                Xl = vx+ax; Zl = vz+az; Yl = dl['y']+gy+1
                if (Xl < 0).any() or (Xl >= HX).any() or (Zl < 0).any() or (Zl >= HZ).any() or (Yl >= 175+64).any(): st['상자밖_높이'] += 1; continue
                gxz = (Zl+Z0-MZ0, Xl+X0-MX0)
                if (gxz[0] < 0).any() or (gxz[0] >= SZ).any() or (gxz[1] < 0).any() or (gxz[1] >= SX).any(): st['판독밖'] += 1; continue
                if CANF[gxz].any(): st['지킬곳닿음'] += 1; continue
                cur = V[Yl, Zl, Xl]
                if K['WAT'][cur].any(): st['물닿음'] += 1; continue
                if (K['LF'][cur] | K['LOG'][cur]).sum() > 0.03*len(cur): st['나무겹침'] += 1; continue
                if (islog & ~(K['A'][cur] | K['SOFT'][cur] | K['EX'][cur] | K['LF'][cur])).any(): st['줄기막힘'] += 1; continue
                free = K['A'][cur] | K['SOFT'][cur] | K['EX'][cur] | (K['LF'][cur] & islog)
                if (~free & ~islog).sum() > 0.15*(~islog).sum(): st['잎막힘'] += 1; continue
                bl = (dl['y'] == 0) & islog; fill = []; bad = False
                for xx, zz, bb in zip(Xl[bl], Zl[bl], vb[bl]):
                    yy = gy; n_ = 0
                    while yy > 0 and not K['G'][V[yy, zz, xx]] and n_ < 3:
                        if not (K['A'][V[yy, zz, xx]] or K['SOFT'][V[yy, zz, xx]]): bad = True; break
                        fill.append((yy, zz, xx, bb)); yy -= 1; n_ += 1
                    if bad or not K['G'][V[yy, zz, xx]] or K['WAT'][V[yy, zz, xx]]: bad = True; break
                if bad: st['밑동뜸'] += 1; continue
                Yi, Zi, Xi, Bi = Yl[free], Zl[free], Xl[free], vb[free]
                dbl = K['DBL'][cur[free]]
                for yy, zz, xx in zip(Yi[dbl], Zi[dbl], Xi[dbl]):          # 겹풀 짝 칸 걷기
                    for oy in (-1, 1):
                        y2 = yy+oy
                        if 0 <= y2 < HY and K['DBL'][V[y2, zz, xx]] and io.REG.names[V[y2, zz, xx]] == io.REG.names[V[yy, zz, xx]]: V[y2, zz, xx] = io.AIR
                V[Yi, Zi, Xi] = np.array([pers(int(b)) for b in Bi])
                for (yy, zz, xx, bb) in fill: V[yy, zz, xx] = bb
                USE[t] += 1
                placed.append(dict(x=int(ax+X0), z=int(az+Z0), y=int(gy+1-64), t=t, rot=rr*90, fam=fam, cls=dl['cls'], h=dl['h'], 구역=zn, 무리=cid))
                done = True; break
            if done: break
        if not done: st['못심음'] += 1
    K = s3.luts()
    # 원목에 안 닿은 새 잎 덩어리 걷기(26이웃)
    newm = V != Vp
    TL = K['LOG'][V] | K['LF'][V]
    lab, n = nd.label(TL, np.ones((3, 3, 3), bool))
    if n:
        hl = np.zeros(n+1, bool); hl[np.unique(lab[K['LOG'][V]])] = True; hl[0] = True
        orph = K['LF'][V] & ~hl[lab] & newm
        st['줄기없는잎걷음'] += int(orph.sum()); V[orph] = Vp[orph]
    ch = np.nonzero(V != Vp)
    for yy, zz, xx in zip(*ch):
        key = (int(xx+X0), int(yy-64), int(zz+Z0))
        if key in CELLS: CELLS[key][1] = int(V[yy, zz, xx])
        else: CELLS[key] = [int(V0[yy, zz, xx]), int(V[yy, zz, xx])]
    st['창'] += 1
    print('창', wx, wz, '그루', len(placed), '칸', len(CELLS), dict(st), f'{time.time()-t0:.0f}s', flush=True)
cells = [dict(x=x, y=y, z=z, 전=io.REG.keys[a], 후=io.REG.keys[b]) for (x, y, z), (a, b) in sorted(CELLS.items(), key=lambda kv: (kv[0][2], kv[0][0], kv[0][1])) if a != b]
json.dump(dict(칸=cells), open(C.HERE/'고원밑숲_칸.json', 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':'))
fc = collections.Counter(p['fam'] for p in placed); cc = collections.Counter(p['cls'] for p in placed); zc = collections.Counter(p['구역'] for p in placed)
res = dict(밑동자리=len(P), 심은그루=len(placed), 칸=len(cells), 계열=dict(fc), 크기=dict(cc), 구역=dict(zc), 도감나무종류=len(USE), 많이쓴나무=USE.most_common(5),
           자작=sum(1 for c in cells if 'birch' in c['후']), 거름=dict(st), 최고Y=max(c['y'] for c in cells))
json.dump(dict(res, 그루=placed), open(C.HERE/'고원밑숲_심기수치.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
print(json.dumps(res, ensure_ascii=False))
