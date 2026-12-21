"""22-0 맵 전체(읽기만): 모든 문(아래 칸)의 앞뒤 2칸 높이 통행, 모든 사다리의 뒤 받침. 청크 안에서만 보고 청크 경계에 걸린 것은 따로 셈.
python -I -X utf8 문사다리.py → QA/22-0/문사다리.json"""
import sys, json, collections
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
WS = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(WS/'Source'))
import numpy as np, b31_io as io, b94_lib as L

D4 = {'north': (0, -1), 'south': (0, 1), 'east': (1, 0), 'west': (-1, 0)}


def passable(k):
    n = k.split('[')[0].split(':')[-1]
    return (n in ('air', 'cave_air', 'short_grass', 'tall_grass', 'fern', 'light', 'dandelion', 'poppy', 'bush', 'water') or
            any(n.endswith(t) for t in ('_carpet', '_pressure_plate', 'torch', 'lantern', '_button', 'ladder', '_sign', '_banner', 'rail', 'vine', '_door', 'chain'))
            or (n == 'snow' and 'layers=1]' in k) or n.endswith('_flower') or n.startswith('potted') is False and n in ('azure_bluet', 'cornflower', 'oxeye_daisy', 'allium'))


def support(k):
    n = k.split('[')[0].split(':')[-1]
    if passable(k) or n.endswith(('_slab', '_stairs', '_fence', '_wall', '_pane', '_trapdoor', 'leaves')) and 'type=double' not in k:
        return n.endswith('leaves') or ('type=double' in k)
    return True


def one(fn):
    raw = fn.read_bytes(); rx, rz = map(int, fn.name.split('.')[1:3])
    res = dict(문=0, 문막힘=[], 문허공=[], 사다리=0, 사다리받침없음=[], 경계=0)
    for i in range(1024):
        pl = io.payload(raw, i)
        if pl is None: continue
        if b'_door' not in pl and b'ladder' not in pl: continue
        _, root = io.parse(pl)
        v = io.chunk_volume(root); keys = io.REG.keys
        K = np.array([('_door' in k and 'half=lower' in k) or k.startswith('minecraft:ladder') for k in keys])
        cx, cz = (rx * 32 + i % 32) * 16, (rz * 32 + i // 32) * 16
        for y, z, x in np.argwhere(K[v]):
            k = keys[v[y, z, x]]; f = k.split('facing=')[1].split(',')[0].rstrip(']')
            dx, dz = D4[f]; wx, wy, wz = int(cx + x), int(y - 64), int(cz + z)
            if 'ladder' in k:
                res['사다리'] += 1
                bx, bz = x - dx, z - dz
                if not (0 <= bx < 16 and 0 <= bz < 16): res['경계'] += 1; continue
                if not support(keys[v[y, bz, bx]]): res['사다리받침없음'].append([wx, wy, wz, keys[v[y, bz, bx]].split(':')[-1][:30]])
                continue
            res['문'] += 1
            for sgn in (1, -1):
                px, pz = x + dx * sgn, z + dz * sgn
                if not (0 <= px < 16 and 0 <= pz < 16): res['경계'] += 1; continue
                a, b_, u, u2 = (keys[v[y, pz, px]], keys[v[y + 1, pz, px]], keys[v[y - 1, pz, px]], keys[v[y - 2, pz, px]])
                if not (passable(a) and passable(b_)):
                    res['문막힘'].append([wx, wy, wz, f, 'ab'[sgn < 0], a.split(':')[-1].split('[')[0], b_.split(':')[-1].split('[')[0]])
                elif passable(u) and passable(u2) and 'ladder' not in u and 'water' not in u:
                    res['문허공'].append([wx, wy, wz, f, 'ab'[sgn < 0]])
    return res


if __name__ == '__main__':
    fns = sorted(Path(L.AR).glob('r.*.mca'))
    tot = collections.defaultdict(list); cnt = collections.Counter()
    with ProcessPoolExecutor(8) as ex:
        for r in ex.map(one, fns):
            for k, v in r.items():
                if isinstance(v, list): tot[k] += v
                else: cnt[k] += v
    out = dict(cnt, **{k: v for k, v in tot.items()})
    json.dump(out, open(WS/'QA/22-0/문사다리.json', 'w', encoding='utf8'), ensure_ascii=False, indent=0)
    print(dict(cnt), {k: len(v) for k, v in tot.items()})
