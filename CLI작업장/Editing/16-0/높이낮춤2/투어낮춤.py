"""points16.py 모든 점 Y −D, mktour16.py 글 속 상자 좌표 둘 −D. python -I -X utf8 투어낮춤.py <D>"""
import re, sys, shutil
from pathlib import Path
D = int(sys.argv[1]); T = Path(__file__).resolve().parent.parent/'투어'; BK = Path(__file__).resolve().parents[3]/'백업/16-0'
row = re.compile(r"^(\s*\('[^']+', '[^']+', -?\d+, )(-?\d+)(, -?\d+, )", re.M)
p = T/'points16.py'; b = p.read_bytes(); shutil.copy2(p, BK/'points16_높이낮춤2전.py')
s, n = row.subn(lambda m: m[1]+str(int(m[2])-D)+m[3], b.decode('utf8')); p.write_bytes(s.encode('utf8')); print('점', n)
p = T/'mktour16.py'; b = p.read_bytes(); shutil.copy2(p, BK/'mktour16_높이낮춤2전.py'); s = b.decode('utf8'); k = 0
for x, y, z in (('5398', 30, '2561'), ('4751', 74, '1925')):
    a = f'{x} {y} {z}'; assert s.count(a) == 1, a; s = s.replace(a, f'{x} {y-D} {z}'); k += 1
p.write_bytes(s.encode('utf8')); print('mktour 글', k)
