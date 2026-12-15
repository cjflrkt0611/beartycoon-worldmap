r"""16-0 던전길찾기 시험 서버 준비: python -I -X utf8 서버준비.py <N>   (N = 1 또는 6, 포트 25700+N)
<N>/서버/world = 정본 level.dat·data/minecraft(읽어 복사만) + <N>/기준월드 리전(정본 복사본)에 칸_<N>.json 을 씀 + 정본 bt_dungeon 복사본에서 d<N> 을 새 함수로 바꾸고 공용 줄(load·off)을 공용줄 규칙대로 고친 것.
지난 시험 세계가 있으면 world_<i>차 로 옆에 둠."""
import json, os, re, shutil, sys, importlib.util
from pathlib import Path
N = sys.argv[1]; G = Path(__file__).resolve().parents[1]; HERE = G / N; S = HERE / '서버'; W = S / 'world'; OW = W / 'dimensions/minecraft/overworld'
OLD = G.parent / '던전새/1/서버'; SAVE = Path(os.path.expandvars(r'%APPDATA%\.minecraft\saves\BearTycoon_W07_건축배치'))
REG = {'1': ('r.7.4.mca',), '6': ('r.0.5.mca', 'r.1.5.mca')}[N]
if W.exists():
    i = 1
    while (S / f'world_{i}차').exists(): i += 1
    os.replace(W, S / f'world_{i}차')
    if (S / 'out.log').exists(): os.replace(S / 'out.log', S / f'out_{i}차.log')
for p in (OW / 'region', OW / 'entities', W / 'datapacks', S / 'in', S / '보고/reports'): p.mkdir(parents=True, exist_ok=True)
shutil.copy2(SAVE / 'level.dat', W / 'level.dat'); shutil.copytree(SAVE / 'data/minecraft', W / 'data/minecraft')
shutil.copyfile(OLD / 'cp.txt', S / 'cp.txt'); (S / 'eula.txt').write_text('eula=true\n')
for n in ('packets.json', 'blocks.json', 'registries.json'): shutil.copyfile(OLD / '보고/reports' / n, S / '보고/reports' / n)
t = (OLD / 'server.properties').read_text(encoding='utf8'); t = re.sub(r'(?m)^server-port=.*$', f'server-port={25700 + int(N)}', t)
assert '25700' not in t and f'server-port={25700 + int(N)}' in t and 'server-ip=127.0.0.1' in t
(S / 'server.properties').write_text(t, encoding='utf8')
for r in REG:
    for sub in ('region', 'entities'):
        f = HERE / '기준월드' / sub / r
        if f.exists(): shutil.copyfile(f, OW / sub / r)
os.environ['BT_AR'] = str(OW / 'region'); spec = importlib.util.spec_from_file_location('w', G.parent / '던전새/_쓰기공용.py'); w = importlib.util.module_from_spec(spec); spec.loader.exec_module(w)
assert str(w.L.AR).startswith(str(S)), w.L.AR
Q = S / '_쓰기'; Q.mkdir(exist_ok=True); w.WS = Q; w.HERE = Q; w.LOCK = Q / '잠금.md'; w.LOCK.write_text('', encoding='utf8'); w.game_on = lambda: False
bk = Q / f'백업/16-0/시험{N}_전'
if bk.exists(): shutil.rmtree(bk)
r = w.apply(json.load(open(HERE / f'칸_{N}.json', encoding='utf8'))['칸'], f'시험{N}', '쓰기'); assert r['건너뜀_수'] == 0 and r['다시읽기_불일치'] == 0, r
# 데이터팩: 정본 복사 → d<N> 바꿈 → 공용 줄
DP = W / 'datapacks/bt_dungeon'; shutil.copytree(SAVE / 'datapacks/bt_dungeon', DP); F = DP / 'data/bt_dungeon/function'
shutil.rmtree(F / f'd{N}'); shutil.copytree(HERE / f'd{N}', F / f'd{N}')
RULE = json.load(open(HERE / f'공용줄_{N}.json', encoding='utf8'))
for fn, ops in RULE.items():
    L = (F / f'{fn}.mcfunction').read_text(encoding='utf8').splitlines()
    for op in ops:
        if op['할일'] == '뺌': assert op['줄'] in L, op; L.remove(op['줄'])
        elif op['할일'] == '바꿈': assert op['줄'] in L, op; L[L.index(op['줄'])] = op['새줄']
        elif op['할일'] == '뒤에더함': assert op['뒤'] in L, op; i = L.index(op['뒤']); L[i + 1:i + 1] = op['새줄']
    (F / f'{fn}.mcfunction').write_text('\n'.join(L) + '\n', encoding='utf8')
print('준비 끝', S)
