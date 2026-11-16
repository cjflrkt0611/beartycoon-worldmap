"""06-6 적용 묶음 실행기: 06-6_적용.py grp=i/N write 를 차례로(각각 새 프로세스, 메모리 풀림) 돌린 뒤 06-6_넘침.py N.
실행: python -I Source/06-6_적용실행.py [N=11]"""
import sys, subprocess
from pathlib import Path
WS = Path(__file__).resolve().parents[1]
N = int(sys.argv[1]) if len(sys.argv) > 1 else 11
S0 = int(sys.argv[2]) if len(sys.argv) > 2 else 0          # 이어 돌릴 첫 묶음(앞 묶음은 이미 백업에서 다시 만들어 씀)
for i in range(S0, N):
    r = subprocess.run([sys.executable, '-I', str(WS/'Source/06-6_적용.py'), f'grp={i}/{N}', 'write'], cwd=WS)
    if r.returncode: raise SystemExit(f'묶음 {i} 실패 — 중단')
r = subprocess.run([sys.executable, '-I', str(WS/'Source/06-6_넘침.py'), str(N)], cwd=WS)
raise SystemExit(r.returncode)
