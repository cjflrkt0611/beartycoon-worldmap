r"""4호 시험 서버 준비(이 폴더 안 서버\ 만): 정본 level.dat·data/minecraft 복사 + 기준월드 r.3.8(판독 때 정본 복사본)에 던전새4_칸.json 을 씀 + 바탕 팩 + d4.
python -I -X utf8 서버준비4.py   (서버가 꺼져 있을 때만. 다시 돌리면 세계를 처음 것으로 다시 만듦)"""
import os, sys, shutil, json, subprocess
from pathlib import Path
HERE = Path(__file__).resolve().parent; E = HERE.parents[1]; R0 = E / '던전반복'
SAVE = Path(os.path.expandvars(r'%APPDATA%\.minecraft\saves\BearTycoon_W07_건축배치')); OW = 'dimensions/minecraft/overworld'
SRV = HERE / '서버'; WD = SRV / 'world'
if (SRV / 'pid.txt').exists():
    pid = (SRV / 'pid.txt').read_text().strip()
    assert pid not in subprocess.run(['tasklist', '/FI', f'PID eq {pid}', '/NH'], capture_output=True, text=True, encoding='cp949', errors='replace').stdout, '내 서버가 아직 켜져 있음'
if WD.exists(): shutil.rmtree(WD)
for s in ('region', 'entities'): (WD / OW / s).mkdir(parents=True)
(SRV / 'in').mkdir(exist_ok=True); (WD / 'datapacks').mkdir()
shutil.copy2(SAVE / 'level.dat', WD / 'level.dat'); shutil.copytree(SAVE / 'data/minecraft', WD / 'data/minecraft')
for s in ('region', 'entities'):
    f = HERE / '기준월드' / s / 'r.3.8.mca'
    if f.exists(): shutil.copy2(f, WD / OW / s / 'r.3.8.mca')
shutil.copy2(R0 / '서버/cp.txt', SRV / 'cp.txt'); (SRV / 'eula.txt').write_text('eula=true\n')
L = []
OV = {'server-port': '25634', 'server-ip': '127.0.0.1', 'online-mode': 'false', 'enforce-secure-profile': 'false', 'network-compression-threshold': '-1', 'allow-flight': 'true', 'gamemode': 'adventure', 'difficulty': 'peaceful', 'management-server-port': '0', 'enable-rcon': 'false', 'enable-query': 'false'}
for l in (R0 / '서버/server.properties').read_text(encoding='utf8').splitlines():
    k = l.split('=')[0]; L.append(f'{k}={OV.pop(k)}' if k in OV else l)
L += [f'{k}={v}' for k, v in OV.items()]
(SRV / 'server.properties').write_text('\n'.join(L) + '\n', encoding='utf8')
os.environ['BT_AR'] = str(WD / OW / 'region'); sys.path.insert(0, str(HERE.parent)); import _쓰기공용 as w
assert str(w.L.AR).startswith(str(SRV))
w.WS = w.HERE = SRV / '_쓰기'; w.WS.mkdir(exist_ok=True); w.LOCK = w.WS / '잠금.md'; w.LOCK.write_text('', encoding='utf8')
r = w.apply([{k: c[k] for k in ('x', 'y', 'z', '전', '후')} for c in json.load(open(HERE / '던전새4_칸.json', encoding='utf8'))['칸']], '시험4', '쓰기')
assert r['건너뜀_수'] == 0 and r['다시읽기_불일치'] == 0, r
print(subprocess.run([sys.executable, '-I', '-X', 'utf8', str(HERE / '만들기4.py'), '합치기', str(WD / 'datapacks/bt_dungeon')], capture_output=True, text=True, encoding='utf8').stdout)
print('준비 끝', json.dumps({k: v for k, v in r.items() if k != '건너뜀'}, ensure_ascii=False))
