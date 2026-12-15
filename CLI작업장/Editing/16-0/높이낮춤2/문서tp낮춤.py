"""문서의 /tp 좌표 Y 를 D 만큼 내린다(백업 CLI작업장/백업/16-0/문서_높이낮춤2전/). python -I -X utf8 문서tp낮춤.py <D> <md...>"""
import re, sys, shutil
from pathlib import Path
D = int(sys.argv[1]); BK = Path(__file__).resolve().parents[3]/'백업/16-0/문서_높이낮춤2전'; BK.mkdir(parents=True, exist_ok=True)
TP = re.compile(r'(/tp(?:\s+@[a-z](?:\[[^\]]*\])?)?\s+)(-?\d+(?:\.\d+)?)(\s+)(-?\d+(?:\.\d+)?)(\s+)(-?\d+(?:\.\d+)?)')
def sh(t):
    v = float(t) - D
    return str(int(v)) if '.' not in t else (f'{v:.1f}' if v % 1 == 0 else f'{v:g}')
for f in map(Path, sys.argv[2:]):
    b = f.read_bytes(); s = b.decode('utf8'); n = [0]
    def r(m): n[0] += 1; return m[1]+m[2]+m[3]+sh(m[4])+m[5]+m[6]
    s2 = TP.sub(r, s)
    if not (BK/f.name).exists(): shutil.copy2(f, BK/f.name)
    f.write_bytes(s2.encode('utf8')); print(f.name, '/tp', n[0])
