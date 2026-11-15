"""05-0A2 설계 → 적용(write) → 해시 대조(verify) → 재판독 → 검수를 차례로 실행. 각 단계 출력은 QA/05-0A2_실행로그/<단계>.log.
(PowerShell 파이프로 출력을 자르면 쓰기 도중 프로세스가 끊길 수 있어, 이 스크립트로만 돌린다.)
실행: python -I Source/05-0A2_전체실행.py"""
import subprocess, sys, json
from pathlib import Path
WS = Path(__file__).resolve().parents[1]; LG = WS/'QA/05-0A2_실행로그'; LG.mkdir(exist_ok=True)
steps = [('설계', ['Source/05-0A2_지면설계.py']), ('적용', ['Source/05-0A2_적용.py', 'write']), ('대조', ['Source/05-0A2_적용.py', 'verify']),
         ('재판독', ['Source/05-0A2_판독.py']), ('검수', ['Source/05-0A2_검수.py'])]
for nm, a in steps:
    p = subprocess.run([sys.executable, '-I'] + a, cwd=WS, capture_output=True, text=True, encoding='utf8', errors='replace')
    (LG/f'{nm}.log').write_text(p.stdout + '\n--stderr--\n' + p.stderr, encoding='utf8')
    print(nm, '종료코드', p.returncode, flush=True)
    if p.returncode != 0:
        print(p.stderr[-2000:]); sys.exit(1)
    if nm == '대조':
        d = json.loads((WS/'QA/05-0A2_적용_시험.json').read_text(encoding='utf8'))
        same = {k: v.get('같음') for k, v in d['리전'].items()}; print(same)
        if not all(same.values()): sys.exit(2)
print('끝')
