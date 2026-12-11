"""19-2 이어서: 바람 고원 남쪽 들 '북쪽 가지' 돌벽돌 계단 걷기 설계(정본 읽기만, 12/11 계단 줄 405개 쓴 뒤 다시 판독).
대상: x4600-5500, z1900-2489 에서 Y120 아래(들판) 돌벽돌 계단 = B3 원본 진입로 A 가지의 단차 계단(흙길은 09-2에서 걷힘).
      Y200 위 고원 윗면 계단(바람 마을 건물·마을길 노면)은 대상 아님.
방법은 s2 와 같음: 둘레 8칸(다른 계단 뺌) 지면이 계단 높이 이상인 이웃이 절반 이상이면 둘레 맨 위 지면 블록으로 채움, 아니면 공기 + 드러난 흙을 둘레 지면으로.
지면 높이는 나무(원목·잎)·풀을 빼고 잼. 계단 위가 원목·잎이면 위는 건드리지 않음.
건너뜀: 설치 상자(+6), 고원 밑 A–D 칸(+2), 고원 밑 숲 칸(+1), 검토2보정 칸(+1), 둘레 3칸에 건축 블록(판자·벽돌·울타리 등)이 있으면(건물 일부일 수 있음).
결과: 계단북_칸.json, 계단북_수치.json"""
import sys, json, gzip, collections
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Source')
import numpy as np, b94_lib as L, b31_io as io
from pathlib import Path
HERE = Path(__file__).parent; E16 = HERE.parent
P = [tuple(p[:3]) for p in json.load(open(HERE/'북가지_정본계단.json', encoding='utf8')) if p[1] < 120]
PLANT = lambda n: n in ('short_grass', 'tall_grass', 'fern', 'large_fern', 'leaf_litter', 'bush', 'firefly_bush', 'short_dry_grass', 'tall_dry_grass', 'dead_bush', 'dandelion', 'poppy', 'cornflower', 'oxeye_daisy', 'azure_bluet', 'allium', 'wildflowers', 'pink_petals', 'snow', 'sweet_berry_bush') or n.endswith(('tulip', '_sapling'))
TREE = lambda n: n.endswith(('_leaves', '_log', '_wood')) or n in ('vine', 'moss_carpet', 'pale_moss_carpet', 'pale_hanging_moss')
GROUNDN = ('grass_block', 'dirt', 'coarse_dirt', 'podzol', 'stone', 'andesite', 'gravel', 'sand', 'red_sand', 'terracotta', 'rooted_dirt', 'moss_block', 'mud', 'packed_mud', 'snow_block', 'tuff', 'diorite', 'granite', 'mycelium')
BUILD = ('planks', 'brick', 'fence', 'wall', 'door', 'glass', 'slab', 'lantern', 'torch', 'chest', 'barrel', 'carpet', 'wool', 'trapdoor', 'sign', 'polished', 'chiseled', 'cut_', 'tiles')
# 보호 칸
_, root = io.parse(gzip.decompress((L.AW/'data/bt_place/command_storage.dat').read_bytes()))
boxes = []
for e in root['data'][1]['contents'][1]['s'][1]['log'][1][1]:
    bx = e['box'][1]; b = [io.gint(bx, k) for k in ('x1', 'z1', 'x2', 'z2')]
    boxes.append((min(b[0], b[2])-6, min(b[1], b[3])-6, max(b[0], b[2])+6, max(b[1], b[3])+6))
xs = [p[0] for p in P]; zs = [p[2] for p in P]; XL, XH, ZL, ZH = min(xs)-4, max(xs)+4, min(zs)-4, max(zs)+4
def load_xz(path, pad):
    d = json.load(open(path, encoding='utf8')); c = d['칸'] if isinstance(d, dict) else d; s = set()
    for a in c:
        if XL-pad <= a['x'] <= XH+pad and ZL-pad <= a['z'] <= ZH+pad: s.add((a['x'], a['z']))
    return s
