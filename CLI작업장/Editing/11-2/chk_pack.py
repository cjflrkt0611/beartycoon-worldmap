r"""11-2 새 설치팩 구조물 조각 ↔ 설계도 폴더 대조(블록 종류별 개수, 공기 제외).
대상: 설계도 폴더 bt_*.schem 전부(레아루카리아·수도원 자작3차 제외 아님 — 조각 있으면 다 비교).
python -I -X utf8 chk_pack.py
"""
import gzip, json, os, re, sys
from collections import Counter
from pathlib import Path
ROOT = r'C:\Users\처리\Desktop\베어타이쿤 월드맵'
sys.path.insert(0, os.path.join(ROOT, 'CLI작업장', 'Source'))
sys.path.insert(0, os.path.join(ROOT, 'review', 'claude', '07-1_경유구조물'))
import b31_io as nbt  # noqa: E402
from schemlib import read_schem  # noqa: E402
WS = Path(ROOT) / 'CLI작업장'
SCH = Path(os.path.expandvars(r'%APPDATA%\.minecraft\shader-instance-26.2\config\worldedit\schematics'))
STR = WS / 'Editing/08-0_설치팩/bt_place/data/bt_place/structure'
LOG = WS / 'Editing/11-2/설치팩_생성.log'
idx = {}
for line in open(LOG, encoding='utf-8'):
    m = re.search(r'\] (b\d{3}) (\S+) ', line)
    if m:
        idx[m.group(2)] = m.group(1)
TWO = {f.name[:-6] for f in (WS / 'Editing/09-3d/schem').glob('*.schem')}


def tiles_count(b):
    c = Counter()
    for f in sorted(STR.glob(f'{b}_t*.nbt')):
        _, r = nbt.parse(gzip.decompress(f.read_bytes()))
        pal = [p['Name'][1].split(':', 1)[1] for p in r['palette'][1][1]]
        for e in r['blocks'][1][1]:
            nm = pal[nbt.unpack_int(e['state']) if hasattr(nbt, 'unpack_int') else int.from_bytes(e['state'][1], 'big', signed=True)]
            if nm not in ('air', 'cave_air', 'void_air', 'structure_void'):
                c[nm] += 1
    return c


rep = {'설치팩_건물': len(idx), '대조': {}, '다름': [], '조각없음': []}
for f in sorted(SCH.glob('bt_*.schem')):
    stem = f.name[:-6]
    if stem not in idx:
        rep['조각없음'].append(stem); continue
    if stem not in TWO and len(sys.argv) < 2:
        pass
    s = Counter(v.split('[')[0].split('{')[0] for v in read_schem(f).values())
    s = Counter({k: n for k, n in s.items() if k not in ('air', 'cave_air', 'void_air', 'structure_void')})
    t = tiles_count(idx[stem])
    ok = s == t
    d = {k: (s.get(k, 0), t.get(k, 0)) for k in set(s) | set(t) if s.get(k, 0) != t.get(k, 0)}
    rep['대조'][stem] = dict(같음=ok, 설계도블록=sum(s.values()), 조각블록=sum(t.values()), lever=(s.get('lever', 0), t.get('lever', 0)),
                           차이=dict(list(d.items())[:8]))
    if not ok:
        rep['다름'].append(stem)
    print(stem, '같음' if ok else f'다름 {dict(list(d.items())[:4])}', flush=True)
rep['2배15_레버'] = {k: rep['대조'][k]['lever'] for k in sorted(TWO) if k in rep['대조']}
out = WS / 'QA/11-2/설치팩_설계도대조.json'
out.parent.mkdir(parents=True, exist_ok=True)
json.dump(rep, open(out, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('대조', len(rep['대조']), '다름', len(rep['다름']), rep['다름'][:10], '조각없음', rep['조각없음'])
print('2배 레버', rep['2배15_레버'])
