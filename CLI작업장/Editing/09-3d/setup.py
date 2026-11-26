r"""09-3d 판 가드 서버 시험 준비(정본은 읽기만).
world: 정본 level.dat·data(+ command_storage = A 교체 전 백업, 예전 기록 32건 slot 있음)·r.6.6·보관 차원 bt_place 전체, 새 데이터팩.
실행: setup.py world | snap <이름> | tools"""
import os, shutil, sys, hashlib, json, glob
from pathlib import Path
WS = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장')
SV = Path(os.path.expandvars(r'%APPDATA%\.minecraft\saves\BearTycoon_W07_건축배치'))
OLDCS = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\output\월드정본\설치도구_교체전_20261126\command_storage.dat')
Q = WS / 'QA' / '09-3d'; srv = Q / 'srv'; wd = srv / 'world'
step = sys.argv[1]
if step == 'tools':
    E = WS / 'Editing'
    for f in ('cmd.py', 'waitlog.py'):
        s = (E / '09-3c' / f).read_text(encoding='utf8').replace(r'QA\09-3c', r'QA\09-3d')
        (E / '09-3d' / f).write_text(s, encoding='utf8')
    print('도구 복사')
if step == 'world':
    if wd.exists(): shutil.rmtree(wd)
    (wd / 'dimensions/minecraft/overworld/region').mkdir(parents=True)
    shutil.copy2(SV / 'level.dat', wd / 'level.dat')
    shutil.copytree(SV / 'data', wd / 'data')
    cs = list((wd / 'data').rglob('command_storage*.dat'))
    print('세계 command_storage', [str(c.relative_to(wd)) for c in cs])
    for c in cs:
        if c.name == 'command_storage.dat' and 'bt_place' in str(c): shutil.copy2(OLDCS, c); print('예전 기록(slot 있음)으로 바꿈', c.relative_to(wd))
    shutil.copy2(SV / 'dimensions/minecraft/overworld/region/r.6.6.mca', wd / 'dimensions/minecraft/overworld/region/r.6.6.mca')
    shutil.copytree(SV / 'dimensions/bt_place', wd / 'dimensions/bt_place')
    for dp in os.listdir(SV / 'datapacks'):
        if dp == 'bt_place': continue
        s = SV / 'datapacks' / dp
        (shutil.copytree if s.is_dir() else shutil.copy2)(s, wd / 'datapacks' / dp)
    shutil.copytree(WS / 'Editing' / '08-0_설치팩' / 'bt_place', wd / 'datapacks' / 'bt_place')
    (srv / 'in').mkdir(parents=True, exist_ok=True)
    for f in ('drv.py', 'cp.txt', 'server.properties'):
        shutil.copy2(WS / 'Source' / '09-3c_시험' / f, srv / f)
    (srv / 'eula.txt').write_text('eula=true\n')
    print('세계 준비 완료', sorted(os.listdir(wd / 'datapacks')))
if step == 'snap':
    name = sys.argv[2]; s = Q / name; s.mkdir(parents=True, exist_ok=True)
    shutil.copy2(wd / 'dimensions/minecraft/overworld/region/r.6.6.mca', s / 'r.6.6.mca')
    h = {}
    for f in sorted(glob.glob(str(wd / 'dimensions/bt_place/*/region/*.mca'))):
        h[os.path.relpath(f, wd)] = hashlib.sha1(open(f, 'rb').read()).hexdigest()
    json.dump(h, open(s / 'undo_hash.json', 'w'), indent=0); print('사본', s, '보관 리전', len(h))
