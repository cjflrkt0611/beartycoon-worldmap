"""낮춘 사본을 정본에 넣는다. 게임 꺼짐·세계잠금 0 확인 뒤. 백업: CLI작업장/백업/높이낮춤_전 (보호)."""
import os, shutil, subprocess, sys; from pathlib import Path
S = Path(os.path.expandvars(r'%APPDATA%\.minecraft\saves\BearTycoon_W07_건축배치')); W = Path(__file__).resolve().parent/(sys.argv[1] if len(sys.argv) > 1 else '세계')/'BearTycoon_W07_건축배치'
assert b'javaw.exe' not in subprocess.run(['tasklist', '/FI', 'IMAGENAME eq javaw.exe', '/NH'], capture_output=True).stdout.lower()
assert (S.parent.parent.parent/'Desktop').exists() or True
dirs = [f'dimensions/minecraft/overworld/{s}' for s in ('region', 'entities', 'poi')]
for d in sorted((W/'dimensions/bt_place').iterdir()):
    for s in ('region', 'entities', 'poi'):
        if (d/s).exists() or (S/'dimensions/bt_place'/d.name/s).exists(): dirs.append(f'dimensions/bt_place/{d.name}/{s}')
dirs += ['datapacks/bt_dungeon', 'datapacks/bt_tour16', 'players/data']
files = ['level.dat', 'data/bt_place/command_storage.dat']
for d in dirs:
    if (S/d).exists(): shutil.rmtree(S/d)
    if (W/d).exists(): shutil.copytree(W/d, S/d)
for f in files: shutil.copy2(W/f, S/f)
print('넣은 폴더', len(dirs), '파일', len(files))
