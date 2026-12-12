"""던전 1·2호 새 자리 칸(세계 쓰기 없음): 입구(b1 A안) → 본체 얹기(칸 json 후 + 옛 자리에서 읽은 지하) → 다듬기 → 전/후 목록.
python -I -X utf8 c1_칸.py → 옮김1_칸.json, 옮김2_칸.json, 옮김_V.npz(그림·검사용)"""
import json, collections
from b1_입구안 import *
HERE = Path(__file__).resolve().parent
NAT_ = set(NAT)|{'deepslate', 'tuff', 'granite', 'diorite', 'clay', 'calcite', 'bedrock'}; AIRS = ('air', 'cave_air', 'void_air')
FULL = L.io.REG if hasattr(L, 'io') else None
import b31_io as io
def sid(i): return io.REG.keys[i]
def bid(s): return ps(s)
def body1():
    C = {(c['x'], c['y'], c['z']): c['후'] for c in json.load(open(E0/'소재다시/영묘던전_칸.json', encoding='utf8'))['칸']}; V, o = box(L.AR, 2100, 2680, 2212, 2764); n2 = 0; extra = []
    for y in range(58, 72):
        for z in range(2714, 2731):
            for x in range(2131, 2196):
                if (x, y, z) in C: continue
                if y >= 68 and not (2719 <= z <= 2725 and x <= 2142): continue
                i = V[y+64, z-o[1], x-o[0]]; nm = N[i]
                if nm in NAT_ and not (y < 70 and 2719 <= z <= 2725 and False): continue
                s = sid(i); C[(x, y, z)] = 'minecraft:cave_air' if nm in AIRS and y < 71 else s; n2 += 1
                if nm in ('chest', 'skeleton_skull', 'lantern', 'soul_lantern', 'spawner'): extra.append((x, y, z, s))
    print('1호 본체', len(C), '옛 지하에서 더한', n2, extra); return C
