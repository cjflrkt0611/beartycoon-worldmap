"""R1 동해안 만 A·B 물 열·물가 열의 Y48–63 바이옴 칸(4×4×4) 중 얼음·눈 바이옴을 둘레 바다 바이옴으로(정본 읽기만).
python -I -X utf8 d2_만바이옴.py  → 바이옴칸_만바이옴.json, 수치_만바이옴.json
 - 대상 열: 만 A(x5683–5801, z1336–1440)·만 B(x5690–5851, z1962–2125) 상자 안에서 지금 물 열(물 맨 위 ≤ Y62) + R6 보정 뒤 물 열 + 땅 높이 ≤ Y63 물가 열(둘레 2칸 넓힘)
 - 바꿀 칸: 그 열이 걸친 바이옴 칸 중 Y48–63(섹션 칸 y 48,52,56,60) 이고 지금 바이옴이 얼음·눈 바이옴인 것
 - 바다 바이옴: 만 입구 동쪽 바다(물 맨 위 Y62, 바닥 ≤ Y56) 열의 Y60–63 바이옴 중 가장 흔한 것(만마다 따로)"""
import sys, json, collections
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing\16-0\검토2보정')
import numpy as np
from scipy import ndimage as nd
import c0
from c0 import io, L, HERE
FREEZE = {'minecraft:'+n for n in ('snowy_taiga', 'snowy_plains', 'snowy_beach', 'frozen_ocean', 'deep_frozen_ocean', 'frozen_river', 'ice_spikes',
                                   'grove', 'snowy_slopes', 'frozen_peaks', 'jagged_peaks')}
BAYS = {'만A': (5683, 1336, 5801, 1440), '만B': (5690, 1962, 5851, 2125)}
DZ = np.load(HERE/'설계_검토2보정.npz', allow_pickle=True)
def r6_water(x0, z0, x1, z1):
    """R6 보정 뒤 물 열(설계 npz 의 EA·EB 윗면>지반)"""
    M = np.zeros((z1-z0+1, x1-x0+1), bool); M0 = M.copy()
    for s in ('EA', 'EB'):
        X0, Z0 = DZ[s+'_o']; W1 = DZ[s+'_H1'] > DZ[s+'_G1']; W0 = DZ[s+'_H0'] > DZ[s+'_G0']
        zz, xx = np.nonzero(W1 | W0)
        X, Z = xx+X0, zz+Z0; ok = (X >= x0) & (X <= x1) & (Z >= z0) & (Z <= z1)
        M[Z[ok]-z0, X[ok]-x0] = True
    return M
def chunk_bio(cx, cz, cache):
    k = (cx, cz)
    if k not in cache:
        f = L.AR/f'r.{cx >> 5}.{cz >> 5}.mca'
        if ('raw', f) not in cache: cache[('raw', f)] = f.read_bytes()
        p = io.payload(cache[('raw', f)], (cz & 31)*32+(cx & 31))
        cache[k] = io.chunk_biomes(io.parse(p)[1]) if p else None
    return cache[k]
def bio_at(x, y, z, cache):
    b = chunk_bio(x >> 4, z >> 4, cache)
    if b is None: return None
    n = (y+64) >> 4; i = (((y & 15) >> 2) << 4) | (((z & 15) >> 2) << 2) | ((x & 15) >> 2)
    return io.BIO.names[int(b[n, i])]
