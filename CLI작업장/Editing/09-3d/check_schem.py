"""09-4c: 2배 설계도 15종 검사(읽기만) + 세계의 거석 고리·폐허 아치 문 = 설계도 대조 + 1배·2배 등각 그림.
실행: python -I -X utf8 check_schem.py [schem|world|render|all]"""
import sys, os, gzip, json, struct
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
WS = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(WS/'Source'))
import b31_io as io, b94_lib as L, b94_render as BR
import importlib.util
spec = importlib.util.spec_from_file_location('k2', WS/'Source/09-4_경유2배.py'); K2 = importlib.util.module_from_spec(spec); _a = sys.argv; sys.argv = ['x', 'plan']; spec.loader.exec_module(K2); sys.argv = _a
SCH = WS/'Editing/09-3d/schem'; BK = WS/'백업/09-4/설계도_1배'
QA = WS/'QA/09-3d'; QA.mkdir(parents=True, exist_ok=True)
PV = WS/'Preview/09-3d'; PV.mkdir(parents=True, exist_ok=True)
MODE = sys.argv[1] if len(sys.argv) > 1 else 'all'
STEMS = K2.KEEP2X
AIRS = ('air', 'cave_air', 'void_air', 'structure_void')

def loadp(p):
    name, r = io.parse(gzip.decompress(Path(p).read_bytes()))
    W, H, Ln = io.gint(r, 'Width'), io.gint(r, 'Height'), io.gint(r, 'Length')
    pal = {io.gint(r['Palette'][1], k): k for k in r['Palette'][1]}
    keys = [pal[i] for i in range(max(pal)+1)]
    V = K2.varints(r['BlockData'][1])[:W*H*Ln].reshape(H, Ln, W)
    return r, np.array(keys, object)[V], (W, H, Ln)

D6 = {'down': (-1, 0, 0), 'up': (1, 0, 0), 'north': (0, -1, 0), 'south': (0, 1, 0), 'west': (0, 0, -1), 'east': (0, 0, 1)}
OPP = {'north': 'south', 'south': 'north', 'east': 'west', 'west': 'east'}

def check(O, ay=0):
    """ay = 발 높이(설계도 -Offset.y). 그 아래 빈칸은 놓을 때 세계 땅이 남으므로 받침으로 본다."""
    H, Ln, W = O.shape
    nm = np.vectorize(lambda k: K2.short(K2.parse_key(k)[0]), otypes=[object])(O)
    empty = np.isin(nm, AIRS).copy()
    empty[:ay] = False
    def emp(y, z, x):
        if y < 0: return False                       # 설계도 맨 아래 밑 = 땅
        if not (0 <= y < H and 0 <= z < Ln and 0 <= x < W): return True
        return bool(empty[y, z, x])
    res = {k: [] for k in ('뜬블록', '덩굴', '사다리', '등불_매달림', '등불_바닥', '양초', '화분', '이끼카펫')}
    for y, z, x in zip(*np.nonzero(~empty)):
        if y < ay and nm[y, z, x] in AIRS: continue
        s = nm[y, z, x]; n, p = K2.parse_key(O[y, z, x]); c = [int(x), int(y), int(z)]
        nb = lambda d: emp(y + D6[d][0], z + D6[d][1], x + D6[d][2])
        if s.endswith(('_slab', '_stairs')) or not (K2.THIN(s) or K2.SINGLE(s) or K2.CARPET(s) or s in ('vine', 'ladder', 'water', 'lantern', 'soul_lantern', 'iron_chain', 'chain')
                                                      or s.endswith(('_trapdoor', '_door', '_sign', '_banner', 'torch', '_fence_gate'))):
            if all(nb(d) for d in D6): res['뜬블록'].append(c + [s])
        if s == 'vine':
            faces = [f for f in ('north', 'south', 'east', 'west', 'up') if p.get(f) == 'true']
            bad = [f for f in faces if nb(f)]
            if not faces or bad: res['덩굴'].append(c + [','.join(bad) or '면없음'])
        elif s == 'ladder':
            if nb(OPP[p.get('facing', 'north')]): res['사다리'].append(c + [p.get('facing')])
        elif s in ('lantern', 'soul_lantern'):
            if p.get('hanging') == 'true':
                if nb('up'): res['등불_매달림'].append(c)
            elif nb('down'): res['등불_바닥'].append(c)
        elif s == 'candle' or s.endswith('_candle'):
            if nb('down'): res['양초'].append(c)
        elif s == 'flower_pot' or s.startswith('potted_'):
            if nb('down'): res['화분'].append(c)
        elif s == 'moss_carpet':
            if nb('down'): res['이끼카펫'].append(c)
    # 덤: 땅(설계도 맨 아래 층 + 발 높이 아래)과 6방향으로 이어지지 않은 덩어리
    lab, nlab = nd.label(~empty)
    ground = set(np.unique(lab[:max(ay, 1)])) - {0}
    groups = []
    for i in range(1, nlab + 1):
        if i in ground: continue
        zz = np.nonzero(lab == i); kinds = {}
        for t in nm[zz].tolist(): kinds[t] = kinds.get(t, 0) + 1
        groups.append(dict(칸=int(len(zz[0])), 예=[int(zz[2][0]), int(zz[0][0]), int(zz[1][0])], 종류=kinds,
                           상자=[int(zz[2].min()), int(zz[0].min()), int(zz[1].min()), int(zz[2].max()), int(zz[0].max()), int(zz[1].max())]))
    return res, groups

