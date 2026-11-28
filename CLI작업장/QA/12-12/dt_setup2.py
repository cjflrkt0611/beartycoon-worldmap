r"""12-12 2차: 시험 서버 한 벌 더 준비(새 판 정션). python -I -X utf8 dt_setup2.py <이름> <포트>"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dt_lib import *
name, port = sys.argv[1], sys.argv[2]; SRC = WS / 'QA' / '11-5' / 'srv'; D = sv(name)
if D.exists(): raise SystemExit('이미 있음 ' + str(D))
wd = D / 'world'; (wd / RG).mkdir(parents=True); (D / 'in').mkdir()
shutil.copy2(BK / 'level.dat', wd / 'level.dat'); shutil.copytree(BK / 'data', wd / 'data')
for r in REGS: shutil.copy2(BK / RG / f'{r}.mca', wd / RG / f'{r}.mca')
(wd / 'datapacks').mkdir()
for p in (BK / 'datapacks').iterdir():
    if p.name != 'bt_place' and p.is_dir(): shutil.copytree(p, wd / 'datapacks' / p.name)
subprocess.run(['cmd', '/c', 'mklink', '/J', str(wd / 'datapacks' / 'bt_place'), str(PACKS['new'])], check=True, capture_output=True)
shutil.copy2(SRC / 'cp.txt', D / 'cp.txt')
sp = (SRC / 'server.properties').read_text(encoding='utf8'); sp = re.sub(r'server-port=\d+', 'server-port=' + port, sp); (D / 'server.properties').write_text(sp, encoding='utf8')
(D / 'eula.txt').write_text('eula=true\n'); print('준비', name, port, (wd / 'datapacks/bt_place/pack.mcmeta').exists())
