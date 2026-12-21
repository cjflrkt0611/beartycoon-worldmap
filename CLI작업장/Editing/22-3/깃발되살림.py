"""22-3: 색을 바꾼 깃발 칸의 블록 엔티티(무늬)를 쓰기 전 백업에서 그대로 되살림. python -I -X utf8 깃발되살림.py write|plan"""
import sys, json, collections
from pathlib import Path
WS = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(WS/'Source'))
import b31_io as io, b94_lib as L
B = WS/'백업/15-1/22-3_반복_전/region'; mode = sys.argv[1]
cells = [e for e in json.load(open(WS/'QA/22-3/변형.json', encoding='utf8')) if 'banner' in e['전']]
by = collections.defaultdict(list)
for e in cells: by[(e['x'] >> 9, e['z'] >> 9)].append(e)
done = 0
for (rx, rz), es in by.items():
    fn = f'r.{rx}.{rz}.mca'; raw = (L.AR/fn).read_bytes(); braw = (B/fn).read_bytes(); patches = {}
    for e in es:
        i = ((e['z'] & 511) >> 4) * 32 + ((e['x'] & 511) >> 4)
        pos = (e['x'], e['y'], e['z'])
        old = [b for b in io.parse(io.payload(braw, i))[1]['block_entities'][1][1] if (io.gint(b, 'x'), io.gint(b, 'y'), io.gint(b, 'z')) == pos]
        if len(old) != 1: print(fn, pos, "백업에도 블록 엔티티 없음 → 그대로"); continue
        name, root = (patches[i] if i in patches else io.parse(io.payload(raw, i)))
        et, arr = root['block_entities'][1] if 'block_entities' in root else (10, [])
        arr = [b for b in arr if (io.gint(b, 'x'), io.gint(b, 'y'), io.gint(b, 'z')) != pos] + old
        root['block_entities'] = (9, (10, arr)); patches[i] = (name, root); done += 1
        print(fn, pos, e['후'].split('[')[0], '무늬', 'patterns' in old[0] or 'components' in old[0])
    if mode == 'write': io.write_region(L.AR/fn, raw, {i: io.serialize(n, r) for i, (n, r) in patches.items()})
print('되살린 깃발', done, mode)
