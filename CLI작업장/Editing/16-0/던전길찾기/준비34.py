r"""3·4호 시험 서버 준비(그 호 폴더 <N>/서버 만): python -I -X utf8 준비.py <N>
정본 level.dat·data/minecraft 복사 + <N>/기준월드(판독 때 정본 리전 복사본) + 칸_<N>.json 씀 + 정본 bt_dungeon 복사 → d<N> 바꾸고 공용 줄(load·off) 고침.
포트 = 25700 + N. 서버가 꺼져 있을 때만(다시 돌리면 세계를 처음 것으로 다시 만듦)."""
import os, sys, shutil, json, subprocess
from pathlib import Path
N = sys.argv[1]; assert N in ('3', '4')
HERE = Path(__file__).resolve().parent; D = HERE / N; E = HERE.parent
SAVE = Path(os.path.expandvars(r'%APPDATA%\.minecraft\saves\BearTycoon_W07_건축배치')); OW = 'dimensions/minecraft/overworld'
SRV = D / '서버'; WD = SRV / 'world'
if (SRV / 'pid.txt').exists():
    pid = (SRV / 'pid.txt').read_text().strip()
    assert f' {pid} ' not in subprocess.run(['tasklist', '/FI', f'PID eq {pid}', '/NH'], capture_output=True, text=True, encoding='cp949', errors='replace').stdout, '내 서버가 아직 켜져 있음'
if WD.exists(): shutil.rmtree(WD)
for s in ('region', 'entities'): (WD / OW / s).mkdir(parents=True)
(SRV / 'in').mkdir(exist_ok=True); (WD / 'datapacks').mkdir()
shutil.copy2(SAVE / 'level.dat', WD / 'level.dat'); shutil.copytree(SAVE / 'data/minecraft', WD / 'data/minecraft')
for s in ('region', 'entities'):
    for f in (D / '기준월드' / s).glob('*.mca'): shutil.copy2(f, WD / OW / s / f.name)
R0 = E / '던전반복'
shutil.copy2(R0 / '서버/cp.txt', SRV / 'cp.txt'); (SRV / 'eula.txt').write_text('eula=true\n')
L = []; OV = {'server-port': str(25700 + int(N)), 'server-ip': '127.0.0.1', 'online-mode': 'false', 'enforce-secure-profile': 'false', 'network-compression-threshold': '-1', 'allow-flight': 'true',
              'gamemode': 'adventure', 'difficulty': 'peaceful', 'management-server-port': '0', 'management-server-enabled': 'false', 'enable-rcon': 'false', 'enable-query': 'false', 'spawn-protection': '0'}
for l in (R0 / '서버/server.properties').read_text(encoding='utf8').splitlines():
    k = l.split('=')[0]; L.append(f'{k}={OV.pop(k)}' if k in OV else l)
L += [f'{k}={v}' for k, v in OV.items()]
(SRV / 'server.properties').write_text('\n'.join(L) + '\n', encoding='utf8')
os.environ['BT_AR'] = str(WD / OW / 'region'); sys.path.insert(0, str(E / '던전새')); import _쓰기공용 as w
assert str(w.L.AR).startswith(str(SRV))
w.WS = w.HERE = SRV / '_쓰기'; w.WS.mkdir(exist_ok=True); w.LOCK = w.WS / '잠금.md'; w.LOCK.write_text('', encoding='utf8')
cells = json.load(open(D / f'칸_{N}.json', encoding='utf8'))
r = w.apply([{k: c[k] for k in ('x', 'y', 'z', '전', '후')} for c in cells], f'길찾기{N}', '쓰기')
assert r['건너뜀_수'] == 0 and r['다시읽기_불일치'] == 0, r
# 데이터팩: 정본 복사 → d<N> 바꿈 → 공용 줄
PK = WD / 'datapacks/bt_dungeon'; shutil.copytree(SAVE / 'datapacks/bt_dungeon', PK)
F = PK / 'data/bt_dungeon/function'; shutil.rmtree(F / f'd{N}'); shutil.copytree(D / f'd{N}', F / f'd{N}')
sys.path.insert(0, str(HERE)); import 공용줄34 as 공용줄
공용줄.고침(F, N)
print('준비 끝', json.dumps({k: v for k, v in r.items() if k != '건너뜀'}, ensure_ascii=False))
