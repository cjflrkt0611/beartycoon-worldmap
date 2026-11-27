r"""12-8 준비: 정본 백업(1128_0100) → QA\12-8\srv\world 사본. 정본·백업은 읽기만."""
import shutil, hashlib, sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib12 import *
if WD.exists(): raise SystemExit('이미 있음 ' + str(WD))
SRV.mkdir(parents=True, exist_ok=True); shutil.copytree(BK, WD)
(SRV / 'in').mkdir(exist_ok=True)
for f in ('drv.py', 'cp.txt', 'server.properties'): shutil.copy2(WS / 'Source' / '09-3c_시험' / f, SRV / f)
(SRV / 'eula.txt').write_text('eula=true\n')
# 사본 데이터팩 = 작업장 새 설치팩인지(구조 조각은 gzip 시각 때문에 풀어서 비교)
import gzip
a = {p.relative_to(PACK).as_posix(): p for p in PACK.rglob('*') if p.is_file()}; b = {p.relative_to(PACKE).as_posix(): p for p in PACKE.rglob('*') if p.is_file()}
rd = lambda p: gzip.decompress(p.read_bytes()) if p.suffix == '.nbt' else p.read_bytes()
dif = [k for k in a.keys() & b.keys() if rd(a[k]) != rd(b[k])]
print('사본 데이터팩 파일', len(a), '작업장 설치팩', len(b), '한쪽에만', len(a.keys() ^ b.keys()), '내용 다름', len(dif), dif[:5])
man = json.load(open(PACKE.parent / '목록.json', encoding='utf8')); print('목록', len(man), [(e['n'], e['stem'], e['label'], e['g'], e['W'], e['H'], e['L'], e['hg']) for e in man if e['n'] in ('b222', 'b181', 'b196')])
print('준비 끝', WD, sorted(p.name for p in (WD / 'datapacks').iterdir()))
