"""데이터팩 함수의 절대 높이를 48 내린다. python -I -X utf8 팩낮춤.py <원본 팩 폴더> <새 팩 폴더> → 바뀐 줄 목록 <새 팩 폴더>_바뀐줄.txt
좌표 자리(문법으로 고름): setblock / fill(둘) / clone(셋) / execute positioned·facing·if|unless loaded·block·blocks /
'block X Y Z'(data·items·loot·store) / summon 종류 뒤 / tp·teleport / particle 이름 뒤 첫 자리만 / playsound 대상 뒤 /
loot insert·spawn·mine / spawnpoint / setworldspawn. ~ ^ 상대 좌표는 그대로.
선택자 [ … y=N … ] 의 y 만(dy 그대로). tellraw·title 같은 JSON 글 안 '수 수 수' 세 개 묶음의 가운데(보여 주는 좌표·/tp 클릭)."""
import re, sys, shutil
from pathlib import Path
D = int(__import__('os').environ.get('BT_D', '48'))  # 낮출 칸 수(16의 배수). 12/14 1차 48, 2차 32
NUM = re.compile(r'^-?(\d+\.?\d*|\.\d+)$')

def isnum(t): return bool(NUM.match(t))
def iscoord(t): return isnum(t) or t.startswith('~') or t.startswith('^')

def fmt(old, v):
    if '.' in old:
        dec = len(old.split('.')[1]); s = f'{v:.{dec}f}' if dec else f'{v}.'
        if old.startswith('.') or old.startswith('-.'): s = s.replace('0.', '.', 1) if abs(v) < 1 else s
        return s
    return str(int(v))

def shift_tok(t):
    if not isnum(t): return t
    return fmt(t, float(t) - D) if '.' in t else str(int(t) - D)

def tokenize(line):
    """깊이 0 의 공백으로 끊는다. 반환: [(낱말, 뒤 공백)]"""
    out = []; cur = []; depth = 0; q = None; i = 0
    while i < len(line):
        c = line[i]
        if q:
            cur.append(c)
            if c == '\\' and i+1 < len(line): cur.append(line[i+1]); i += 2; continue
            if c == q: q = None
        elif c in '"\'' and (cur or depth): q = c; cur.append(c)
        elif c == '"' : q = c; cur.append(c)
        elif c in '[{(': depth += 1; cur.append(c)
        elif c in ']})': depth -= 1; cur.append(c)
        elif c == ' ' and depth == 0:
            j = i
            while j < len(line) and line[j] == ' ': j += 1
            out.append((''.join(cur), line[i:j])); cur = []; i = j; continue
        else: cur.append(c)
        i += 1
    out.append((''.join(cur), ''))
    return out

SEL_Y = re.compile(r'([\[,]\s*)y=(-?\d+(?:\.\d+)?)')
TXT3 = re.compile(r'(?<![\d.\w-])(-?\d+(?:\.\d+)?)( )(-?\d+(?:\.\d+)?)( )(-?\d+(?:\.\d+)?)(?![\d.\w])')

def fix_line(line):
    if not line.strip() or line.lstrip().startswith('#'): return line
    toks = tokenize(line); T = [t for t, _ in toks]; n = len(T); hit = set()
    def pos(s):
        if s + 2 < n and all(iscoord(T[s+k]) for k in range(3)): hit.add(s+1); return True
        return False
    for j, t in enumerate(T):
        w = t.lstrip('$')
        if w == 'setblock': pos(j+1)
        elif w == 'fill': pos(j+1); pos(j+4)
        elif w == 'clone':
            k = j+1; c = 0
            while k < n and c < 3:
                if T[k] in ('from', 'to'): k += 2; continue
                if pos(k): k += 3; c += 1
                else: break
        elif w == 'positioned' and j+1 < n and T[j+1] not in ('as', 'over'): pos(j+1)
        elif w == 'facing' and j+1 < n and T[j+1] != 'entity': pos(j+1)
        elif w == 'loaded': pos(j+1)
        elif w == 'block': pos(j+1)
        elif w == 'blocks': pos(j+1); pos(j+4); pos(j+7)
        elif w == 'summon': pos(j+2)
        elif w in ('tp', 'teleport'):
            if not pos(j+1): pos(j+2)
        elif w == 'particle': pos(j+2)
        elif w == 'playsound': pos(j+4)
        elif w in ('insert', 'spawn', 'mine') and j > 0 and T[j-1] in ('loot',) or (w == 'mine' and 'loot' in T[:j]): pos(j+1)
        elif w == 'spawnpoint': pos(j+2)
        elif w == 'setworldspawn': pos(j+1)
    new = []
    for k, (t, sp) in enumerate(toks):
        if k in hit: t = shift_tok(t)
        if t.startswith('@') and '[' in t:
            t = SEL_Y.sub(lambda m: m.group(1)+'y='+shift_tok(m.group(2)), t)
        if t[:1] in '[{' and ('"text"' in t or "'text'" in t or 'command' in t or 'text:' in t):
            t = TXT3.sub(lambda m: m.group(1)+' '+shift_tok(m.group(3))+' '+m.group(5), t)
        new.append(t+sp)
    return ''.join(new)

if __name__ == '__main__':
    src, dst = Path(sys.argv[1]), Path(sys.argv[2])
    if dst.exists(): shutil.rmtree(dst)
    shutil.copytree(src, dst)
    log = []; nf = 0; nl = 0
    for f in sorted(dst.rglob('*.mcfunction')):
        raw = f.read_bytes(); nlch = b'\r\n' if b'\r\n' in raw else b'\n'
        L = raw.decode('utf8').split(nlch.decode())
        out = []; ch = 0
        for line in L:
            nw = fix_line(line)
            if nw != line: ch += 1; log.append(f'{f.relative_to(dst)}\n  - {line}\n  + {nw}')
            out.append(nw)
        if ch: f.write_bytes(nlch.decode().join(out).encode('utf8')); nf += 1; nl += ch
    Path(str(dst)+'_바뀐줄.txt').write_text('\n'.join(log), encoding='utf8')
    print('파일', nf, '줄', nl)
