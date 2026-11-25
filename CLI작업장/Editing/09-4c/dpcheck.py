"""09-4c: 다시 만든 설치팩(Editing/09-4c/설치팩_출력)이 건축배치 세계 데이터팩에 실제로 들어갔는지(읽기만).
15종 2배 설계도 번호의 구조물 nbt 해시·수정 시각 비교 + 전체 파일 수 비교. 실행: python -I -X utf8 dpcheck.py"""
import hashlib, json, os, sys, time, gzip
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE)); sys.argv = [sys.argv[0], 'none']
import check_schem as C
OUT = HERE/'설치팩_출력/bt_place'
W = Path(os.path.expandvars(r'%APPDATA%\.minecraft\saves\BearTycoon_W07_건축배치\datapacks\bt_place'))
h = lambda p: hashlib.sha1(p.read_bytes()).hexdigest()
log = (C.QA/'설치팩_다시만듦.log').read_text(encoding='utf8').splitlines()
num = {}
for l in log:
    t = l.split()
    if len(t) > 3 and t[2].startswith('b') and t[2][1:].isdigit(): num[t[3]] = t[2]
res = {}
for stem in C.STEMS:
    b = num.get(stem); fs = sorted((OUT/'data/bt_place/structure').glob(f'{b}_*.nbt')) if b else []
    rows = []
    for f in fs:
        g = W/'data/bt_place/structure'/f.name
        rows.append(dict(파일=f.name, 팩=h(f)[:10], 세계=(h(g)[:10] if g.exists() else '없음'), 같음=g.exists() and h(g) == h(f),
                         팩시각=time.strftime('%m-%d %H:%M', time.localtime(f.stat().st_mtime)), 세계시각=(time.strftime('%m-%d %H:%M', time.localtime(g.stat().st_mtime)) if g.exists() else None)))
    res[stem] = dict(번호=b, 파일=rows, 모두같음=bool(rows) and all(r['같음'] for r in rows))
    print(stem, b, [(r['파일'], r['같음'], r['팩시각'], r['세계시각']) for r in rows])
def allfiles(root): return {str(p.relative_to(root)): p for p in root.rglob('*') if p.is_file()}
a, bb = allfiles(OUT), allfiles(W)
diffh = [k for k in a if k in bb and h(a[k]) != h(bb[k])]
r = dict(설계도=res, 팩파일수=len(a), 세계파일수=len(bb), 팩에만=len(set(a) - set(bb)), 세계에만=len(set(bb) - set(a)), 내용다름=len(diffh),
         팩에만예=sorted(set(a) - set(bb))[:20], 세계에만예=sorted(set(bb) - set(a))[:20], 내용다름예=diffh[:20])
print({k: v for k, v in r.items() if k != '설계도'})
json.dump(r, open(C.QA/'설치팩_세계반영.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
