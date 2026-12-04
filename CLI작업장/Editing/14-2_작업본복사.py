import shutil, os
from pathlib import Path
src = Path(os.path.expandvars(r'%APPDATA%\.minecraft\saves\BearTycoon_W07_건축배치'))
dst = Path(r'C:/Users/처리/Desktop/베어타이쿤 월드맵/CLI작업장/월드/정본작업본_14-2')
for f in (dst/'region').glob('*.mca'): shutil.copy2(src/'dimensions/minecraft/overworld/region'/f.name, f)
shutil.copy2(src/'data/bt_place/command_storage.dat', dst/'data/bt_place/command_storage.dat')
print('복사', len(list((dst/'region').glob('*.mca'))))
