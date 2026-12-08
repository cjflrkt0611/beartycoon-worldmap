"""15-2 나무 배정(황혼·엘프) 계획을 정본에 얹는다.
python -I -X utf8 나무얹기.py <황혼|엘프> plan|write
창 파일을 모두 읽어 칸마다 합친다(같은 칸이 여러 파일에 있으면 처음 '전'과 마지막 '후', 사슬이 어긋나면 셈).
리전별로 Source/15-2_고침.py 의 apply 로 쓴다(게임 꺼짐 확인·잠금·백업·전 대조·다시 읽기는 apply 가 함).
결과: QA/15-2/나무_<지역>_<mode>.json"""
import sys, json, glob, collections, time
from pathlib import Path
WS = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장'); sys.path.insert(0, str(WS/'Source'))
import importlib.util
spec = importlib.util.spec_from_file_location('fix', WS/'Source/15-2_고침.py'); fix = importlib.util.module_from_spec(spec); spec.loader.exec_module(fix)
area, mode = sys.argv[1], sys.argv[2]
files = sorted(glob.glob(str(WS/f'Editing/15-2/나무/plan_{area}_[0-9][0-9][0-9].json')))
cells = {}; chain_bad = 0; dup = 0; n_in = 0
for f in files:
    d = json.load(open(f, encoding='utf8'))
    for c in d['칸']:
        n_in += 1; k = (c['x'], c['y'], c['z'])
        if k in cells:
            dup += 1
            if cells[k][1] != c['전']: chain_bad += 1
            cells[k] = (cells[k][0], c['후'])
        else:
            cells[k] = (c['전'], c['후'])
print(area, '파일', len(files), '입력칸', n_in, '겹침', dup, '사슬어긋남', chain_bad, '합친칸', len(cells), flush=True)
byreg = collections.defaultdict(list)
for (x, y, z), (a, b) in cells.items():
    if a == b: continue
    byreg[(x >> 9, z >> 9)].append({'x': x, 'y': y, 'z': z, '전': a, '후': b})
del cells
tot = collections.Counter(); diffs = []; t0 = time.time()
for r, fl in sorted(byreg.items()):
    res = fix.apply(fl, f'나무_{area}', mode, log=lambda *a: None)
    tot['칸'] += res['칸']; tot['씀'] += res['씀']; tot['같음이미'] += res['같음이미']; tot['다름'] += res['다름_수']; tot['청크'] += res['청크']
    tot['다시읽기_후일치'] += res.get('다시읽기_후일치', 0); tot['다시읽기_불일치'] += res.get('다시읽기_불일치', 0)
    diffs += res['다름'][:20]
    print(f'r.{r[0]}.{r[1]}', len(fl), dict(tot), f'{time.time()-t0:.0f}s', flush=True)
out = dict(지역=area, 모드=mode, 파일=len(files), 입력칸=n_in, 겹침=dup, 사슬어긋남=chain_bad, 리전=[f'r.{a}.{b}.mca' for a, b in sorted(byreg)], 합=dict(tot), 다름예=diffs[:100],
           백업=str(WS/f'백업/15-2/나무_{area}_전/region'))
json.dump(out, open(WS/f'QA/15-2/나무_{area}_{mode}.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
print(json.dumps({k: v for k, v in out.items() if k != '다름예'}, ensure_ascii=False))
