# 권장안 섬 옮기기 '보기'를 차례로 돌린다(정본 읽기만). 결과는 보기_<태그>.json, 로그는 log_보기모두.txt
import subprocess, sys, time
from pathlib import Path
HERE = Path(__file__).resolve().parent
RUNS = [('버려진', -96, 92, 0), ('포니', 0, -92, 0), ('멜레멜레', -3910, -2134, 90), ('아칼라', -3686, -818, 0)]
if len(sys.argv) > 1 and sys.argv[1] == '다른안':
    RUNS = [('버려진', 32, 104, 270), ('포니', 0, -104, 0), ('멜레멜레', -3749, -2104, 270), ('아칼라', -3612, -778, 180)]
with open(HERE/'log_보기모두.txt', 'a', encoding='utf8') as lg:
    for nm, dx, dz, r in RUNS:
        t0 = time.time(); lg.write(f'=== {nm} {dx} {dz} {r}\n'); lg.flush()
        p = subprocess.run([sys.executable, '-I', '-X', 'utf8', str(HERE/'apply_섬옮기기.py'), '보기', nm, str(dx), str(dz), str(r)], capture_output=True, text=True, encoding='utf8')
        lg.write(p.stdout+p.stderr+f'--- {round(time.time()-t0)}초\n'); lg.flush()
print('끝')
