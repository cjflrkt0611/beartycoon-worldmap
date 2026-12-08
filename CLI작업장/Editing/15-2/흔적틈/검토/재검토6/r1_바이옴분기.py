"""재검토6 ①: 15-2_바이옴칠.py '바닥' 분기 독립 확인(읽기만, 세계 쓰기 0).
python -I -X utf8 r1_바이옴분기.py → r1_바이옴분기.json
- 도구와 따로 짠 흉내(옛 동작 = 바닥 무시, 새 동작 = 바닥 반영)로 정본 청크 바이옴을 칠해 보고 차이를 셈
- 틈 판 칸(흔적틈 6판 목록에서 틈 이름 + 후=air)이 칠한 뒤 어떤 바이옴 4×4×4 칸에 드는지, 지표 바이옴과 같은지
- 바이옴 흐림(BiomeManager 이웃 8칸) 후보 가운데 다른 바이옴이 섞이는 판 칸 비율(기억값 기반 추정)
- 손계산 예 몇 개"""
import sys, json, collections, importlib.util
sys.dont_write_bytecode = True
from pathlib import Path
import numpy as np
SRC = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Source'); sys.path.insert(0, str(SRC))
import b31_io as io, b94_lib as L
sp = importlib.util.spec_from_file_location('c121', str(SRC / '12-1_공통.py')); C = importlib.util.module_from_spec(sp); sp.loader.exec_module(C)
HERE = Path(__file__).parent; TT = HERE.parent.parent; ZO = TT.parent / '구역칠'
BL = json.load(open(ZO / '바이옴_구역칠_9_틈6.json', encoding='utf8'))['칸']
BL0 = json.load(open(ZO / '바이옴_구역칠_9.json', encoding='utf8'))['칸']
TP = json.load(open(TT / 'plan_흔적틈_6.json', encoding='utf8'))['칸']
PL = json.load(open(TT / '자리_6.json', encoding='utf8'))
CUSTOM = {'amber', 'copper', 'maple', 'old_lakebed', 'olive', 'russet'}
def bid(n):
    n = n.split(':')[-1]; return io.BIO.get(('beartycoon:' if n in CUSTOM else 'minecraft:') + n)
kc = np.zeros(0, np.int8)
def kinds():
    global kc
    n = len(io.REG.names)
    if len(kc) < n: kc = np.concatenate([kc, np.array([C.kind_of(x) for x in io.REG.names[len(kc):]], np.int8)])
    return kc
cache = {}
def chunk(cx, cz):
    if (cx, cz) not in cache:
        raw = (L.AR / f'r.{cx >> 5}.{cz >> 5}.mca').read_bytes(); pl = io.payload(raw, (cz & 31) * 32 + (cx & 31))
        _, root = io.parse(pl); v = io.chunk_volume(root)
        sol = kinds()[v] >= 4; top = np.where(sol.any(0), 383 - np.argmax(sol[::-1], 0), 0)   # 색인(Y+64)
        cache[(cx, cz)] = (v, top, io.chunk_biomes(root))
    return cache[(cx, cz)]
