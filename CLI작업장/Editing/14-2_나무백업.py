import shutil, os, json, hashlib
from pathlib import Path
R = Path(os.path.expandvars(r'%APPDATA%\.minecraft\saves\BearTycoon_W07_건축배치'))/'dimensions/minecraft/overworld/region'
B = Path(r'C:/Users/처리/Desktop/베어타이쿤 월드맵/CLI작업장/백업/14-2/정본_나무전/region'); B.mkdir(parents=True, exist_ok=False)
regs = json.load(open(r'C:/Users/처리/Desktop/베어타이쿤 월드맵/CLI작업장/QA/14-2/나무_plan_작업본.json', encoding='utf8'))['통계']['바뀐리전']
for r in regs: shutil.copy2(R/r, B/r)
print('백업', len(regs), all(hashlib.md5((R/r).read_bytes()).digest() == hashlib.md5((B/r).read_bytes()).digest() for r in regs))
