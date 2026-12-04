import shutil, os
from pathlib import Path
src = Path(os.path.expandvars(r'%APPDATA%\.minecraft\saves\BearTycoon_W07_건축배치'))/'dimensions/minecraft/overworld/region'
dst = Path(r'C:/Users/처리/Desktop/베어타이쿤 월드맵/CLI작업장/월드/정본작업본_14-2길/region')
n = 0
for x in range(2, 11):
    for z in range(0, 5):
        f = f'r.{x}.{z}.mca'
        if (src/f).exists() and not (dst/f).exists(): shutil.copy2(src/f, dst/f); n += 1
print('보탬', n)
