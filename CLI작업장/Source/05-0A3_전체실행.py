"""05-0A3 설계 → 적용(write, 늘 백업/05-0A3에서) → 해시 대조(verify) → 재판독(후) → 검수 → 그림(후)를 차례로. 각 단계 출력은 QA/05-0A3_실행로그/<단계>.log.
(PowerShell 파이프로 출력을 자르면 쓰기 도중 끊길 수 있어 이 스크립트로만 돌린다.) 실행: python -I Source/05-0A3_전체실행.py [그림없이]"""
import subprocess, sys, json
from pathlib import Path
WS = Path(__file__).resolve().parents[1]; LG = WS/'QA/05-0A3_실행로그'; LG.mkdir(exist_ok=True)
steps = [('설계', ['Source/05-0A3_지면설계.py']), ('적용', ['Source/05-0A3_적용.py', 'write']), ('대조', ['Source/05-0A3_적용.py', 'verify']),
         ('재판독', ['Source/05-0A3_판독.py', '후']), ('검수', ['Source/05-0A3_검수.py'])]
if '그림없이' not in sys.argv: steps.append(('그림', ['Source/05-0A3_그림.py', '후']))
for nm, a in steps:
    p = subprocess.run([sys.executable, '-I'] + a, cwd=WS, capture_output=True, text=True, encoding='utf8', errors='replace')
    (LG/f'{nm}.log').write_text(p.stdout + '\n--stderr--\n' + p.stderr, encoding='utf8')
    print(nm, '종료코드', p.returncode, flush=True)
    if p.returncode != 0:
        print(p.stderr[-2500:]); sys.exit(1)
    if nm == '대조':
        d = json.loads((WS/'QA/05-0A3_적용_시험.json').read_text(encoding='utf8'))
        same = {k: v.get('같음') for k, v in d['리전'].items()}; print(same)
        if not all(same.values()): sys.exit(2)
print('끝')
