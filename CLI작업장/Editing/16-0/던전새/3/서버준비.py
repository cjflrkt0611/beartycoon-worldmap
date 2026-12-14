r"""3호 시험 서버(3\서버, 포트 25633) 준비: 정본 level.dat·data/minecraft·r.7.1·r.8.1(읽어 복사만)에 던전새3_칸.json 을 쓰고, 바탕 팩 + d3 데이터팩.
python -I -X utf8 서버준비.py   (서버가 꺼져 있을 때만. 다시 돌리면 지난 세계는 world_N차 로 옆에 둠)"""
import json, os, re, shutil, subprocess, sys, importlib.util
from pathlib import Path
HERE = Path(__file__).resolve().parent; S = HERE / '서버'; W = S / 'world'; OW = W / 'dimensions/minecraft/overworld'
E = HERE.parents[1]; REF = E / '던전옮김/서버'
SAVE = Path(os.path.expandvars(r'%APPDATA%\.minecraft\saves\BearTycoon_W07_건축배치'))
S.mkdir(exist_ok=True)
if W.exists():
    i = 1
    while (S / f'world_{i}차').exists(): i += 1
    os.replace(W, S / f'world_{i}차')
    if (S / 'out.log').exists(): os.replace(S / 'out.log', S / f'out_{i}차.log')
for p in (OW / 'region', OW / 'entities', W / 'datapacks'): p.mkdir(parents=True, exist_ok=True)
shutil.copy2(SAVE / 'level.dat', W / 'level.dat'); shutil.copytree(SAVE / 'data/minecraft', W / 'data/minecraft')
shutil.copyfile(REF / 'cp.txt', S / 'cp.txt'); (S / 'eula.txt').write_text('eula=true\n')
if not (S / '보고/reports').exists(): shutil.copytree(E / '던전7호/서버/보고/reports', S / '보고/reports', ignore=shutil.ignore_patterns('minecraft', 'biome_parameters'))
t = (REF / 'server.properties').read_text(encoding='utf8'); kv = {'server-port': '25633', 'server-ip': '127.0.0.1', 'online-mode': 'false', 'gamemode': 'adventure', 'force-gamemode': 'true', 'network-compression-threshold': '-1', 'view-distance': '4', 'simulation-distance': '4', 'enforce-secure-profile': 'false', 'white-list': 'false', 'enforce-whitelist': 'false', 'spawn-protection': '0', 'enable-rcon': 'false', 'enable-query': 'false', 'pause-when-empty-seconds': '0', 'allow-flight': 'true', 'difficulty': 'easy', 'spawn-monsters': 'false', 'management-server-enabled': 'false'}
for k, v in kv.items(): t = re.sub(rf'(?m)^{k}=.*$', f'{k}={v}', t) if re.search(rf'(?m)^{k}=', t) else t.rstrip('\n') + f'\n{k}={v}\n'
(S / 'server.properties').write_text(t, encoding='utf8')
for fn in ('r.7.1.mca', 'r.8.1.mca'):
    shutil.copyfile(SAVE / 'dimensions/minecraft/overworld/region' / fn, OW / 'region' / fn)
    if (SAVE / 'dimensions/minecraft/overworld/entities' / fn).exists(): shutil.copyfile(SAVE / 'dimensions/minecraft/overworld/entities' / fn, OW / 'entities' / fn)
# 정본 복사본에 칸 쓰기 전 상태 보존(첫 채우기 전/후 비교용)
shutil.copytree(OW / 'region', S / '_쓰기전_region', dirs_exist_ok=True)
os.environ['BT_AR'] = str(OW / 'region'); spec = importlib.util.spec_from_file_location('w', HERE / '_쓰기공용.py'); w = importlib.util.module_from_spec(spec); spec.loader.exec_module(w)
assert str(w.L.AR).startswith(str(S)), w.L.AR
Q = S / '_쓰기'; Q.mkdir(exist_ok=True); w.WS = Q; w.HERE = Q; w.LOCK = Q / '잠금.md'; w.LOCK.write_text('', encoding='utf8'); w.game_on = lambda: False   # 시험 복사본에만 씀
bk = Q / '백업/16-0/시험3_전/region'
if bk.exists(): shutil.rmtree(bk)
r = w.apply([{k: c[k] for k in ('x', 'y', 'z', '전', '후')} for c in json.load(open(HERE / '던전새3_칸.json', encoding='utf8'))['칸']], '시험3', '쓰기', log=lambda *a: None)
print({k: r[k] for k in ('칸', '씀', '건너뜀_수', '다시읽기_불일치') if k in r}); assert r['건너뜀_수'] == 0 and r.get('다시읽기_불일치', 0) == 0
print(subprocess.run([sys.executable, '-I', '-X', 'utf8', str(HERE / '만들기3.py'), '합치기', str(W / 'datapacks/bt_dungeon')], capture_output=True, text=True, encoding='utf8').stdout)
