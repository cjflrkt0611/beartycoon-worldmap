r"""12-12 시험 서버 두 벌 준비: 정본 백업(2014)에서 level.dat·data·리전 4개만 복사, 데이터팩 bt_place는 정션(읽기만)으로 건다.
python -I -X utf8 dt_setup.py"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dt_lib import *
SRC = WS / 'QA' / '11-5' / 'srv'
for name in ('old', 'new'):
    D = sv(name)
    if D.exists(): print('이미 있음', D); continue
    wd = D / 'world'; (wd / RG).mkdir(parents=True); (D / 'in').mkdir()
    shutil.copy2(BK / 'level.dat', wd / 'level.dat'); shutil.copytree(BK / 'data', wd / 'data')
    for r in REGS: shutil.copy2(BK / RG / f'{r}.mca', wd / RG / f'{r}.mca')
    (wd / 'datapacks').mkdir()
    for p in (BK / 'datapacks').iterdir():
        if p.name != 'bt_place' and p.is_dir(): shutil.copytree(p, wd / 'datapacks' / p.name)
    subprocess.run(['cmd', '/c', 'mklink', '/J', str(wd / 'datapacks' / 'bt_place'), str(PACKS[name])], check=True, capture_output=True)
    for f in ('cp.txt', 'server.properties'): shutil.copy2(SRC / f, D / f)
    (D / 'eula.txt').write_text('eula=true\n')
    print('준비', name, sorted(p.name for p in (wd / 'datapacks').iterdir()), 'pack.mcmeta 보임' if (wd / 'datapacks/bt_place/pack.mcmeta').exists() else '정션 실패')
print(open(SRC / 'server.properties').read().count('server-port'), [l for l in open(SRC / 'server.properties').read().splitlines() if 'port' in l or 'tick' in l or 'distance' in l])