cache = {}; CELLS = []; NUM = {}
for bay, (x0, z0, x1, z1) in BAYS.items():
    V, (X0, Z0) = c0.read(x0, z0, x1+40, z1)
    V = V[:, z0-Z0:z1-Z0+1, x0-X0:x1+40-X0+1]
    H = c0.ground(V); w = c0.WATER()[V]; WT = np.where(w.any(0), 383-np.argmax(w[::-1], 0)-64, -999)
    SZ, SX = H.shape
    wet = (WT >= H) & (WT <= 62)
    # 바다 바이옴: 상자 동쪽 40칸(바다) 중 깊은 물 열
    sea = wet & (H <= 56); sea[:, :x1-x0-10] = False
    cnt = collections.Counter()
    zz, xx = np.nonzero(sea)
    for z_, x_ in list(zip(zz, xx))[::7]:
        cnt[bio_at(int(x_+x0), 61, int(z_+z0), cache)] += 1
    oc = [b for b, _ in cnt.most_common() if 'ocean' in b and b not in FREEZE]
    TGT = oc[0]
    # 대상 열
    wet_b = wet[:, :x1-x0+1]; Hb = H[:, :x1-x0+1]
    r6 = r6_water(x0, z0, x1, z1)
    shore = (Hb <= 63) & ~wet_b
    tgt = wet_b | r6 | nd.binary_dilation(shore, iterations=2) & (Hb <= 66)
    # 원래 바다(상자 동쪽 끝과 이어진 물 중 만 판 곳 밖)도 들어가지만 얼음 바이옴이 아니면 바뀌지 않음
    zz, xx = np.nonzero(tgt)
    cellset = {((int(x)+x0) >> 2, (int(z)+z0) >> 2) for z, x in zip(zz, xx)}
    before = collections.Counter(); n_chg = 0
    for (cx4, cz4) in sorted(cellset):
        for y in (48, 52, 56, 60):
            b = bio_at(cx4*4, y, cz4*4, cache); before[b] += 1
            if b in FREEZE:
                CELLS.append(dict(x=cx4*4, y=y, z=cz4*4, 전=b, 후=TGT, 만=bay)); n_chg += 1
    # 검사: 물 열의 물 맨 위 Y, 물가 열의 눈 놓일 Y(땅+1) 바이옴
    chg = {(c['x'] >> 2, c['y'] >> 2, c['z'] >> 2): c['후'] for c in CELLS}
    def after(x, y, z):
        return chg.get((x >> 2, y >> 2, z >> 2)) or bio_at(x, y, z, cache)
    fz_b = fz_a = fz_hi = 0; seen = 0; hi_list = collections.Counter()
    for z, x in zip(zz, xx):
        X, Z = int(x)+x0, int(z)+z0
        ys = []
        if wet_b[z, x]: ys.append(int(WT[z, x]))
        elif r6[z, x]: ys.append(62)
        else: ys.append(int(Hb[z, x])+1)
        for y in ys:
            seen += 1
            if bio_at(X, y, Z, cache) in FREEZE: fz_b += 1
            if after(X, y, Z) in FREEZE:
                if y <= 63: fz_a += 1
                else: fz_hi += 1; hi_list[after(X, y, Z)] += 1
    # 덧붙임: 물가 열(땅 ≤ Y66) 눈 놓일 자리가 Y64–67 얼음·눈 바이옴 칸이면 그 칸을 바로 위(Y68) 땅 바이옴으로(같은 열 윗면 바이옴과 맞춤)
    add = 0
    for z, x in zip(zz, xx):
        X, Z = int(x)+x0, int(z)+z0
        if wet_b[z, x] or r6[z, x]: continue
        y = int(Hb[z, x])+1
        if 64 <= y <= 67 and after(X, y, Z) in FREEZE:
            up = bio_at(X, 68, Z, cache)
            if up in FREEZE: continue
            k = (X >> 2, 16, Z >> 2)
            if k in chg: continue
            c = dict(x=(X >> 2)*4, y=64, z=(Z >> 2)*4, 전=bio_at(X, 64, Z, cache), 후=up, 만=bay, 범위='Y64-67 물가')
            CELLS.append(c); chg[k] = up; add += 1
    fz_hi2 = sum(1 for z, x in zip(zz, xx) if not wet_b[z, x] and not r6[z, x] and 64 <= int(Hb[z, x])+1 <= 67
                 and after(int(x)+x0, int(Hb[z, x])+1, int(z)+z0) in FREEZE)
    NUM[bay] = dict(물가Y64_67덧붙임칸=add, 덧붙임뒤_Y64_67얼음눈=fz_hi2, 바다바이옴=TGT, 바다바이옴표본=dict(cnt.most_common(5)), 대상열=int(tgt.sum()), 대상바이옴칸=len(cellset)*4,
                   대상칸_지금바이옴=dict(before.most_common()), 바꿀칸=n_chg,
                   검사자리=seen, 얼음눈바이옴_전=fz_b, 얼음눈바이옴_후_Y63이하=fz_a, 얼음눈바이옴_후_Y64이상=fz_hi, Y64이상=dict(hi_list))
    print(bay, NUM[bay], flush=True)
NUM['바꿀칸_합'] = len(CELLS)
NUM['리전'] = sorted({f"r.{c['x'] >> 9}.{c['z'] >> 9}.mca" for c in CELLS})
json.dump(dict(칸=CELLS), open(HERE/'바이옴칸_만바이옴.json', 'w', encoding='utf8'), ensure_ascii=False)
json.dump(NUM, open(HERE/'수치_만바이옴.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
print('바꿀 칸', len(CELLS), NUM['리전'])
