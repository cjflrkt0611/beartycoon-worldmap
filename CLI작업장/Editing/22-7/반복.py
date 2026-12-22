"""막힌 곳이 없을 때까지 외벽적용을 다시 돌림: python 반복.py <구간> <원본리전>"""
import sys, subprocess; from pathlib import Path
D = Path(__file__).parent; b = D/f'{sys.argv[1]}_막힘.npy'; b.unlink(missing_ok=True)
for i in range(8):
    r = subprocess.run([sys.executable, '-X', 'utf8', str(D/'외벽적용.py'), *sys.argv[1:]], capture_output=True, encoding='utf8'); print(i, r.stdout[-1500:], r.stderr[-800:], flush=True)
    if r.returncode != 3: break
