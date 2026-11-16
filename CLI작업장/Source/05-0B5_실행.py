"""05-0B5 단계 실행기: 단계 출력은 QA/05-0B5_실행로그/<단계>.log(실행 중에도 줄마다 기록).
실행: python -I Source/05-0B5_실행.py 설계 [적용 대조 재판독 3D 검수 로더 그림 ...]"""
import subprocess, sys, json, time
from pathlib import Path
WS = Path(__file__).resolve().parents[1]; LG = WS/'QA/05-0B5_실행로그'; LG.mkdir(exist_ok=True)
STEPS = {'설계': ['Source/05-0B5_설계.py'], '적용': ['Source/05-0B5_적용.py', 'write'], '시험': ['Source/05-0B5_적용.py'], '대조': ['Source/05-0B5_적용.py', 'verify'],
         '재판독': ['Source/05-0B5_판독.py', '후'], '3D': ['Source/05-0B5_3D바이옴.py', '후'], '검수': ['Source/05-0B5_검수.py'], '로더': ['Source/05-0B5_로더.py'],
         '그림': ['Source/05-0B5_그림.py'], '3D대조': ['Source/05-0B5_3D대조.py'], '좌표': ['Source/05-0B5_좌표.py']}
for nm in sys.argv[1:]:
    t0 = time.time()
    with open(LG/f'{nm}.log', 'w', encoding='utf8') as f:
        p = subprocess.run([sys.executable, '-I', '-X', 'utf8', '-u'] + STEPS[nm], cwd=WS, stdout=f, stderr=subprocess.STDOUT, text=True, encoding='utf8', errors='replace')
    print(nm, '종료코드', p.returncode, f'{time.time()-t0:.0f}s', flush=True)
    if p.returncode != 0:
        print((LG/f'{nm}.log').read_text(encoding='utf8')[-3000:]); sys.exit(1)
    if nm == '대조':
        d = json.loads((WS/'QA/05-0B5_적용_시험.json').read_text(encoding='utf8'))
        same = {k: v.get('같음') for k, v in d['리전'].items()}; print(same)
        if not all(same.values()): sys.exit(2)
print('끝')
