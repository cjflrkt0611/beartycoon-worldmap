r"""12-4 준비: 정본 백업(1429) → QA\12-4\srv\world 사본, 데이터팩 새 판 교체, 설치 기록 파일을 지금 정본 것으로. 정본·백업은 읽기만."""
import shutil, hashlib, sys
import os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib12 import *
if WD.exists(): raise SystemExit('이미 있음 ' + str(WD))
SRV.mkdir(parents=True, exist_ok=True)
shutil.copytree(BK, WD)
dp = WD / 'datapacks' / 'bt_place'
assert str(dp).startswith(str(WS)), dp
print('사본 데이터팩(교체 전):', sorted(p.name for p in (WD / 'datapacks').iterdir()))
if dp.exists(): shutil.rmtree(dp)
shutil.copytree(PACK, dp)
src = CANON / 'data' / 'bt_place' / 'command_storage.dat'; dst = WD / 'data' / 'bt_place' / 'command_storage.dat'
h = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()[:16]
print('설치 기록 백업 것', h(dst), '정본 지금 것', h(src))
shutil.copy2(src, dst)
(SRV / 'in').mkdir(exist_ok=True)
for f in ('drv.py', 'cp.txt', 'server.properties'): shutil.copy2(WS / 'Source' / '09-3c_시험' / f, SRV / f)
(SRV / 'eula.txt').write_text('eula=true\n')
print('준비 끝', WD)
