import shutil, os, json, hashlib
from pathlib import Path
AW = Path(os.path.expandvars(r'%APPDATA%\.minecraft\saves\BearTycoon_W07_건축배치')); R = AW/'dimensions/minecraft/overworld/region'
B = Path(r'C:/Users/처리/Desktop/베어타이쿤 월드맵/CLI작업장/백업/14-2/정본_바람길전'); (B/'region').mkdir(parents=True, exist_ok=False)
regs = sorted(set([f'r.{x}.{z}.mca' for x in (8, 9, 10) for z in (2, 3, 4)] + json.load(open(r'C:/Users/처리/Desktop/베어타이쿤 월드맵/CLI작업장/QA/14-2/길적용_plan.json', encoding='utf8'))['바뀐리전']))
for r in regs: shutil.copy2(R/r, B/'region'/r)
shutil.copy2(AW/'data/bt_place/command_storage.dat', B/'command_storage.dat')
ok = all(hashlib.md5((R/r).read_bytes()).digest() == hashlib.md5((B/'region'/r).read_bytes()).digest() for r in regs)
print('백업', len(regs), '리전 + 설치 기록, 같음', ok, regs)
