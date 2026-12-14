r"""시험 서버에 명령 몇 줄을 보내 답을 봄(디버그). python -I -X utf8 살펴봄.py 명령파일.txt"""
import sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from 봇 import Srv, Bot
s = Srv()
try:
    b = None
    for l in Path(sys.argv[1]).read_text(encoding='utf8').splitlines():
        if not l.strip() or l.startswith('#'): continue
        if l.startswith('!bot'): b = Bot('Tester'); time.sleep(1); continue
        if l.startswith('!wait'): time.sleep(float(l.split()[1])); continue
        print('>', l[:160]); [print('   ', a[:400]) for a in s.ask(l)]
finally:
    s.stop(); print('서버 끔')
