"""09-4c: 세계 데이터팩 구조물 nbt 를 풀어서 비교(gzip 머리 시각 차이 무시) + 세계 nbt 블록 수 = 지금 2배 설계도 블록 수. 읽기만.
실행: python -I -X utf8 dpcheck2.py"""
import gzip, json, os, sys, collections
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE)); sys.argv = [sys.argv[0], 'none']
import check_schem as C
io = C.io
OUT = HERE/'설치팩_출력/bt_place/data/bt_place/structure'
W = Path(os.path.expandvars(r'%APPDATA%\.minecraft\saves\BearTycoon_W07_건축배치\datapacks\bt_place\data\bt_place\structure'))
d = json.load(open(C.QA/'설치팩_세계반영.json', encoding='utf8'))['설계도']
def nbt_blocks(p):
    _, r = io.parse(gzip.decompress(p.read_bytes()))
    pal = [io.gstr(e, 'Name') if hasattr(io, 'gstr') else e['Name'][1] for e in r['palette'][1][1]]
    c = collections.Counter()
    for b in r['blocks'][1][1]:
        c[pal[io.gint(b, 'state')]] += 1
    return c
res = {}
for stem, e in d.items():
    rows = []
    for f in e['파일']:
        a, g = OUT/f['파일'], W/f['파일']
        same = g.exists() and gzip.decompress(a.read_bytes()) == gzip.decompress(g.read_bytes())
        rows.append([f['파일'], same])
    # 세계 t00 블록 수 vs 설계도(빈칸 아닌 칸)
    t = W/f"{e['번호']}_t00.nbt"
    wc = nbt_blocks(t) if t.exists() else None
    _, O, _ = C.loadp(C.SCH/f'{stem}.schem')
    sc = collections.Counter(C.K2.parse_key(k)[0] for k in O.reshape(-1).tolist())
    keys = ('minecraft:ladder', 'minecraft:vine', 'minecraft:iron_bars', 'minecraft:spruce_fence', 'minecraft:lever', 'minecraft:moss_carpet')
    cmp_ = {k.split(':')[1]: (sc.get(k, 0), wc.get(k, 0) if wc else None) for k in keys if sc.get(k, 0) or (wc and wc.get(k, 0))}
    res[stem] = dict(풀어서같음=rows, 설계도_세계팩_수=cmp_)
    print(stem, rows, cmp_)
json.dump(res, open(C.QA/'설치팩_세계반영_풀어비교.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
