"""데이터팩 함수: 옛 줄에서 절대 좌표 Y 자리를 문법으로 찾아 -48 한 '기대 줄'을 만들고 새 줄과 비교. 읽기만."""
import sys, os, re; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
from collections import Counter
NUM = re.compile(r'^-?\d+(\.\d+)?$')
def isc(t): return bool(NUM.match(t)) or t.startswith('~') or t.startswith('^') or t.startswith('$(')
def shift(t):
    if not NUM.match(t): return t
    if '.' in t:
        d = len(t.split('.')[1]); return f'{float(t)-48:.{d}f}'
    return str(int(t)-48)
def tokens(line):
    # 공백으로 나누되 { } [ ] " 안은 한 토큰으로
    out = []; cur = ''; depth = 0; q = None
    for ch in line:
        if q:
            cur += ch
            if ch == q and not cur.endswith('\\'+q): q = None
            continue
        if ch in '"\'' and depth >= 0: q = ch; cur += ch; continue
        if ch in '{[': depth += 1
        if ch in '}]': depth -= 1
        if ch == ' ' and depth == 0:
            out.append(cur); cur = ''
        else: cur += ch
    out.append(cur); return out
def predict(line, notes):
    if line.lstrip().startswith('#'): return line
    pre = '$' if line.startswith('$') else ''
    T = tokens(line[len(pre):])
    Ys = set()  # 바꿀 토큰 번호
    def triple(i):
        if i+2 < len(T) and all(isc(T[j]) for j in (i, i+1, i+2)):
            Ys.add(i+1); return True
        return False
    for i, t in enumerate(T):
        p = T[i-1] if i else ''
        if t == 'positioned' and i+1 < len(T) and T[i+1] != 'as': triple(i+1)
        elif t == 'block': triple(i+1)
        elif t == 'blocks': triple(i+1); triple(i+4); triple(i+7)
        elif t == 'fill': triple(i+1); triple(i+4)
        elif t == 'fillbiome': triple(i+1); triple(i+4)
        elif t == 'clone': triple(i+1); triple(i+4); triple(i+7)
        elif t == 'setblock': triple(i+1)
        elif t == 'loaded': triple(i+1)
        elif t == 'summon': triple(i+2)
        elif t in ('tp', 'teleport'):
            if not triple(i+1): triple(i+2)
        elif t == 'facing' and i+1 < len(T) and T[i+1] != 'entity': triple(i+1)
        elif t == 'playsound': triple(i+4)
        elif t == 'particle': triple(i+2)
        elif t in ('insert', 'spawn', 'mine') and p in ('loot',) or (t in ('insert','spawn') and 'loot' in T[:i]): triple(i+1)
        elif t == 'setworldspawn': triple(i+1)
        elif t == 'spawnpoint': triple(i+2)
        elif t == 'at' and 'damage' in T[:i]: triple(i+1)
        elif t == 'place': triple(i+3)
    for i in Ys:
        if T[i].startswith('~') or T[i].startswith('^') or T[i].startswith('$('): continue
        T[i] = shift(T[i])
    s = pre + ' '.join(T)
    # 선택자 y=  (dy= 는 그대로)
    s = re.sub(r'(?<![a-z_])y=(-?\d+(?:\.\d+)?)', lambda m: 'y='+shift(m.group(1)), s)
    # Pos:[x,y,z] 꼴
    s = re.sub(r'(Pos:\[)(-?[\d.]+)(d?),(-?[\d.]+)(d?),', lambda m: m.group(1)+m.group(2)+m.group(3)+','+shift(m.group(4))+m.group(5)+',', s)
    return s
def numdiff(a, b):
    ta = re.findall(r'-?\d+(?:\.\d+)?|[^\d-]+|-', a); tb = re.findall(r'-?\d+(?:\.\d+)?|[^\d-]+|-', b)
    if len(ta) != len(tb): return None
    out = []
    for x, y in zip(ta, tb):
        if x != y:
            if NUM.match(x) and NUM.match(y): out.append(round(float(y)-float(x), 4))
            else: return None
    return out
if __name__ == '__main__':
    packs = sys.argv[1:] or ['bt_dungeon', 'bt_tour16']
    for pk in packs:
        o = OLD/'datapacks'/pk; n = NEW/'datapacks'/pk
        st = Counter(); prob = []; seen3 = []
        for fo in sorted(o.rglob('*.mcfunction')):
            rel = fo.relative_to(o).as_posix(); fn = n/rel
            L1 = fo.read_text('utf-8').split('\n'); L2 = fn.read_text('utf-8').split('\n')
            if len(L1) != len(L2): prob.append(('줄수다름', rel, len(L1), len(L2))); continue
            for k, (a, b) in enumerate(zip(L1, L2), 1):
                st['줄'] += 1
                e = predict(a, None)
                if a != b: st['바뀐줄'] += 1
                if e == b:
                    if a != b: st['기대대로바뀜'] += 1
                    continue
                d = numdiff(a, b)
                prob.append(('기대와다름', rel, k, a.strip(), b.strip(), e.strip(), d))
        print('==', pk, dict(st), '문제', len(prob))
        for p in prob: print(json.dumps(p, ensure_ascii=False))
