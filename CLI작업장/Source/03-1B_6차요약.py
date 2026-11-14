"""6차 검수 수치 요약 출력. 실행: python -I Source/03-1B_6차요약.py"""
import json, subprocess, sys
from pathlib import Path
WS = Path(__file__).resolve().parents[1]
if 'run' in sys.argv:
    r = subprocess.run([sys.executable, '-I', str(WS/'Source/03-1A_검수6.py')] + (['nopic'] if 'pic' not in sys.argv else []),
                       capture_output=True, text=True, encoding='utf8', errors='replace')
    (WS/'QA/03-1B_6차검수_출력.txt').write_text(r.stdout + r.stderr, encoding='utf8')
    if r.returncode:
        print(r.stderr[-3000:]); sys.exit(1)
d = json.loads((WS/'Editing/03-1A_설계수치_6차.json').read_text(encoding='utf8'))
for k in ('검수', '분지_X4850-5300_Z1150-1500', '경사_1:1.2초과_무리(마스크·경사로 밖)', '함정골(폭8미만·깊이6초과)', '빠지면못나오는칸', '안부', '언덕'):
    print(k, json.dumps(d[k], ensure_ascii=False))
print('길목', json.dumps(d['턱']['길목'], ensure_ascii=False))
print('턱', json.dumps({k: v for k, v in d['턱'].items() if k != '길목'}, ensure_ascii=False))
print('연결', {k: (v['가장큰성분_변경칸비율'], v['가장큰성분밖_무리'][:4]) for k, v in d['연결성_핵심층'].items()})
for k in ('핵심 5차', '확장 5차', '황혼북 5차', '화산북 5차'):
    print('경사', k, json.dumps(d['경사_8블록'][k], ensure_ascii=False))
print('인접단차', json.dumps(d['인접단차'], ensure_ascii=False))
print('경사로정상', json.dumps(d['경사로_정상연결'], ensure_ascii=False))
print('동선', json.dumps([{k: r[k] for k in ('길이', '단차분포', '최대단차', '경사_1대3보다완만_비율')} for r in d['동선요약']], ensure_ascii=False))
print('평면판', d['평면판지표(%)'], '리전', list(d['리전_전체']))
