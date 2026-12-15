r"""시험 서버 준비(정본은 읽어서 복사만): python -I -X utf8 서버준비.py 2|5 → 던전길찾기\<N>\서버 (포트 25700+N)
정본 level.dat·data/minecraft·리전 복사 → 칸_<N>.json '후' 를 복사본에 씀 → 시험팩/bt_dungeon 넣음. 서버가 꺼져 있을 때만."""
import os, sys, json, re, shutil
from pathlib import Path
HERE = Path(__file__).resolve().parent; N = int(sys.argv[1]); B = HERE.parent/str(N); R0 = HERE.parents[1]/'던전반복'; OW = 'dimensions/minecraft/overworld'
SAVE = Path(os.path.expandvars(r'%APPDATA%\.minecraft\saves\BearTycoon_W07_건축배치')); SRV = B/'서버'; WD = SRV/'world'
REG = {2: ['r.8.7'], 5: ['r.5.2']}[N]; PORT = 25700+N
SRV.mkdir(exist_ok=True)
if WD.exists(): os.replace(WD, SRV/f'world_전{sum(1 for _ in SRV.glob("world_전*"))+1}')
for s in ('region', 'entities'): (WD/OW/s).mkdir(parents=True)
(WD/'datapacks').mkdir(); shutil.copy2(SAVE/'level.dat', WD/'level.dat'); shutil.copytree(SAVE/'data/minecraft', WD/'data/minecraft')
for r in REG:
    for s in ('region', 'entities'):
        f = SAVE/OW/s/f'{r}.mca'
        if f.exists(): shutil.copy2(f, WD/OW/s/f.name)
shutil.copy2(R0/'서버/cp.txt', SRV/'cp.txt'); (SRV/'eula.txt').write_text('eula=true\n')
p = (R0/'서버/server.properties').read_text(encoding='utf8')
for k, v in {'server-port': str(PORT), 'server-ip': '127.0.0.1', 'online-mode': 'false', 'enforce-secure-profile': 'false', 'network-compression-threshold': '-1', 'allow-flight': 'true', 'gamemode': 'adventure', 'simulation-distance': '6', 'view-distance': '6', 'difficulty': 'peaceful', 'spawn-protection': '0'}.items():
    p = re.sub(rf'(?m)^{k}=.*$', f'{k}={v}', p)
(SRV/'server.properties').write_text(p, encoding='utf8')
os.environ['BT_AR'] = str(WD/OW/'region'); sys.path.insert(0, str(HERE.parents[1]/'던전새')); import _쓰기공용 as w
assert str(w.L.AR).startswith(str(SRV)), w.L.AR
w.WS = SRV/'_쓰기'; w.HERE = SRV/'_쓰기'; w.WS.mkdir(exist_ok=True); w.LOCK = SRV/'_쓰기/잠금.md'; w.LOCK.write_text('', encoding='utf8'); w.game_on = lambda: False
C = json.load(open(B/f'칸_{N}.json', encoding='utf8'))
r = w.apply([{k: c[k] for k in ('x', 'y', 'z', '전', '후')} for c in C], f'시험길{N}', '쓰기', log=lambda *a: None)
print({k: v for k, v in r.items() if k != '건너뜀'}); assert r['건너뜀_수'] == 0 and r['다시읽기_불일치'] == 0
shutil.copytree(B/'시험팩/bt_dungeon', WD/'datapacks/bt_dungeon'); print('준비 끝', SRV, PORT)
