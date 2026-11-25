# 09-5_계단밭넓히기.py 끝에서 exec 로 불림(같은 이름공간: V=새 밭(백업 지형 위), V0=백업, VC=지금 세계, FARM, PROT2, wet, T, G …)
# 1) 새 밭 둘레 6칸 안 = 새 것, 2) 그 바깥 나무(09-4 샘플나무) 중 밑동이 밭에서 12칸 안 → 통째 걷음, 3) 오두막, 4) 지금 세계에 씀
import gzip as _gz, struct as _st, os as _os, json as _js
AREA = nd.binary_dilation(FARM, iterations=6)
# 지금 세계와 백업이 나무 말고도 다른 칸(사용자 손질 등)이 AREA 안에 있으면 수만 셈
TREEL = lut(lambda n: n.endswith('_leaves') or (n.startswith(('oak_', 'spruce_', 'birch_', 'jungle_', 'dark_oak_', 'acacia_')) and n.endswith(('_log', '_wood', '_fence'))))
diffA = (VC != V0) & AREA[None]
st['합치기_밭자리_나무아닌차이칸'] = int((diffA & ~TREEL[VC] & ~TREEL[V0]).sum())
VC[:, AREA] = V[:, AREA]
st['합치기_바꾼열'] = int(AREA.sum())
# 2) 나무 걷기(밑동 기준, 반지름 7 원기둥 안의 나무 칸 중 백업과 다른 것)
PLF = WS/'Editing/09-4/샘플나무목록.json'
PLs = _js.load(open(PLF))
dA = nd.distance_transform_edt(~AREA)
keep_trees, gone = [], 0
for p in PLs:
    i_, k_ = p['x'] - X0, p['z'] - Z0
    if 0 <= i_ < SX and 0 <= k_ < SZ and dA[k_, i_] <= 12:
        z1, z2, x1, x2 = max(0, k_-7), min(SZ, k_+8), max(0, i_-7), min(SX, i_+8)
        y1, y2 = Y(p['y'])-4, Y(p['y'])+p['h']+3
        sub = VC[y1:y2, z1:z2, x1:x2]; sub0 = V0[y1:y2, z1:z2, x1:x2]
        zz_, xx_ = np.mgrid[z1:z2, x1:x2]; cyl = np.hypot(zz_-k_, xx_-i_) <= 7.2
        m = TREEL[sub] & (sub != sub0) & cyl[None]
        sub[m] = sub0[m]; gone += 1
    else:
        keep_trees.append(p)
st['밭둘레_걷은나무'] = gone
# 3) 오두막
SCH = Path(_os.path.expandvars(r'%APPDATA%\.minecraft\shader-instance-26.2\config\worldedit\schematics\bt_lob10_h1_cottage.schem'))
_, r_ = io.parse(_gz.decompress(SCH.read_bytes()))
if 'Schematic' in r_: r_ = r_['Schematic'][1]
CW, CH, CL = io.gint(r_, 'Width'), io.gint(r_, 'Height'), io.gint(r_, 'Length')
off = _st.unpack('>3i', r_['Offset'][1])
pal = {io.gint(r_['Palette'][1], k): k for k in r_['Palette'][1]}
def _varints(b):
    a = np.frombuffer(b, np.uint8); end = (a & 0x80) == 0; gid = np.r_[0, np.cumsum(end)[:-1]]; start = np.r_[0, np.nonzero(end)[0][:-1]+1]
    posin = np.arange(len(a))-start[gid]
    return np.bincount(gid, weights=((a & 0x7f).astype(np.float64)*(2.0**(7*posin))), minlength=int(end.sum())).astype(np.int64)
CV = _varints(r_['BlockData'][1])[:CW*CH*CL].reshape(CH, CL, CW)
AX, AY, AZ = -off[0], -off[1], CL - 1            # 기준점: 가로 가운데, 발 높이, 정면 가장자리(+z 쪽이 정면)
ROTN = {'north': 'east', 'east': 'south', 'south': 'west', 'west': 'north'}
def _rp(p, r):
    p = dict(p)
    for _ in range(r):
        q = dict(p)
        for a in ('north', 'east', 'south', 'west'):
            if a in p: q[ROTN[a]] = p[a]
        if p.get('facing') in ROTN: q['facing'] = ROTN[p['facing']]
        if p.get('axis') in ('x', 'z'): q['axis'] = 'z' if p['axis'] == 'x' else 'x'
        if 'rotation' in p: q['rotation'] = str((int(p['rotation']) + 4) % 16)
        p = q
    return p
def _rot(x, z, R): return [(x, z), (-z, x), (-x, -z), (z, -x)][R % 4]
def _key(k, R):
    n = k.split('[')[0]; pr = dict(kv.split('=', 1) for kv in k[:-1].split('[', 1)[1].split(',')) if '[' in k else {}
    return io.REG.get(n, **_rp(pr, R))
