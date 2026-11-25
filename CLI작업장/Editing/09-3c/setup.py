r"""09-3c 준비: 생성기 백업, 시험 세계(세이브에서 읽기만 → QA\09-3c\srv\world), 서버 도구 복사"""
import os, shutil, sys
from pathlib import Path
WS = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장')
step = sys.argv[1] if len(sys.argv) > 1 else 'all'
if step in ('all', 'backup'):
    b = WS / '백업' / '09-3c'; b.mkdir(parents=True, exist_ok=True)
    if not (b / '08-0_설치팩.py').exists():
        shutil.copy2(WS / 'Source' / '08-0_설치팩.py', b / '08-0_설치팩.py'); print('백업 완료')
    else: print('백업 이미 있음(덮어쓰지 않음)')
if step in ('all', 'world'):
    SV = Path(os.path.expandvars(r'%APPDATA%\.minecraft\saves\BearTycoon_W07_건축배치'))
    srv = WS / 'QA' / '09-3c' / 'srv'; wd = srv / 'world'
    if wd.exists(): shutil.rmtree(wd)
    (wd / 'dimensions/minecraft/overworld/region').mkdir(parents=True)
    shutil.copy2(SV / 'level.dat', wd / 'level.dat')
    shutil.copytree(SV / 'data', wd / 'data')
    shutil.copy2(SV / 'dimensions/minecraft/overworld/region/r.6.6.mca', wd / 'dimensions/minecraft/overworld/region/r.6.6.mca')
    (srv / 'in').mkdir(exist_ok=True)
    for f in ('drv.py', 'cp.txt', 'server.properties'):
        shutil.copy2(WS / 'Source' / '09-3c_시험' / f, srv / f)
    (srv / 'eula.txt').write_text('eula=true\n')
    # 데이터팩
    dp = wd / 'datapacks' / 'bt_place'
    shutil.copytree(WS / 'Editing' / '08-0_설치팩' / 'bt_place', dp)
    # 원본 리전 사본(비교 기준)
    s0 = WS / 'QA' / '09-3c' / 'snap0'; s0.mkdir(parents=True, exist_ok=True)
    shutil.copy2(SV / 'dimensions/minecraft/overworld/region/r.6.6.mca', s0 / 'r.6.6.mca')
    print('세계 준비 완료', sorted(os.listdir(SV / 'data'))[:20])
if step == 'snap':
    name = sys.argv[2]
    s = WS / 'QA' / '09-3c' / name; s.mkdir(parents=True, exist_ok=True)
    shutil.copy2(WS / 'QA/09-3c/srv/world/dimensions/minecraft/overworld/region/r.6.6.mca', s / 'r.6.6.mca'); print('사본', s)
if step == 'pack':
    dp = WS / 'QA/09-3c/srv/world/datapacks/bt_place'
    if dp.exists(): shutil.rmtree(dp)
    shutil.copytree(WS / 'Editing' / '08-0_설치팩' / 'bt_place', dp); print('데이터팩 교체')
