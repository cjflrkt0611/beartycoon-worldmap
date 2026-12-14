r"""시험 서버 던전새1\서버\ 준비: 정본 level.dat·data/minecraft(읽어 복사만) + 기준월드 r.7.4 에 던전새1_칸.json 을 쓴 것 + 공용 bt_dungeon(던전옮김)에 d7 을 더한 데이터팩.
python -I -X utf8 서버준비.py   (서버가 꺼져 있을 때만. 다시 돌리면 리전·개체·점수판·데이터팩을 처음 것으로)"""
import json, os, re, shutil, subprocess, sys, importlib.util
from pathlib import Path
HERE = Path(__file__).resolve().parent; S = HERE / '서버'; W = S / 'world'; OW = W / 'dimensions/minecraft/overworld'; REF = HERE.parents[1] / '던전옮김/서버'
SAVE = Path(os.path.expandvars(r'%APPDATA%\.minecraft\saves\BearTycoon_W07_건축배치'))
if W.exists():                                          # 지난 시험 세계는 지우지 않고 옆으로
    i = 1
    while (S / f'world_{i}차').exists(): i += 1
    os.replace(W, S / f'world_{i}차')
    if (S / 'out.log').exists(): os.replace(S / 'out.log', S / f'out_{i}차.log')
for p in (OW / 'region', OW / 'entities', W / 'datapacks', S / 'in'): p.mkdir(parents=True, exist_ok=True)
shutil.copy2(SAVE / 'level.dat', W / 'level.dat'); shutil.copytree(SAVE / 'data/minecraft', W / 'data/minecraft')
shutil.copyfile(REF / 'cp.txt', S / 'cp.txt'); (S / 'eula.txt').write_text('eula=true\n')
t = (REF / 'server.properties').read_text(encoding='utf8'); kv = {'server-port': '25631', 'server-ip': '127.0.0.1', 'online-mode': 'false', 'gamemode': 'adventure', 'network-compression-threshold': '-1', 'view-distance': '4', 'simulation-distance': '4', 'enforce-secure-profile': 'false', 'white-list': 'false', 'enforce-whitelist': 'false', 'spawn-protection': '0', 'enable-rcon': 'false', 'enable-query': 'false', 'pause-when-empty-seconds': '0', 'allow-flight': 'true'}
for k, v in kv.items(): t = re.sub(rf'(?m)^{k}=.*$', f'{k}={v}', t) if re.search(rf'(?m)^{k}=', t) else t.rstrip('\n') + f'\n{k}={v}\n'
(S / 'server.properties').write_text(t, encoding='utf8')
shutil.copyfile(HERE / '기준월드/region/r.7.4.mca', OW / 'region/r.7.4.mca')
os.environ['BT_AR'] = str(OW / 'region'); spec = importlib.util.spec_from_file_location('w', HERE / '_쓰기공용.py'); w = importlib.util.module_from_spec(spec); spec.loader.exec_module(w)
assert str(w.L.AR).startswith(str(S)), w.L.AR
Q = S / '_쓰기'; Q.mkdir(exist_ok=True); w.WS = Q; w.HERE = Q; w.LOCK = Q / '잠금.md'; w.LOCK.write_text('', encoding='utf8'); w.game_on = lambda: False   # 시험 복사본에만 씀
bk = Q / '백업/16-0/시험1_전/region/r.7.4.mca'
if bk.exists(): bk.unlink()
r = w.apply([{k: c[k] for k in ('x', 'y', 'z', '전', '후')} for c in json.load(open(HERE / '던전새1_칸.json', encoding='utf8'))['칸']], '시험1', '쓰기'); assert r['건너뜀_수'] == 0 and r['다시읽기_불일치'] == 0
print(subprocess.run([sys.executable, '-I', '-X', 'utf8', str(HERE / '만들기1.py'), '합치기', str(W / 'datapacks/bt_dungeon')], capture_output=True, text=True, encoding='utf8'))
R7 = HERE.parents[1] / '던전7호/서버/보고/reports'; (S / '보고/reports').mkdir(parents=True, exist_ok=True)
for n in ('packets.json', 'blocks.json', 'registries.json'): shutil.copyfile(R7 / n, S / '보고/reports' / n)
print('준비 끝')