def schem():
    out = {}
    for stem in STEMS:
        r2, O2, s2 = loadp(SCH/f'{stem}.schem'); r1, O1, s1 = loadp(BK/f'{stem}.schem')
        ay2 = -struct.unpack('>3i', r2['Offset'][1])[1]; ay1 = -struct.unpack('>3i', r1['Offset'][1])[1]
        res, groups = check(O2, ay2); res1, groups1 = check(O1, ay1)
        out[stem] = dict(발높이1배=ay1, 발높이2배=ay2, 일배_수={k: len(v) for k, v in res1.items() if v}, 일배_떨어진덩어리=len(groups1), 크기1배=s1, 크기2배=s2, 비=[round(b/a, 3) for a, b in zip(s1, s2)], 두배맞음=all(b == 2*a for a, b in zip(s1, s2)),
                         수={k: len(v) for k, v in res.items()}, 좌표=res, 떨어진덩어리=groups)
        print(stem, s1, s2, 'ay', ay1, ay2, {k: v for k, v in out[stem]['수'].items() if v}, '떨어진덩어리', len(groups), [(g['칸'], g['예'], g['종류']) for g in groups], '| 1배', out[stem]['일배_수'], len(groups1))
    json.dump(out, open(QA/'설계도검사.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)

def rot(x, z, R): return [(x, z), (-z, x), (-x, -z), (z, -x)][R % 4]
def T(x, z, R, m): return rot(-x if m else x, z, R)
def world():
    F = L.AW/'data/bt_place/command_storage.dat'
    _, root = io.parse(gzip.decompress(F.read_bytes()))
    LOG = root['data'][1]['contents'][1]['s'][1]['log'][1][1]
    gi = io.gint; out = {}
    for idx, stem in {13: 'bt_way2_w13_stone_circle', 19: 'bt_way2_w9_ruin_arch'}.items():
        e = LOG[idx]
        A = (gi(e, 'x'), gi(e, 'y'), gi(e, 'z')); R = gi(e, 'r') % 4; m = gi(e, 'm')
        bx = {k: gi(e['box'][1], k) for k in ('x1', 'y1', 'z1', 'x2', 'y2', 'z2')}
        rr, O, (W2, H2, L2) = loadp(SCH/f'{stem}.schem')
        off = struct.unpack('>3i', rr['Offset'][1]); ax, ay, az = -off[0], -off[1], L2 - 1
        V, (X0, Z0) = L.read_box(bx['x1'] - 2, bx['z1'] - 2, bx['x2'] + 2, bx['z2'] + 2)
        diff = []; sdiff = []; n = 0; kinds = {}; skinds = {}
        for ly in range(H2):
            for lz in range(L2):
                for lx in range(W2):
                    k = O[ly, lz, lx]; wn0, wp = K2.parse_key(k); wn = K2.short(wn0)
                    if ly < ay and wn in AIRS: continue
                    dx, dz = T(lx - ax, lz - az, R, m)
                    x, y, z = A[0] + dx, A[1] + ly - ay, A[2] + dz
                    gid = int(V[y + 64, z - Z0, x - X0]); gk = io.REG.keys[gid]; gn = io.REG.names[gid]
                    n += 1
                    if wn in AIRS and gn in AIRS: continue
                    if wn != gn:
                        diff.append([x, y, z, K2.short(k), K2.short(gk)]); kk = f'{wn} → {gn}'; kinds[kk] = kinds.get(kk, 0) + 1
                    elif io.REG.get(wn0, **wp) != gid:
                        sdiff.append([x, y, z, K2.short(k), K2.short(gk)]); skinds[wn] = skinds.get(wn, 0) + 1
        srt = lambda d: dict(sorted(d.items(), key=lambda t: -t[1]))
        out[stem] = dict(기록=idx, 기준=A, 돌림=R, 뒤집기=m, 상자=bx, 대조칸=n, 블록다른칸=len(diff), 블록다른종류=srt(kinds), 블록다른좌표=diff,
                         상태만다른칸=len(sdiff), 상태만다른종류=srt(skinds), 상태만다른예=sdiff[:60])
        print(stem, '대조', n, '블록다름', len(diff), list(srt(kinds).items())[:12], '상태만다름', len(sdiff), srt(skinds))
    json.dump(out, open(QA/'두건물_대조.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)

def render():
    from PIL import Image, ImageDraw
    for stem in STEMS:
        _, O1, s1 = loadp(BK/f'{stem}.schem'); _, O2, s2 = loadp(SCH/f'{stem}.schem')
        a, b = BR.render_iso(O1, 6), BR.render_iso(O2, 3)
        cv = Image.new('RGB', (a.width + b.width + 20, max(a.height, b.height) + 24), (255, 255, 255)); cv.paste(a, (0, 24)); cv.paste(b, (a.width + 20, 24))
        ImageDraw.Draw(cv).text((4, 4), f'{stem}  1x {s1[0]}x{s1[2]}x{s1[1]} (left, scale 6)  ->  2x {s2[0]}x{s2[2]}x{s2[1]} (right, scale 3)', fill=(0, 0, 0))
        cv.save(PV/f'{stem}.png'); print('그림', stem)

def mark():
    """걸린 칸(붙을 곳 없음 + 떨어진 덩어리)을 빨간 블록으로 칠한 2배 그림, 두 방향"""
    from PIL import Image, ImageDraw
    d = json.load(open(QA/'설계도검사.json', encoding='utf8'))
    for stem, e in d.items():
        cells = [c[:3] for k, v in e['좌표'].items() for c in v]
        _, O, s2 = loadp(SCH/f'{stem}.schem')
        lab_cells = []
        if e['떨어진덩어리']:
            res, groups = check(O, e['발높이2배'])
            nm = np.vectorize(lambda k: K2.short(K2.parse_key(k)[0]), otypes=[object])(O)
            empty = np.isin(nm, AIRS).copy(); empty[:e['발높이2배']] = False
            lab, _ = nd.label(~empty); g0 = set(np.unique(lab[:max(e['발높이2배'], 1)])) - {0}
            bad = (lab > 0) & ~np.isin(lab, list(g0))
            lab_cells = [[int(x), int(y), int(z)] for y, z, x in zip(*np.nonzero(bad))]
        if not cells and not lab_cells: continue
        M = O.copy()
        for x, y, z in cells + lab_cells: M[y, z, x] = 'minecraft:redstone_block'
        a, b = BR.render_iso(M, 4, 0), BR.render_iso(M, 4, 2)
        cv = Image.new('RGB', (a.width + b.width + 20, max(a.height, b.height) + 24), (255, 255, 255)); cv.paste(a, (0, 24)); cv.paste(b, (a.width + 20, 24))
        ImageDraw.Draw(cv).text((4, 4), f'{stem} 2x  red = unsupported/detached ({len(cells)} + {len(lab_cells)} cells)  left: from SE, right: from NW', fill=(0, 0, 0))
        cv.save(PV/f'결함_{stem}.png'); print('결함그림', stem, len(cells), len(lab_cells))

if MODE == 'mark': mark()
if MODE in ('schem', 'all'): schem()
if MODE in ('world', 'all'): world()
if MODE in ('render', 'all'): render()