prot = {}
for k in 'ABCD': prot[f'고원밑{k}'] = (load_xz(E16/f'설계시안/고원밑{k}_칸.json', 2), 2)
prot['고원밑숲'] = (load_xz(E16/'숲과빈들/고원밑숲_칸.json', 1), 1)
prot['검토2보정'] = (load_xz(E16/'검토2보정/칸_검토2보정.json', 1), 1)
st = collections.Counter(); cells = []; skipped = []; done = []
groups = [(4780, 4920), (5260, 5420)]
for gx0, gx1 in groups:
    PG = [p for p in P if gx0 <= p[0] <= gx1]
    if not PG: continue
    V, (X0, Z0) = L.read_box(gx0, min(p[2] for p in PG)-4, gx1, max(p[2] for p in PG)+4)
    NM = io.REG.names; K = io.REG.keys
    SOFT = np.array([n in ('air', 'cave_air', 'void_air', 'water') or PLANT(n) or TREE(n) for n in NM])
    GROUND = np.array([n in GROUNDN for n in NM]); BLD = np.array([any(b in n for b in BUILD) and n != 'stone_brick_stairs' for n in NM])
    S = {(x, z): y for x, y, z in PG}
    def top(x, z):
        col = V[:, z-Z0, x-X0]; s = ~SOFT[col]; return int(383-np.argmax(s[::-1]))-64
    for x, y, z in PG:
        why = None
        if any(b[0] <= x <= b[2] and b[1] <= z <= b[3] for b in boxes): why = '설치상자'
        for nm_, (s, pad) in prot.items():
            if why is None and any((x+dx, z+dz) in s for dx in range(-pad, pad+1) for dz in range(-pad, pad+1)): why = nm_
        win = V[y+64-2:y+64+4, z-Z0-3:z-Z0+4, x-X0-3:x-X0+4]
        if why is None and BLD[win].any(): why = '둘레건축블록:'+','.join(sorted({NM[i] for i in np.unique(win) if BLD[i]}))
        if why: skipped.append((x, y, z, why)); st['건너뜀_'+why.split(':')[0]] += 1; continue
        nb = [(x+dx, z+dz) for dx in (-1, 0, 1) for dz in (-1, 0, 1) if (dx or dz) and (x+dx, z+dz) not in S]
        hs = []; tops = []
        for a, b in nb:
            t = top(a, b); hs.append(t); bi = V[t+64, b-Z0, a-X0]
            if GROUND[bi]: tops.append(K[bi])
        fillk = collections.Counter(tops).most_common(1)[0][0] if tops else 'minecraft:grass_block[snowy=false]'
        fillb = fillk.split('[')[0].replace('minecraft:', '')
        cur = K[V[y+64, z-Z0, x-X0]]; below = V[y-1+64, z-Z0, x-X0]; up = V[y+1+64, z-Z0, x-X0]
        if sum(1 for h in hs if h >= y)*2 >= len(hs):
            cells.append(dict(x=x, y=y, z=z, 전=cur, 후=fillk, 왜='계단→지면'))
            if NM[below] == 'grass_block': cells.append(dict(x=x, y=y-1, z=z, 전=K[below], 후='minecraft:dirt', 왜='덮인 잔디→흙'))
            st['채움'] += 1
        else:
            cells.append(dict(x=x, y=y, z=z, 전=cur, 후='minecraft:air', 왜='계단→공기'))
            if NM[below] in ('dirt', 'coarse_dirt') and fillb != NM[below]:
                cells.append(dict(x=x, y=y-1, z=z, 전=K[below], 후=fillk, 왜='드러난 흙→둘레 지면'))
            st['비움'] += 1
            if TREE(NM[up]): st['위가 나무(그대로 둠)'] += 1
        st['채움재질_'+fillb] += 1
        if PLANT(NM[up]):
            cells.append(dict(x=x, y=y+1, z=z, 전=K[up], 후='minecraft:air', 왜='계단 위 풀')); st['위풀걷음'] += 1
        done.append((x, y, z))
    # 자기 검사(이 무리)
    Vn = V.copy()
    for c in cells:
        if gx0 <= c['x'] <= gx1: Vn[c['y']+64, c['z']-Z0, c['x']-X0] = io.REG.idx[c['후']] if c['후'] in io.REG.idx else io.REG.get(c['후'])
    NM = io.REG.names
    SOFTn = np.array([n in ('air', 'cave_air', 'void_air', 'water') or PLANT(n) or TREE(n) for n in NM])
    SOLn = np.array([not (n in ('air', 'cave_air', 'void_air', 'water') or PLANT(n)) for n in NM])
    def topn(x, z):
        col = Vn[:, z-Z0, x-X0]; s = ~SOFTn[col]; return int(383-np.argmax(s[::-1]))-64
    for x, z in {(c['x'], c['z']) for c in cells if gx0 <= c['x'] <= gx1}:
        t = topn(x, z); n4 = [topn(x+dx, z+dz) for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1))]
        if all(h > t for h in n4): st['한칸구덩이'] += 1
        if all(h < t for h in n4): st['한칸혹'] += 1
        for yy in range(t+1, t+4):            # 바로 위 3칸 안에 받침 없는 고체(나무 빼고)
            b = Vn[yy+64, z-Z0, x-X0]
            if SOLn[b] and not TREE(NM[b]) and not SOLn[Vn[yy-1+64, z-Z0, x-X0]]: st['뜬블록'] += 1
    st['남은계단_무리'+str(gx0)] = int(sum(1 for x, y, z in PG if NM[Vn[y+64, z-Z0, x-X0]] == 'stone_brick_stairs'))
st.update(계단=len(P), 걷는계단=len(done), 바꿀칸=len(cells))
for k in ('한칸구덩이', '한칸혹', '뜬블록'): st.setdefault(k, 0)
print(json.dumps(st, ensure_ascii=False)); print('건너뜀', skipped)
json.dump(dict(칸=cells), open(HERE/'계단북_칸.json', 'w', encoding='utf8'), ensure_ascii=False)
json.dump(dict(st, 걷는계단목록=done, 건너뛴계단=skipped), open(HERE/'계단북_수치.json', 'w', encoding='utf8'), ensure_ascii=False)
