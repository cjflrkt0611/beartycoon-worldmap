import shutil, os
from pathlib import Path
src = Path(os.path.expandvars(r'%APPDATA%\.minecraft\saves\BearTycoon_W07_건축배치'))/'datapacks/bt_place'
dst = Path(r'C:/Users/처리/Desktop/베어타이쿤 월드맵/CLI작업장/백업/14-2/설치팩_전/bt_place')
shutil.copytree(src, dst); print('백업', sum(1 for _ in dst.rglob('*') if _.is_file()), '파일')