def sim(cells, use_floor):
    """칠한 뒤 바이옴: {(cx,cz): cb} 와 바뀐 4x4x4 칸 집합"""
    out = {}; changed = {}; log = {}
    for c in cells:
        cx, cz = c['x'] >> 4, c['z'] >> 4; v, top, cb0 = chunk(cx, cz)
        cb = out.setdefault((cx, cz), cb0.copy())
        bx, bz = (c['x'] & 15) >> 2, (c['z'] & 15) >> 2
        g = top[bz * 4:bz * 4 + 4, bx * 4:bx * 4 + 4]
        lo_idx = int(g.min()) - 8                     # 색인 단위
        y4s = max(0, lo_idx // 4); y4t = min(95, (int(g.max()) + 1) // 4)
        w0, w1 = bid(c['전']), bid(c['후'])
        surf = cb0[y4t // 4, ((y4t % 4) << 4) | (bz << 2) | bx]
        fl = c.get('바닥') if use_floor else None
        if surf not in (w0, w1): continue
        if surf == w1 and fl is None: continue
        bottom = y4s if fl is None else max(0, min(y4s, (int(fl) + 64) // 4))
        for y4 in range(bottom, 96):
            i = ((y4 % 4) << 4) | (bz << 2) | bx; s = y4 // 4
            if y4 < y4s: new = w1
            elif cb[s, i] == w0: new = w1
            else: continue
            if cb[s, i] != new: changed[(cx, cz, s, i)] = (int(cb[s, i]), int(new)); cb[s, i] = new
        log[(c['x'], c['z'])] = dict(gmin_Y=int(g.min()) - 64, gmax_Y=int(g.max()) - 64, y4s=y4s, y4s_Y=y4s * 4 - 64, bottom=bottom, bottom_Y=bottom * 4 - 64, 바닥=fl, 전=c['전'], 후=c['후'], 구역=c.get('구역'))
    return out, changed, log
res = {}
# 0) 목록 자체: 바닥 붙은 칸, 틈만 칸
fl_cells = [c for c in BL if '바닥' in c]
res['바닥칸'] = len(fl_cells); res['틈만칸'] = sum(1 for c in BL if c.get('구역') == '틈만')
res['틈만_전≠후'] = sum(1 for c in BL if c.get('구역') == '틈만' and c['전'] != c['후'])
k0 = {(c['x'], c['z']): c for c in BL0}
res['바닥없는칸_9판과_다름'] = sum(1 for c in BL if '바닥' not in c and ((c['x'], c['z']) not in k0 or {k: v for k, v in k0[(c['x'], c['z'])].items()} != {k: v for k, v in c.items()}))
res['9판칸_빠짐'] = sum(1 for k in k0 if k not in {(c['x'], c['z']) for c in BL})
res['바닥붙은_9판칸_바닥외_다름'] = sum(1 for c in BL if '바닥' in c and c.get('구역') != '틈만' and {k: v for k, v in c.items() if k != '바닥'} != k0.get((c['x'], c['z'])))
# 1) 옛/새 흉내
out_old, ch_old, _ = sim(BL, False)
out_new, ch_new, log = sim(BL, True)
res['옛동작_바뀐4x4x4'] = len(ch_old); res['새동작_바뀐4x4x4'] = len(ch_new)
extra = {k: v for k, v in ch_new.items() if k not in ch_old}
diffval = [k for k in ch_old if k in ch_new and ch_old[k] != ch_new[k]]
missing = [k for k in ch_old if k not in ch_new]
res['새에만_바뀐'] = len(extra); res['옛에만_바뀐'] = len(missing); res['값다름'] = len(diffval)
# 새에만 바뀐 칸이 모두 바닥 열·y4s 아래인지
fl_cols = {}
for c in fl_cells:
    cx, cz = c['x'] >> 4, c['z'] >> 4; fl_cols[(cx, cz, (c['z'] & 15) >> 2, (c['x'] & 15) >> 2)] = log.get((c['x'], c['z']))
bad_extra = 0; ext_ex = []
for (cx, cz, s, i), (a, b) in extra.items():
    bz, bx = (i >> 2) & 3, i & 3; y4 = s * 4 + (i >> 4)
    lg = fl_cols.get((cx, cz, bz, bx))
    if lg is None or y4 >= lg['y4s']: bad_extra += 1
    if len(ext_ex) < 6: ext_ex.append(dict(x=cx * 16 + bx * 4, z=cz * 16 + bz * 4, Y=y4 * 4 - 64, 전=io.BIO.names[a], 후=io.BIO.names[b]))
res['새에만_바뀐_중_바닥열y4s아래아님'] = bad_extra; res['새에만_바뀐_예'] = ext_ex
res['새에만_바뀐_전바이옴'] = dict(collections.Counter(io.BIO.names[a] for a, b in extra.values()))
res['새에만_바뀐_후바이옴'] = dict(collections.Counter(io.BIO.names[b] for a, b in extra.values()))
# 2) 틈 판 칸이 드는 바이옴(칠한 뒤)
names_gap = [t['이름'] for t in PL['틈']]
def biome_at(out, x, y, z):
    cx, cz = x >> 4, z >> 4
    cb = out[(cx, cz)] if (cx, cz) in out else chunk(cx, cz)[2]
    y4 = (y + 64) >> 2; return int(cb[y4 // 4, ((y4 % 4) << 4) | (((z & 15) >> 2) << 2) | ((x & 15) >> 2)])
def qbiome(out, qx, qy, qz):
    return biome_at(out, qx * 4, qy * 4, qz * 4)
gap = {}
for c in TP:
    if c['왜'] in names_gap and c['후'].split(':')[-1] == 'air': gap.setdefault(c['왜'], []).append((c['x'], c['y'], c['z']))
blk = {(c['x'], c['z']): c for c in BL}
for g, cells in gap.items():
    r = dict(판칸=len(cells))
    surf_t = {}
    bad = collections.Counter(); bad_old = collections.Counter(); fz_any = 0; fz_deep = 0; near_cols = set(); ex = []; nocol = 0; floor_mis = 0
    colmin = {}
    for x, y, z in cells:
        k = ((x >> 2) << 2, (z >> 2) << 2); colmin[k] = min(colmin.get(k, 999), y)
    for k, ymin in colmin.items():
        c = blk.get(k)
        if c is None or '바닥' not in c: nocol += 1; continue
        if c['바닥'] > ymin - 1: floor_mis += 1
    for x, y, z in cells:
        k = ((x >> 2) << 2, (z >> 2) << 2); c = blk.get(k)
        cx, cz = x >> 4, z >> 4; v, top, cb0 = chunk(cx, cz); bx, bz = (x & 15) >> 2, (z & 15) >> 2
        y4t = min(95, (int(top[bz * 4:bz * 4 + 4, bx * 4:bx * 4 + 4].max()) + 1) // 4)
        tgt = biome_at(out_new, x, y4t * 4 - 64, z)          # 칠한 뒤 그 기둥 지표 바이옴
        got = biome_at(out_new, x, y, z); got0 = biome_at(out_old, x, y, z)
        if got != tgt:
            bad[io.BIO.names[got]] += 1
            if len(ex) < 5: ex.append(dict(x=x, y=y, z=z, 지금=io.BIO.names[got], 지표=io.BIO.names[tgt]))
        if got0 != tgt: bad_old[io.BIO.names[got0]] += 1
        # 흐림 후보 8칸
        qx, qy, qz = (x - 2) >> 2, (y - 2) >> 2, (z - 2) >> 2
        cand = [qbiome(out_new, qx + a, qy + b, qz + d) for a in (0, 1) for b in (0, 1) for d in (0, 1)]
        if any(cc != tgt for cc in cand):
            fz_any += 1
            if y < (int(top[bz * 4:bz * 4 + 4, bx * 4:bx * 4 + 4].min()) - 72): fz_deep += 1
            near_cols.update((qx + a, qz + d) for a in (0, 1) for d in (0, 1) for b in (0, 1) if qbiome(out_new, qx + a, qy + b, qz + d) != tgt)
    r.update(판열4x4=len(colmin), 바닥없는4x4열=nocol, 바닥이_판최저보다높은열=floor_mis,
             칠뒤_지표와다른판칸=sum(bad.values()), 다른바이옴=dict(bad), 예=ex,
             옛동작이면_지표와다른판칸=sum(bad_old.values()), 옛동작_다른바이옴=dict(bad_old),
             흐림후보8칸중_다른바이옴섞인판칸=fz_any, 흐림비율=round(fz_any / len(cells), 3), 흐림_지면8칸아래판칸=fz_deep, 흐림_원인4x4열수=len(near_cols))
    res[g] = r
# 3) 손계산 예: 각 틈에서 가장 깊은 4×4 열 1개
hand = []
for g, cells in gap.items():
    colmin = {}
    for x, y, z in cells:
        k = ((x >> 2) << 2, (z >> 2) << 2); colmin[k] = min(colmin.get(k, 999), y)
    k = min((kk for kk in colmin if blk[kk].get('구역') != '틈만'), key=colmin.get, default=min(colmin, key=colmin.get)); c = blk[k]; lg = log[k]
    x, z = k; cx, cz = x >> 4, z >> 4; v, top, cb0 = chunk(cx, cz); bx, bz = (x & 15) >> 2, (z & 15) >> 2
    g4 = top[bz * 4:bz * 4 + 4, bx * 4:bx * 4 + 4] - 64
    col_old = [io.BIO.names[cb0[y4 // 4, ((y4 % 4) << 4) | (bz << 2) | bx]].split(':')[-1] for y4 in range(0, 40)]
    cbn = out_new.get((cx, cz), cb0)
    col_new = [io.BIO.names[cbn[y4 // 4, ((y4 % 4) << 4) | (bz << 2) | bx]].split(':')[-1] for y4 in range(0, 40)]
    def runs(col):
        o = []; s = 0
        for i in range(1, len(col) + 1):
            if i == len(col) or col[i] != col[s]: o.append(f'Y{s * 4 - 64}~{i * 4 - 65}:{col[s]}'); s = i
        return o
    hand.append(dict(틈=g, 칸=[x, z], 청크=[cx, cz], 지면Y_최저최고=[int(g4.min()), int(g4.max())], 판칸최저Y=colmin[k], 목록바닥=c.get('바닥'), 전=c['전'], 후=c['후'], 구역=c.get('구역'),
                     계산=f"y4s=({int(g4.min())}+64-8)//4={lg['y4s']}(Y{lg['y4s_Y']}부터), 바닥색인=({c.get('바닥')}+64)//4={(int(c.get('바닥')) + 64) // 4}, y4b=min→{lg['bottom']}(Y{lg['bottom_Y']}부터)",
                     칠전_세로=runs(col_old)[-6:], 칠뒤_세로=runs(col_new)[-6:]))
res['손계산'] = hand
json.dump(res, open(HERE / 'r1_바이옴분기.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1, default=str)
print(json.dumps({k: v for k, v in res.items() if k != '손계산'}, ensure_ascii=False, default=str)[:4000])
for h in hand: print(json.dumps(h, ensure_ascii=False))
