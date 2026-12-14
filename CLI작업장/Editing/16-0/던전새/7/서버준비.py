r"""시험 서버 던전새\7\서버\ 준비: 정본 level.dat·data/minecraft(읽어 복사만) + 기준월드 r.5.8 에 던전새7_칸.json 을 쓴 것 + 바탕 bt_dungeon 에 d7 을 더한 데이터팩.
python -I -X utf8 서버준비.py   (서버가 꺼져 있을 때만. 다시 돌리면 지난 세계를 world_N차 로 옆에 두고 새로 만듦). 포트 25637."""
import json, os, re, shutil, subprocess, sys, importlib.util
from pathlib import Path
HERE = Path(__file__).resolve().parent; S = HERE / '서버'; W = S / 'world'; OW = W / 'dimensions/minecraft/overworld'; REF = HERE.parents[1] / '던전옮김/서버'
SAVE = Path(os.path.expandvars(r'%APPDATA%\.minecraft\saves\BearTycoon_W07_건축배치'))
S.mkdir(exist_ok=True)
if W.exists():
    i = 1
    while (S / f'world_{i}차').exists(): i += 1
    os.replace(W, S / f'world_{i}차')
    if (S / 'out.log').exists(): os.replace(S / 'out.log', S / f'out_{i}차.log')
for p in (OW / 'region', OW / 'entities', W / 'datapacks', S / 'in'): p.mkdir(parents=True, exist_ok=True)
shutil.copy2(SAVE / 'level.dat', W / 'level.dat'); shutil.copytree(SAVE / 'data/minecraft', W / 'data/minecraft')
shutil.copyfile(REF / 'cp.txt', S / 'cp.txt'); (S / 'eula.txt').write_text('eula=true\n')
t = (REF / 'server.properties').read_text(encoding='utf8'); kv = {'server-port': '25637', 'server-ip': '127.0.0.1', 'online-mode': 'false', 'gamemode': 'adventure', 'network-compression-threshold': '-1', 'view-distance': '4', 'simulation-distance': '4', 'enforce-secure-profile': 'false', 'white-list': 'false', 'enforce-whitelist': 'false', 'spawn-protection': '0', 'enable-rcon': 'false', 'enable-query': 'false', 'pause-when-empty-seconds': '0', 'allow-flight': 'true', 'difficulty': 'peaceful', 'spawn-monsters': 'false', 'force-gamemode': 'true'}
for k, v in kv.items(): t = re.sub(rf'(?m)^{k}=.*$', f'{k}={v}', t) if re.search(rf'(?m)^{k}=', t) else t.rstrip('\n') + f'\n{k}={v}\n'
(S / 'server.properties').write_text(t, encoding='utf8')
shutil.copyfile(HERE / '기준월드/region/r.5.8.mca', OW / 'region/r.5.8.mca')
if (SAVE / 'dimensions/minecraft/overworld/entities/r.5.8.mca').exists(): shutil.copyfile(SAVE / 'dimensions/minecraft/overworld/entities/r.5.8.mca', OW / 'entities/r.5.8.mca')   # 옛 7호 수레 등(읽어 복사만)
os.environ['BT_AR'] = str(OW / 'region'); spec = importlib.util.spec_from_file_location('w', HERE.parent / '_쓰기공용.py'); w = importlib.util.module_from_spec(spec); spec.loader.exec_module(w)
assert str(w.L.AR).startswith(str(S)), w.L.AR
Q = S / '_쓰기'; Q.mkdir(exist_ok=True); w.WS = Q; w.HERE = Q; w.LOCK = Q / '잠금.md'; w.LOCK.write_text('', encoding='utf8'); w.game_on = lambda: False   # 시험 복사본에만 씀
r = w.apply([{k: c[k] for k in ('x', 'y', 'z', '전', '후')} for c in json.load(open(HERE / '던전새7_칸.json', encoding='utf8'))['칸']], '시험7새', '쓰기'); assert r['건너뜀_수'] == 0 and r['다시읽기_불일치'] == 0, r
print(subprocess.run([sys.executable, '-I', '-X', 'utf8', str(HERE / '만들기7.py'), '합치기', str(W / 'datapacks/bt_dungeon')], capture_output=True, text=True, encoding='utf8'))
