r"""7호 길찾기 시험 서버 준비: 던전길찾기\7\서버\ (포트 25707). 정본은 읽어 복사만.
level.dat·data/minecraft + 정본 r.5.8·r.6.8(지형·개체) → 칸_7.json 을 씀 → 정본 bt_dungeon 복사에서 d7 을 새 것으로, load 의 7호 줄을 공용줄_7 대로.
python -I -X utf8 서버준비7.py  (서버가 꺼져 있을 때만. 있던 세계는 world_N차 로 옆에 둠)"""
import json, os, re, shutil, importlib.util
from pathlib import Path
HERE = Path(__file__).resolve().parent; S = HERE / '서버'; W = S / 'world'; OW = W / 'dimensions/minecraft/overworld'; REF = HERE.parents[1] / '던전새/7/서버'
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
t = (REF / 'server.properties').read_text(encoding='utf8'); t = re.sub(r'(?m)^server-port=.*$', 'server-port=25707', t); (S / 'server.properties').write_text(t, encoding='utf8')
for sub in ('region', 'entities'):
    for r in ('5.8', '6.8'):
        f = SAVE / 'dimensions/minecraft/overworld' / sub / f'r.{r}.mca'
        if f.exists(): shutil.copyfile(f, OW / sub / f.name)
os.environ['BT_AR'] = str(OW / 'region'); spec = importlib.util.spec_from_file_location('w', HERE.parents[1] / '던전새/_쓰기공용.py'); w = importlib.util.module_from_spec(spec); spec.loader.exec_module(w)
assert str(w.L.AR).startswith(str(S)), w.L.AR
Q = S / '_쓰기'; Q.mkdir(exist_ok=True); w.WS = Q; w.HERE = Q; w.LOCK = Q / '잠금.md'; w.LOCK.write_text('', encoding='utf8'); w.game_on = lambda: False   # 시험 복사본에만 씀
r = w.apply([{k: c[k] for k in ('x', 'y', 'z', '전', '후')} for c in json.load(open(HERE / '칸_7.json', encoding='utf8'))['칸']], '시험7길', '쓰기')
assert r['건너뜀_수'] == 0 and r['다시읽기_불일치'] == 0, r
DP = W / 'datapacks/bt_dungeon'; shutil.copytree(SAVE / 'datapacks/bt_dungeon', DP)
FN = DP / 'data/bt_dungeon/function'; shutil.rmtree(FN / 'd7'); shutil.copytree(HERE / 'd7', FN / 'd7')
ld = (FN / 'load.mcfunction').read_text(encoding='utf8'); a = ld.index('# 7호\n'); b = ld.index('# 새 증표로 바꾼 뒤')
(FN / 'load.mcfunction').write_text(ld[:a] + (HERE / 'load7.txt').read_text(encoding='utf8') + ld[b:], encoding='utf8')
print('준비 끝', r['씀'])