# 자리 고르기: 길 시작(3226,2994) 둘레, 밭에서 9칸 밖, 상자·물 밖, 땅 높이 차 3 이하
solidC = ~OPEN[VC] & ~WATER[VC]
GC = (SY - 1 - np.argmax(solidC[::-1], 0)) - 64
PS = np.array([3226, 2994])
best = None
for cz_ in range(int(PS[1])-45, int(PS[1])+46, 2):
    for cx_ in range(int(PS[0])-45, int(PS[0])+46, 2):
        d = np.array([PS[0]-cx_, PS[1]-cz_], float)
        if np.hypot(*d) < 14: continue
        R = int(np.argmax([np.dot(d, v) for v in ((0, 1), (-1, 0), (0, -1), (1, 0))]))   # 정면(+z)이 길 쪽을 보게
        cells = [(_rot(x-AX, z-AZ, R)) for z in range(CL) for x in range(CW)]
        xs_ = np.array([cx_ + a for a, b in cells]) - X0; zs_ = np.array([cz_ + b for a, b in cells]) - Z0
        if xs_.min() < 3 or zs_.min() < 3 or xs_.max() >= SX-3 or zs_.max() >= SZ-3: continue
        if (dA[zs_, xs_] < 9).any() or PROT2[zs_, xs_].any() or wet[zs_, xs_].any(): continue
        g_ = GC[zs_, xs_]
        if g_.max() - g_.min() > 3: continue
        score = (g_.max() - g_.min()) * 3 + np.hypot(*d) * 0.15
        if best is None or score < best[0]: best = (score, cx_, cz_, R, int(np.median(g_)))
assert best, '오두막 자리 없음'
_, CX, CZ, CR, CG = best
FEET = CG + 1
nb = 0
for y in range(CH):
    for z in range(CL):
        for x in range(CW):
            a, b = _rot(x-AX, z-AZ, CR); i_, k_ = CX + a - X0, CZ + b - Z0
            k = pal[int(CV[y, z, x])]
            if k.startswith('minecraft:structure_void'): continue
            wy = FEET + (y - AY)
            if y < AY and k.split('[')[0] in ('minecraft:air', 'minecraft:cave_air'): continue
            VC[Y(wy), k_, i_] = _key(k, CR); nb += 1
# 밑 메움(땅까지 돌), 위·둘레 2칸 비움(나무·풀)
fp = np.zeros((SZ, SX), bool)
for z in range(CL):
    for x in range(CW):
        a, b = _rot(x-AX, z-AZ, CR); fp[CZ + b - Z0, CX + a - X0] = True
for k_, i_ in zip(*np.nonzero(fp)):
    y = FEET - AY - 1
    while y > GC[k_, i_] - 1 and y > FEET - 12:
        if OPEN[VC[Y(y), k_, i_]]: VC[Y(y), k_, i_] = S('cobblestone')
        y -= 1
apron = nd.binary_dilation(fp, iterations=2) & ~fp
for k_, i_ in zip(*np.nonzero(apron)):
    g = GC[k_, i_]
    if g < FEET - 1:                                   # 둘레가 낮으면 흙으로 돋움(입구 앞 턱 없게)
        VC[Y(g)+1:Y(FEET-1), k_, i_] = S('dirt'); VC[Y(FEET-1), k_, i_] = S('grass_block', snowy='false')
    elif g >= FEET:                                    # 높으면 발 높이까지 깎음
        VC[Y(FEET):Y(g)+1, k_, i_] = S('air'); VC[Y(FEET-1), k_, i_] = S('grass_block', snowy='false')
    for y in range(FEET, FEET + 4):
        if TREEL[VC[Y(y), k_, i_]] or N[VC[Y(y), k_, i_]] in ('short_grass', 'tall_grass', 'fern', 'bush'): VC[Y(y), k_, i_] = S('air')
st['오두막'] = dict(설계도='bt_lob10_h1_cottage', 기준점=[CX, FEET, CZ], 정면=['남', '서', '북', '동'][CR], 블록=nb, 크기=[CW, CL, CH])
D2 = VC != VC0
st['세계_바뀐칸'] = int(D2.sum())
# 나중 확인용 그림(지금 세계 전후)
a, b = topimg(VC0), topimg(VC)
cv = Image.new('RGB', (a.width*2+10, a.height), (255, 255, 255)); cv.paste(a, (0, 0)); cv.paste(b, (a.width+10, 0))
dr = ImageDraw.Draw(cv)
for x in range(0, SX, 32): dr.text((a.width+10+x*3, 2), str(X0+x), fill=(255, 255, 0))
for z in range(0, SZ, 32): dr.text((a.width+12, z*3), str(Z0+z), fill=(255, 255, 0))
cv.save(PV/f'계단밭_위_전후{"" if MODE == "write" else "_시험"}.png')
log({k: v for k, v in st.items() if not isinstance(v, list)})
json.dump(st, open(QA/f'계단밭_통계{"" if MODE == "write" else "_시험"}.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1, default=int)
if MODE == 'write':
    L.write_box(VC, VC0, (X0, Z0), log=log)
    _js.dump(keep_trees, open(PLF, 'w'), indent=0)
log('끝', MODE)