def body2(): return {(c['x'], c['y'], c['z']): c['후'] for c in json.load(open(E0/'던전2/던전2_칸.json', encoding='utf8'))['칸'] if c['z'] <= 3146 and c['후'] != 'minecraft:air'}
def solid(n): return n not in AIRS and n not in PLANT and not n.endswith(('carpet', '_button', 'torch', 'sign', 'lever', 'ladder', 'wire', 'candle', 'repeater', 'comparator', 'cobweb'))
FALL = ('sand', 'gravel', 'red_sand')
def run(no, kind, T, B):
    w, D, gate = mk(kind, 'A', T, pad=120); dx, dy, dz = D; print(no, 'D', D, '문', gate); ent = w.V.copy()
    if no == 2:                                         # 계단 어귀: 첫 단도 계단, 안쪽 위 막음(높이 3칸 굴)
        cx, z0, ys = 4742+dx, 3146+dz, 63+dy; G = gate[1]
        for x in range(cx-1, cx+2): w.put(x, ys, z0, 'sandstone_stairs[facing=south]')
        for k in (1, 2):
            for x in range(cx-2, cx+3):
                for y in range(ys-k+4, G+1): w.put(x, y, z0-k, w.mix(*SS))
        w.put(cx-3, ys+1, z0, 'cut_sandstone')
    if no == 1:                                         # 문간 등불, 봉분 옆면에 드러난 흙 → 돌
        cx, cz, y0 = 2141+dx, 2723+dz, 71+dy
        for x, z in ((cx-9, cz-4), (cx-9, cz+4), (cx-2, cz-4), (cx-2, cz+4)): w.put(x, y0+6, z, 'lantern[hanging=true]')
        nd_ = 0; DI = ps(M+'dirt')
        for y, z, x in np.argwhere((w.V == DI) & (w.V0 != DI)):
            if any(N[w.V[y, z+c, x+a]] in AIRS or N[w.V[y, z+c, x+a]] in PLANT for a, c in ((1,0),(-1,0),(0,1),(0,-1))): w.V[y, z, x] = ps(M+w.mix('mossy_stone_bricks', 'mossy_cobblestone', 'stone_bricks')); nd_ += 1
        print('드러난 흙 → 돌', nd_)
    P = {(x+dx, y+dy, z+dz): s for (x, y, z), s in B.items()}
    cache = {}
    for (x, y, z), s in P.items():
        if s not in cache: cache[s] = ps(s)
        w.V[y+64, z-w.o[1], x-w.o[0]] = cache[s]
    if no == 2:
        for k in (1, 2):
            for x in range(cx-1, cx+2):
                for y in range(ys-k+1, ys-k+4): w.put(x, y, z0-k, 'cave_air')
    fix = collections.Counter()
    for (x, y, z), s in P.items():                      # 본체 빈칸 위·옆 자연물: 떨어지는 것 → 단단한 것
        for a, b, c in ((1,0,0),(-1,0,0),(0,0,1),(0,0,-1),(0,1,0),(0,-1,0)):
            q = (x+a, y+b, z+c)
            if q in P: continue
            n = w.at(*q)
            if n in FALL and not solid(s.split('[')[0].replace('minecraft:', '')): w.put(*q, 'smooth_sandstone' if n == 'sand' else 'stone'); fix[n, '빈칸 이웃'] += 1
            elif n in FALL and b == 1: pass
    # 떨어질 모래·자갈(바뀐 칸 둘레만), 뜬 풀
    V = w.V; names = np.array([solid(n) for n in N]+[True]*4000)
    for _ in range(6):
        ch = np.argwhere(V != w.V0); k = 0
        for y, z, x in ch:
            for yy in (y, y+1):
                n = N[V[yy, z, x]]
                if (x+w.o[0], yy-64, z+w.o[1]) in P: continue
                bn = N[V[yy-1, z, x]]
                if n in FALL and (bn in AIRS or bn in PLANT): V[yy, z, x] = ps('minecraft:sandstone' if n == 'sand' else 'minecraft:stone'); fix['떨어질', n] += 1; k += 1
                elif n in PLANT and (bn in AIRS or bn in PLANT and not n.startswith(('tall', 'large'))) : V[yy, z, x] = ps('minecraft:air'); fix['뜬 풀'] += 1; k += 1
                elif n in PLANT and bn not in ('grass_block', 'dirt', 'coarse_dirt', 'sand', 'podzol', 'moss_block', 'red_sand') and not n.endswith('carpet') and bn not in PLANT: V[yy, z, x] = ps('minecraft:air'); fix['딴 땅 풀'] += 1; k += 1
        if not k: break
    cells = []
    for y, z, x in np.argwhere(V != w.V0): cells.append({'x': int(x+w.o[0]), 'y': int(y-64), 'z': int(z+w.o[1]), '전': sid(w.V0[y, z, x]), '후': sid(V[y, z, x])})
    was = collections.Counter(c['전'].split('[')[0].replace('minecraft:', '') for c in cells); print('칸', len(cells), '다듬음', dict(fix)); print('전 이름', was.most_common(14))
    xs = [c['x'] for c in cells]; ys_ = [c['y'] for c in cells]; zs = [c['z'] for c in cells]; print('범위', min(xs), max(xs), min(ys_), max(ys_), min(zs), max(zs), '자작', sum('birch' in c['후'] for c in cells))
    json.dump({'옮김': D, '문앞': [int(v) for v in gate], '칸': cells}, open(HERE/f'옮김{no}_칸.json', 'w', encoding='utf8'), ensure_ascii=False)
    return w, D, gate, P
if __name__ == '__main__':
    R = {}
    for no, kind, T, B in ((1, 'king', (1520, -224), body1()), (2, 'mach', (-304, 544), body2())):
        w, D, g, P = run(no, kind, T, B); R.update({f'V{no}': w.V, f'P{no}': w.V0, f'o{no}': np.array(w.o), f'D{no}': np.array(D), f'g{no}': np.array(g)})
    R['N'] = np.array([sid(i) for i in range(len(io.REG.keys))]); np.savez_compressed(HERE/'옮김_V.npz', **R)
