import shutil, os, json
from pathlib import Path
src = Path(os.path.expandvars(r'%APPDATA%\.minecraft\saves\BearTycoon_W07_건축배치'))/'dimensions/minecraft/overworld/region'
dst = Path(r'C:/Users/처리/Desktop/베어타이쿤 월드맵/CLI작업장/월드/정본작업본_14-2길/region')
for f in dst.glob('*.mca'): shutil.copy2(src/f.name, f)
print('되돌림', len(list(dst.glob('*.mca'))))
