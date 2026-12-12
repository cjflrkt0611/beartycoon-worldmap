"""던전 1·2호 옮긴 양과 명령 글 좌표 옮기기."""
import re
D1 = (1520, -7, -224); D2 = (-304, 4, 544)
BOX = {D1: (2100, 2220, 2670, 2775), D2: (4690, 4790, 3060, 3165)}
_N = r'-?\d+(?:\.\d+)?'
def _f(a, d): return str(int(a)+d) if '.' not in a else f'{float(a)+d:g}'
def sh(l, D):
    if D is None or l.startswith('#'): return l
    x0, x1, z0, z1 = BOX[D]
    def ok(x, z): return x0 <= float(x) <= x1 and z0 <= float(z) <= z1
    out = ''; i = 0; pat = re.compile(rf'(?<![\w.\-:]){_N} {_N} {_N}(?![\w.])')
    while True:                                            # 'X Y Z' 세 수
        m = pat.search(l, i)
        if not m: out += l[i:]; break
        a, b, c = m.group().split(' ')
        if ok(a, c): out += l[i:m.start()]+f'{_f(a, D[0])} {b if b == "0" else _f(b, D[1])} {_f(c, D[2])}'; i = m.end()
        else: out += l[i:m.start()+1]; i = m.start()+1
    out = re.sub(r'(?<!\w)x=(-?\d+),y=(-?\d+),z=(-?\d+)', lambda m: f'x={int(m[1])+D[0]},y={int(m[2])+D[1]},z={int(m[3])+D[2]}' if ok(m[1], m[3]) else m[0], out)
    return re.sub(r'(forceload (?:add|remove)) (\d+) (\d+) (\d+) (\d+)', lambda m: f'{m[1]} {int(m[2])+D[0]} {int(m[3])+D[2]} {int(m[4])+D[0]} {int(m[5])+D[2]}' if ok(m[2], m[3]) else m[0], out)
