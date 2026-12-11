"""16-0 던전6 되돌림: 게임에서 부서진 블록(문 등)을 설계(던전6_칸.json 의 '후')로 다시 놓는다.
python -I -X utf8 apply_던전6되돌림.py 보기|쓰기
- 지금 블록 이름이 설계 이름과 다른 칸만 고친다(속성만 다른 칸 = 레드스톤 힘·퇴비통 단계·문 열림 등은 놀이 흔적이라 둠).
- 고친 뒤 붙임 함수(fix_dungeon6)를 다시 돌리면 장치·상자가 처음 상태로 돌아간다."""
import sys, json, importlib.util
from pathlib import Path
HERE = Path(__file__).parent
spec = importlib.util.spec_from_file_location('w', HERE/'_쓰기공용.py'); w = importlib.util.module_from_spec(spec); spec.loader.exec_module(w)
mode = sys.argv[1]
cells = json.load(open(HERE/'던전6_칸.json', encoding='utf8'))['칸']
probe = [dict(x=c['x'], y=c['y'], z=c['z'], 전=c['후'], 후=c['후']) for c in cells]
r = w.apply(probe, '16-0_던전6되돌림_살핌', '보기', log=lambda *a: None)
assert r['건너뜀_수'] <= 200, ('다른 칸이 너무 많음', r['건너뜀_수'])
nm = lambda s: s.split('[')[0].replace('minecraft:', '')
fix = []
for s in r['건너뜀']:
    if s.get('이유'): continue
    if nm(s['지금']) == nm(s['후']): continue
    if nm(s['지금']) == 'vine' and nm(s['후']) == 'cave_air': continue   # 덩굴이 자라 퍼진 칸은 둠
    fix.append(dict(x=s['x'], y=s['y'], z=s['z'], 전=s['지금'], 후=s['후']))
print('설계와 다른 칸', r['건너뜀_수'], '그 가운데 블록 자체가 다른 칸', len(fix))
for f in fix: print(' ', f['x'], f['y'], f['z'], nm(f['전']), '→', nm(f['후']))
if fix: w.apply(fix, '16-0_던전6되돌림', mode)
