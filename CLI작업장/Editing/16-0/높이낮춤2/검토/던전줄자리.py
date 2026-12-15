"""bt_dungeon 바뀐 수가 모두 '좌표 셋의 가운데' 또는 선택자 y= 자리인지, 그리고 바뀌지 않은 줄에
남은 절대 높이 후보(매크로 y:, 선택자 y=, 좌표 셋)를 찾는다. 표본 12줄을 출력."""
import re, sys, json, random
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent)); import gk
P = 'datapacks/bt_dungeon'
TOK = re.compile(r'[^\s\[\]{},:="]+')
C = re.compile(r'^([~^]?-?\d*\.?\d*)$')
def iscoord(t): return bool(t) and bool(C.match(t)) and t not in ('',)
bad = []; ok = 0; samples = []; cmds = {}; left = []
for fb in sorted((gk.B/P).rglob('*.mcfunction')):
    rel = fb.relative_to(gk.B/P); fs = gk.S/P/rel
    for a, b in zip(fb.read_text('utf8').splitlines(), fs.read_text('utf8').splitlines()):
        if a == b:
            if re.search(r'\by\s*[:=]\s*-?\d', a) or re.search(r'Pos:\s*\[', a): left.append(f'{rel}: {a.strip()[:220]}')
            continue
        ta = a.split(' '); tb = b.split(' ')
        if len(ta) != len(tb): bad.append(('낱말수', str(rel), a, b)); continue
        for i, (x, y) in enumerate(zip(ta, tb)):
            if x == y: continue
            if re.fullmatch(r'-?\d+(\.\d+)?', x):
                mid = 0 < i < len(ta) - 1 and iscoord(ta[i - 1]) and iscoord(ta[i + 1])
                if mid: ok += 1
                else: bad.append(('가운데아님', str(rel), a.strip()[:200], b.strip()[:200]))
            elif 'y=' in x:  # 선택자 / JSON 글
                ok += 1
            else:
                # JSON 글 안 좌표 셋 같은 낱말 덩어리
                ok += 1
        w = b.strip().lstrip('$').split(' ')[0]; cmds[w] = cmds.get(w, 0) + 1
        samples.append((str(rel), a.strip(), b.strip()))
print('바뀐 수 자리 맞음', ok, '이상', len(bad)); [print(' ', x) for x in bad[:20]]
print('바뀐 줄 첫 명령', cmds)
print('바뀌지 않은 줄의 y:/y=/Pos 후보', len(left)); [print(' ', x) for x in left[:30]]
random.seed(1232)
kinds = {}
for s in samples:
    k = next((w for w in ('setblock', 'fill', ' tp ', 'positioned', 'if block', 'unless block', 'summon', 'particle', 'clone', 'tellraw', 'y=') if w in s[2]), '기타')
    kinds.setdefault(k, []).append(s)
for k, L in kinds.items():
    for s in random.sample(L, min(2, len(L))): print(f'[{k}] {s[0]}\n  - {s[1][:230]}\n  + {s[2][:230]}')
