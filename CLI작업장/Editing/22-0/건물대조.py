"""22-0 맵 전체 건축물 검토(읽기만): 설치 기록 179채를 설치 때 쓴 구조물 조각(백업 17-0/설치도구_전)과 칸 단위로 대조.
- 기록 이름(label)으로 설치팩 목록에서 건물을 찾고, 조각을 이어 붙여 4방향 중 상자 크기·일치가 가장 좋은 방향을 고름.
- 건물 칸(공기 아닌 칸)마다 지금 세계 블록: 같음 / 공기(사라짐) / 지형(흙·돌·눈·풀·모래) / 물·용암 / 나무·잎 / 다른 블록.
- 문(아래쪽 칸)마다 앞뒤 칸: 2칸 높이 빈칸 + 밑 받침이 있는지(막힘·허공).
python -I -X utf8 건물대조.py → QA/22-0/건물대조.json"""
import sys, json, gzip, collections
from pathlib import Path
WS = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(WS/'Source'))
import numpy as np, b31_io as io, b94_lib as L, scan151
ST = WS/'백업/17-0/설치도구_전/datapacks/bt_place/data/bt_place/structure'
PACK = json.load(open(WS/'Editing/08-0_설치팩/목록.json', encoding='utf8'))
BYLABEL = collections.defaultdict(list)
for p in PACK: BYLABEL[p['label']].append(p)


def val(v):
    t, x = v
    if isinstance(x, dict): return {k: val(w) for k, w in x.items()}
    if isinstance(x, tuple) and len(x) == 2 and isinstance(x[1], list): return [val((x[0], w)) for w in x[1]]
    if isinstance(x, bytes) and len(x) in (1, 2, 4, 8): return int.from_bytes(x, 'big', signed=True)
    return x


def log_entries():
    name, root = io.parse(gzip.decompress((L.AW/'data/bt_place/command_storage.dat').read_bytes()))
    et, arr = root['data'][1]['contents'][1]['s'][1]['log'][1]
    return [val((et, e)) for e in arr]


def state_str(p):
    nm = p['Name']; pr = p.get('Properties')
    return nm + ('[' + ','.join(f'{k}={v}' for k, v in sorted(pr.items())) + ']' if pr else '')


def load_struct(item):
    cells = {}
    for t in item['tiles']:
        f = ST/(t['t'] + '.nbt')
        if not f.exists(): return None
        _, root = io.parse(gzip.decompress(f.read_bytes()))
        r = val((10, root))
        pal = [state_str(p) for p in r['palette']]
        ox, oy, oz = t['o']
        for b in r['blocks']:
            x, y, z = b['pos']; s = pal[b['state']]
            cells[(x + ox, y + oy, z + oz)] = s
    return cells


TERR = ('dirt', 'stone', 'snow', 'grass_block', 'sand', 'gravel', 'andesite', 'diorite', 'granite', 'tuff', 'deepslate', 'calcite', 'mud', 'clay', 'podzol', 'mycelium', 'terracotta', 'sandstone', 'basalt', 'blackstone', 'netherrack', 'moss_block', 'ice', 'packed_ice', 'coarse_dirt', 'rooted_dirt', 'dirt_path', 'magma_block')
PLANT = ('short_grass', 'tall_grass', 'fern', 'large_fern', 'dandelion', 'poppy', 'bush', 'snow')


def cat(s):
    n = s.split('[')[0].split(':')[-1]
    if n in ('air', 'cave_air'): return '공기'
    if n in ('water', 'lava', 'bubble_column'): return '물·용암'
    if n.endswith(('_leaves', '_log', '_wood')) or n in ('vine', 'mangrove_roots'): return '나무·잎'
    if n in TERR or n in PLANT: return '지형'
    return '다른블록'


def rot(c, k, W, Lz):
    x, y, z = c
    for _ in range(k % 4):
        x, z = Lz - 1 - z, x; W, Lz = Lz, W
    return x, y, z


PASSN = ('air', 'cave_air', 'snow', 'short_grass', 'tall_grass', 'fern', 'carpet', 'pressure_plate', 'rail', 'torch', 'lantern', 'vine', 'button', 'ladder', 'sign', 'banner', 'flower', 'chain', 'iron_chain', 'light')


def passable(s):
    n = s.split('[')[0].split(':')[-1]
    return n in ('air', 'cave_air', 'short_grass', 'tall_grass', 'fern', 'light') or any(n.endswith(t) for t in ('_carpet', '_pressure_plate', 'torch', 'lantern', '_button', 'ladder', '_sign', '_banner', 'rail', 'vine')) or (n == 'snow' and 'layers=1' in s) or n.endswith('_door') or n.endswith('chain') or n in ('dandelion', 'poppy', 'bush')


