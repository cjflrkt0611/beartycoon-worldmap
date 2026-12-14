r"""시험 서버 5\서버\ 준비(정본은 level.dat·data/minecraft 를 읽어 복사만, 리전은 기준월드 복사본 + 던전새5_칸.json '후', 포트 25635).
python -I -X utf8 서버준비5.py   (다시 돌리면 리전·데이터팩을 처음 것으로. 서버가 꺼져 있을 때만. 옛 세계는 지우지 않고 world_전N 으로 옆에)"""
import os, sys, json, re, shutil, subprocess
from pathlib import Path
HERE = Path(__file__).resolve().parent; R0 = HERE.parents[1] / '던전반복'; OW = 'dimensions/minecraft/overworld'
SAVE = Path(os.path.expandvars(r'%APPDATA%\.minecraft\saves\BearTycoon_W07_건축배치')); SRV = HERE / '서버'; WD = SRV / 'world'; SRV.mkdir(exist_ok=True)
if WD.exists(): os.replace(WD, SRV / f'world_전{sum(1 for _ in SRV.glob("world_전*")) + 1}')
for s in ('region', 'entities'): (WD / OW / s).mkdir(parents=True)
(WD / 'datapacks').mkdir(); shutil.copy2(SAVE / 'level.dat', WD / 'level.dat'); shutil.copytree(SAVE / 'data/minecraft', WD / 'data/minecraft')
shutil.copy2(HERE / '기준월드/region/r.5.2.mca', WD / OW / 'region/r.5.2.mca')
shutil.copy2(R0 / '서버/cp.txt', SRV / 'cp.txt'); (SRV / 'eula.txt').write_text('eula=true\n')
p = (R0 / '서버/server.properties').read_text(encoding='utf8')
for k, v in {'server-port': '25635', 'server-ip': '127.0.0.1', 'online-mode': 'false', 'enforce-secure-profile': 'false', 'network-compression-threshold': '-1', 'allow-flight': 'true', 'gamemode': 'adventure', 'simulation-distance': '5', 'view-distance': '5', 'difficulty': 'peaceful', 'spawn-protection': '0'}.items():
    p = re.sub(rf'(?m)^{k}=.*$', f'{k}={v}', p)
(SRV / 'server.properties').write_text(p, encoding='utf8')
os.environ['BT_AR'] = str(WD / OW / 'region'); sys.path.insert(0, str(HERE.parent)); import _쓰기공용 as w
assert str(w.L.AR).startswith(str(SRV)), w.L.AR
w.WS = SRV / '_쓰기'; w.HERE = SRV / '_쓰기'; w.WS.mkdir(exist_ok=True); w.LOCK = SRV / '_쓰기/잠금.md'; w.LOCK.write_text('', encoding='utf8'); w.game_on = lambda: False
r = w.apply([{k: c[k] for k in ('x', 'y', 'z', '전', '후')} for c in json.load(open(HERE / '던전새5_칸.json', encoding='utf8'))['칸']], '시험새5', '쓰기'); assert r['건너뜀_수'] == 0 and r['다시읽기_불일치'] == 0
print(subprocess.run([sys.executable, '-I', '-X', 'utf8', str(HERE / '만들기새5.py'), '합치기', str(WD / 'datapacks/bt_dungeon')], capture_output=True, text=True, encoding='utf8').stdout)
