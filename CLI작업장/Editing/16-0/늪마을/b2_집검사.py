"""16-0 늪마을: 집 8채 건축 검사(07-2 check09·climbcheck 읽기만 import) + 4면 그림(작업 폴더). 결과 → 집검사.json
python -I -B -X utf8 b2_집검사.py [그림폴더]"""
import sys, json, pickle
from pathlib import Path
R07 = r'C:\Users\처리\Desktop\베어타이쿤 월드맵\review\claude\07-2_마을건축'
sys.path.insert(0, R07)
import check09, climbcheck, render09  # noqa: E402
import schemlib  # noqa: E402
sys.path.insert(0, str(Path(__file__).parent))
import b1_집  # noqa: E402,F401  (색 등록)
HERE = Path(__file__).parent; SN = HERE/'집스냅숏'
out = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE/'_그림_집'
out.mkdir(exist_ok=True, parents=True)
res = {}
for i in range(1, 9):
    d = pickle.load(open(SN/f'h{i}.pkl', 'rb')); B = d['b']
    r = check09.check(B, d['key'])
    try:
        cr = climbcheck.report(B)
    except Exception as e:
        cr = {'오류': repr(e)}
    r['오르기'] = cr if isinstance(cr, (dict, list)) else str(cr)
    bad = sorted({schemlib.name_of(s) for s in B.values() if schemlib.name_of(s) not in schemlib.COL})
    r['색없음'] = bad
    res[d['title']] = r
    print(d['title'], {k: v for k, v in r.items() if k not in ('원형',)}, flush=True)
    render09.elev_sheet(B, str(out/f'h{i}_면.png'), d['title'])
json.dump(res, open(HERE/'집검사.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1, default=str)
