import shutil, os, json
from pathlib import Path
src = Path(os.path.expandvars(r'%APPDATA%\.minecraft\saves\BearTycoon_W07_건축배치'))/'dimensions/minecraft/overworld/region'
dst = Path(r'C:/Users/처리/Desktop/베어타이쿤 월드맵/CLI작업장/월드/정본작업본_14-2길/region'); dst.mkdir(parents=True, exist_ok=True)
regs = [f"r.{x}.{z}.mca" for x in range(3, 10) for z in range(0, 4) if (src/f"r.{x}.{z}.mca").exists()]
for r in regs: shutil.copy2(src/r, dst/r)
print('복사', len(regs))
