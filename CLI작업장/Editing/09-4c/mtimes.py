"""09-4c: 설계도 15종·1배 백업·세계 리전·데이터팩 구조물 수정 시각(이번 검증이 쓰지 않았음 확인). 실행: python -I -X utf8 mtimes.py"""
import sys, os, time, json
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent)); sys.argv = [sys.argv[0], 'none']
import check_schem as C
f = lambda p: time.strftime('%m-%d %H:%M:%S', time.localtime(p.stat().st_mtime))
W = Path(os.path.expandvars(r'%APPDATA%\.minecraft\saves\BearTycoon_W07_건축배치'))
out = dict(설계도2배={s: f(C.SCH/f'{s}.schem') for s in C.STEMS}, 백업1배={s: f(C.BK/f'{s}.schem') for s in C.STEMS},
           세계리전={p.name: f(p) for p in sorted((W/'dimensions/minecraft/overworld/region').glob('r.[567].[567].mca'))}, level_dat=f(W/'level.dat'),
           지금=time.strftime('%m-%d %H:%M:%S'))
latest = max(list(out['설계도2배'].values()) + list(out['백업1배'].values()) + list(out['세계리전'].values()) + [out['level_dat']])
out['가장최근수정'] = latest
print(json.dumps(out, ensure_ascii=False, indent=1))
json.dump(out, open(C.QA/'수정시각.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
