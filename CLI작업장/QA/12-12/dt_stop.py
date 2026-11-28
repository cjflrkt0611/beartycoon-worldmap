r"""시험 서버 내리고 로그 오류 줄 세기: python -I -X utf8 dt_stop.py <old|new> [nostop]"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dt_lib import *
name = sys.argv[1]; use(name)
from lib12 import send, loglines
from collections import Counter
if 'nostop' not in sys.argv:
    send(['stop']); t0 = time.time()
    while time.time() - t0 < 120:
        if any('All dimensions are saved' in l for l in loglines()[-3:]): break
        time.sleep(1)
    time.sleep(20)
Ls = loglines(); PAT = {'ERROR': r'/ERROR\]|\bERROR\b', 'Exception': r'Exception', 'Failed to': r'Failed to', '매크로·함수 오류': r'macro|nstantiat|Unknown function|Unknown or incomplete|Incorrect argument|Expected ', 'OutOfMemory': r'OutOfMemory', "Can't/No such": r"Can't find|No such"}
rep = {k: [l[:260] for l in Ls if re.search(p, l)] for k, p in PAT.items()}
print(name, '로그 줄', len(Ls), {k: len(v) for k, v in rep.items()})
for k, v in rep.items():
    for l, c in Counter(re.sub(r'^\[[\d:]+\] ', '', x) for x in v).most_common(8): print('   ', k, c, l[:220])
m = [l for l in Ls if 'Loaded' in l and 'function' in l]; print(m[:2])
json.dump({k: v[:60] for k, v in rep.items()} | {'수': {k: len(v) for k, v in rep.items()}, '로그줄': len(Ls)}, open(HERE / f'dt_로그오류_{name}.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
