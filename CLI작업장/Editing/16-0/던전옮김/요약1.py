r"""서버1\out.log 를 단계별로 줄여 보기: python -I -X utf8 요약1.py [시작 줄]
STEP 마다 Y(참)/N(거짓) 이름을 모으고, 점수·액자 회전·상자 내용·대조 결과·오류 줄을 붙인다."""
import sys, re
from pathlib import Path
L = (Path('.') / (sys.argv[2] if len(sys.argv) > 2 else '서버1') / 'out.log').read_text(encoding='utf8', errors='replace').splitlines()
a = int(sys.argv[1]) if len(sys.argv) > 1 else 0
cur = None; Y = []; N = []; other = []
def flush():
    if cur is None: return
    print('==', cur)
    if Y: print('   참:', ' '.join(Y))
    if N: print('   거짓:', ' '.join(N))
    for o in other: print('   ', o)
for i, l in enumerate(L[a:], a):
    m = re.search(r'\[Server\] (.*)$', l)
    if m:
        s = m.group(1)
        if s.startswith(('STEP', 'TEST')): flush(); cur = f'{s} (줄 {i})'; Y, N, other = [], [], []; continue
        if s.startswith('Y '): Y.append(s[2:]); continue
        if s.startswith('N '): N.append(s[2:]); continue
        other.append(s[:200]); continue
    if any(k in l for k in ('has ', 'entity data', 'block data', 'Unknown', 'Incorrect', 'HERE]', 'Failed', 'ERROR', 'Could not', 'No entity', 'Expected', 'too many', 'not loaded')):
        if 'Starting' in l: continue
        other.append(l[11:260])
flush()
