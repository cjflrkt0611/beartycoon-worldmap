r"""11-2 설계도 폴더 교체 (A→B 003 ①).
python -I -X utf8 swap.py plan  : 비교만
python -I -X utf8 swap.py go    : 백업(CLI작업장\백업\11-2\설계도폴더_전) → 복사 → 해시 대조 → swap.json
"""
import hashlib, json, os, shutil, sys
from pathlib import Path
WS = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장')
SCH = Path(os.path.expandvars(r'%APPDATA%\.minecraft\shader-instance-26.2\config\worldedit\schematics'))
A = WS / 'Editing/11-1/schem'
B = WS / 'Editing/09-3d/schem'
BK = WS / '백업/11-2/설계도폴더_전'
OUT = WS / 'Editing/11-2/swap.json'


def h(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


src = {f.name: f for f in A.glob('*.schem')}
over = sorted(f.name for f in B.glob('*.schem') if f.name in src)
src.update({f.name: f for f in B.glob('*.schem')})
cur = {f.name: f for f in SCH.iterdir() if f.is_file()}
rep = dict(출처_11_1=len(list(A.glob('*.schem'))), 출처_2배=len(list(B.glob('*.schem'))), 겹침=len(over), 겹친이름=over,
           합친수=len(src), 지금폴더=len(cur),
           폴더에만있음=sorted(set(cur) - set(src)), 새로생김=sorted(set(src) - set(cur)),
           바뀜=sorted(n for n in src if n in cur and h(src[n]) != h(cur[n])))
if sys.argv[1] == 'go':
    if BK.exists():
        raise SystemExit(f'백업 이미 있음: {BK}')
    BK.mkdir(parents=True)
    for n, f in cur.items():
        shutil.copy2(f, BK / n)
    rep['백업수'] = len(list(BK.iterdir()))
    rep['백업일치'] = all(h(BK / n) == h(f) for n, f in cur.items())
    for n, f in src.items():
        shutil.copy2(f, SCH / n)
    rep['교체뒤불일치'] = [n for n, f in src.items() if h(SCH / n) != h(f)]
    rep['교체뒤폴더수'] = len([f for f in SCH.iterdir() if f.is_file()])
OUT.parent.mkdir(parents=True, exist_ok=True)
json.dump(rep, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(json.dumps({k: (v if not isinstance(v, list) or len(v) < 30 else f'{len(v)}개') for k, v in rep.items()}, ensure_ascii=False, indent=1))
