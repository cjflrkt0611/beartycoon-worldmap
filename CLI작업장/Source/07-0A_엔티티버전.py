"""07-0A 읽기만: 옮길 상자 안 엔티티 청크 DataVersion과 엔티티 키(형식 차이 확인)."""
import sys, json
from pathlib import Path
from collections import Counter
sys.path.insert(0, str(Path(__file__).parent))
from b70_save import chunks, dim, SAVE
WS = Path(__file__).resolve().parents[1]
BOX = {'마술학원A': ('마술학원', 596, 752, 1088, 1292), '마술학원B': ('마술학원', 434, 595, 1228, 1290), '마술학원C': ('마술학원', 630, 760, 920, 1062), '바람': ('바람', -180, 80, -110, 100)}
out = {}
for tag, (save, a, b, c, d) in BOX.items():
    dv = Counter(); keys = Counter(); ids = Counter()
    for rx in range(a >> 9, (b >> 9)+1):
        for rz in range(c >> 9, (d >> 9)+1):
            f = dim(SAVE[save], 'entities')/f'r.{rx}.{rz}.mca'
            if not f.exists(): continue
            for i, root in chunks(f):
                px, pz = root['Position'][0]*16, root['Position'][1]*16
                if px+15 < a or px > b or pz+15 < c or pz > d: continue
                for e in root.get('Entities', []):
                    dv[root.get('DataVersion')] += 1; ids[e['id']] += 1
                    if e['id'].endswith(('armor_stand', 'item_frame', 'painting')): keys[(e['id'], tuple(sorted(e.keys())))] += 1
    out[tag] = dict(엔티티청크버전=dict(dv), 종류=dict(ids), 장식키=[dict(id=k[0], keys=list(k[1]), n=n) for k, n in keys.items()])
    print(tag, out[tag])
(WS/'QA/07-0A_엔티티버전.json').write_text(json.dumps(out, ensure_ascii=False, indent=1, default=str), encoding='utf8')
