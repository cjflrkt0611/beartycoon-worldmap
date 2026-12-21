"""22-3 검토 3(읽기만): 도적 캠프 깃발 칸의 블록 색과 무늬 색, 창고 159 양털 두 색 비교."""
import sys, json, collections
from pathlib import Path
WS = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장')
sys.path.insert(0, str(WS / 'Source'))
import b31_io as io, b94_lib as L
sys.path.insert(0, str(WS / 'Editing/22-0'))
import 건물대조 as G
D = json.load(open(WS / 'Editing/22-3/건물칸.json', encoding='utf8'))
V = json.load(open(WS / 'QA/22-3/변형.json', encoding='utf8'))
NEW = {(e['x'], e['y'], e['z']): e['후'] for e in V}
for k in ('61', '62', '156', '60', '63', '157', '158', '64', '161'):
    for x, y, z, s in D[k]['칸']:
        if 'banner' not in s: continue
        raw = (L.AR / f'r.{x >> 9}.{z >> 9}.mca').read_bytes(); i = ((z & 511) >> 4) * 32 + ((x & 511) >> 4)
        be = [b for b in io.parse(io.payload(raw, i))[1]['block_entities'][1][1] if (io.gint(b, 'x'), io.gint(b, 'y'), io.gint(b, 'z')) == (x, y, z)]
        pat = G.val((10, be[0])).get('patterns') if be else None
        print(k, D[k]['이름'], (x, y, z), NEW.get((x, y, z), s).split('[')[0], '무늬', pat)
# 159 원래 양털 배치: 검정 칸 자리
for k in ('56', '159', '66'):
    c = collections.Counter()
    for x, y, z, s in D[k]['칸']:
        if 'wool' in s: c[(s.split(':')[-1], NEW.get((x, y, z), s).split(':')[-1])] += 1
    print(k, dict(c))
