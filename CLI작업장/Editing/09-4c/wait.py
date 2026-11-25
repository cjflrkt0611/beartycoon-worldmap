"""09-4c: 서버 로그에 정상 종료 줄이 나올 때까지(최대 560초) 기다림. 실행: python -I -X utf8 wait.py"""
import time, re
from pathlib import Path
log = Path(__file__).resolve().parent/'srv/out.log'
t0 = time.time()
while time.time() - t0 < 560:
    s = log.read_text(encoding='utf8', errors='replace')
    if 'Stopping server' in s:
        time.sleep(30); break
    time.sleep(5)
s = log.read_text(encoding='utf8', errors='replace')
print('묶음끝', len(re.findall(r'BATCH \d+ END', s)), 'Stopping', 'Stopping server' in s, round(time.time() - t0), '초')
print(s.splitlines()[-3:])
