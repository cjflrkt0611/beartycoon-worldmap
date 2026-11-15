"""05-0B1 단계 실행기: 단계 출력은 QA/05-0B1_실행로그/<단계>.log (PowerShell 파이프로 자르면 쓰기 도중 끊길 수 있어 이것으로만 돌린다).
실행: python -I Source/05-0B1_실행.py 설계 [적용 대조 재판독 검수 로더 그림 ...]"""
import subprocess, sys, json, time
from pathlib import Path
WS = Path(__file__).resolve().parents[1]; LG = WS/'QA/05-0B1_실행로그'; LG.mkdir(exist_ok=True)
STEPS = {'설계': ['Source/05-0B1_설계.py'], '적용': ['Source/05-0B1_적용.py', 'write'], '대조': ['Source/05-0B1_적용.py', 'verify'],
         '재판독': ['Source/05-0B1_판독.py', '후'], '검수': ['Source/05-0B1_검수.py'], '로더': ['Source/05-0B1_로더.py'], '그림': ['Source/05-0B1_그림.py']}
for nm in sys.argv[1:]:
    t0 = time.time()
    p = subprocess.run([sys.executable, '-I'] + STEPS[nm], cwd=WS, capture_output=True, text=True, encoding='utf8', errors='replace')
    (LG/f'{nm}.log').write_text(p.stdout + '\n--stderr--\n' + p.stderr, encoding='utf8')
    print(nm, '종료코드', p.returncode, f'{time.time()-t0:.0f}s', flush=True)
    if p.returncode != 0:
        print(p.stdout[-1500:]); print(p.stderr[-3000:]); sys.exit(1)
    if nm == '대조':
        d = json.loads((WS/'QA/05-0B1_적용_시험.json').read_text(encoding='utf8'))
        same = {k: v.get('같음') for k, v in d['리전'].items()}; print(same)
        if not all(same.values()): sys.exit(2)
print('끝')