def main():
    E = log_entries(); out = []
    keys = io.REG.keys
    for i, d in enumerate(E):
        b = d.get('box')
        if not b: continue
        x1, x2, z1, z2, y1, y2 = min(b['x1'], b['x2']), max(b['x1'], b['x2']), min(b['z1'], b['z2']), max(b['z1'], b['z2']), b['y1'], b['y2']
        cands = BYLABEL.get(d.get('label'), [])
        cands = sorted(cands, key=lambda p: p['n'] != d.get('n'))
        rec = dict(기록=i, 이름=d.get('label'), 번호=d.get('n'), 상자=[x1, y1, z1, x2, y2, z2])
        if not cands:
            rec['판정'] = '설치팩에 같은 이름 없음'; out.append(rec); continue
        item = cands[0]; S = load_struct(item)
        if S is None:
            rec['판정'] = '구조물 조각 없음'; out.append(rec); continue
        W, H, Lz = item['W'], item['H'], item['L']
        V, (ox, oz) = L.read_box(x1 - 2, z1 - 2, x2 + 2, z2 + 2)
        T = scan151.tables()
        solid = [(c, s) for c, s in S.items() if not s.endswith(':air') and 'structure_void' not in s]
        best = None
        for k in range(4):
            w2, l2 = (W, Lz) if k % 2 == 0 else (Lz, W)
            if (w2, l2) != (x2 - x1 + 1, z2 - z1 + 1):
                continue
            for dy in (0, -1, 1, item.get('bot', 0), -item.get('bot', 0)):
                same = 0
                for c, s in solid[::7]:
                    x, y, z = rot(c, k, W, Lz); wx, wy, wz = x1 + x, y1 + y + dy, z1 + z
                    if not (-64 <= wy < 320): continue
                    if keys[V[wy + 64, wz - oz, wx - ox]].split('[')[0] == s.split('[')[0]: same += 1
                if best is None or same > best[0]: best = (same, k, dy)
        if best is None:
            rec['판정'] = f'상자 크기 다름(구조물 {W}×{Lz}, 상자 {x2-x1+1}×{z2-z1+1})'; out.append(rec); continue
        _, k, dy = best
        C = collections.Counter(); ex = collections.defaultdict(list); doors = []
        for c, s in solid:
            x, y, z = rot(c, k, W, Lz); wx, wy, wz = x1 + x, y1 + y + dy, z1 + z
            if not (-64 <= wy < 320): continue
            w = keys[V[wy + 64, wz - oz, wx - ox]]
            if w.split('[')[0] == s.split('[')[0]:
                C['같음'] += 1
                if s.split('[')[0].endswith('_door') and 'half=lower' in s: doors.append((wx, wy, wz, w))
            else:
                g = cat(w); C[g] += 1
                if len(ex[g]) < 4: ex[g].append([wx, wy, wz, s.split(':')[-1], w.split(':')[-1]])
        # 문 앞뒤
        bad_doors = []
        for (wx, wy, wz, w) in doors:
            f = dict(kv.split('=') for kv in w.split('[')[1][:-1].split(',')).get('facing', 'north')
            dx, dz = {'north': (0, -1), 'south': (0, 1), 'east': (1, 0), 'west': (-1, 0)}[f]
            sides = []
            for sgn in (1, -1):
                px, pz = wx + dx * sgn, wz + dz * sgn
                if not (x1 - 2 <= px <= x2 + 2 and z1 - 2 <= pz <= z2 + 2): sides.append('상자밖'); continue
                a = keys[V[wy + 64, pz - oz, px - ox]]; bb = keys[V[wy + 65, pz - oz, px - ox]]; under = keys[V[wy + 63, pz - oz, px - ox]]
                if not (passable(a) and passable(bb)): sides.append('막힘:' + a.split(':')[-1].split('[')[0] + '/' + bb.split(':')[-1].split('[')[0])
                elif passable(under) and passable(keys[V[wy + 62, pz - oz, px - ox]]): sides.append('허공(2칸↑ 낭떠러지)')
                else: sides.append('좋음')
            if any(s_ != '좋음' and s_ != '상자밖' for s_ in sides): bad_doors.append([wx, wy, wz, f, sides])
        n = sum(C.values())
        rec.update(방향=k, 높이보정=dy, 건물칸=n, 같음=C['같음'], 일치율=round(C['같음'] / max(n, 1), 4),
                   다름={g: C[g] for g in ('공기', '지형', '물·용암', '나무·잎', '다른블록') if C[g]}, 예=dict(ex), 문=len(doors), 문문제=bad_doors)
        out.append(rec)
        print(i, d.get('label'), f"{rec['일치율']:.3f}", rec['다름'], '문', len(doors), '문문제', len(bad_doors), flush=True)
    (WS/'QA/22-0').mkdir(parents=True, exist_ok=True)
    json.dump(out, open(WS/'QA/22-0/건물대조.json', 'w', encoding='utf8'), ensure_ascii=False, indent=0)


if __name__ == '__main__':
    main()
