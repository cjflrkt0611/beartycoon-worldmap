"""2호 시험 서버 준비(정본은 읽어서 복사만): python -I -X utf8 s1_서버.py <폴더이름>
정본 level.dat·data/minecraft·r.8.7(region·entities) 복사 → 던전새2_칸.json 을 복사본에 씀 → 시험팩/bt_dungeon 넣음. 포트 25632."""
import os, sys, shutil, json; from pathlib import Path
HERE = Path(__file__).resolve().parent; E = HERE.parents[1]
SAVE = Path(os.path.expandvars(r'%APPDATA%\.minecraft\saves\BearTycoon_W07_건축배치')); OW = 'dimensions/minecraft/overworld'
SRV = HERE/sys.argv[1]; WD = SRV/'world'; assert not WD.exists()
for s in ('region', 'entities'): (WD/OW/s).mkdir(parents=True)
(SRV/'in').mkdir(); (WD/'datapacks').mkdir(); shutil.copy2(SAVE/'level.dat', WD/'level.dat'); shutil.copytree(SAVE/'data/minecraft', WD/'data/minecraft')
for s in ('region', 'entities'):
    f = SAVE/OW/s/'r.8.7.mca'
    if f.exists(): shutil.copy2(f, WD/OW/s/f.name)
shutil.copy2(E/'던전반복/서버/cp.txt', SRV/'cp.txt'); (SRV/'eula.txt').write_text('eula=true\n')
(SRV/'server.properties').write_text((E/'던전반복/서버/server.properties').read_text(encoding='utf8').replace('server-port=25611', 'server-port=25632').replace('network-compression-threshold=256', 'network-compression-threshold=-1').replace('allow-flight=false', 'allow-flight=true'), encoding='utf8')
os.environ['BT_AR'] = str(WD/OW/'region'); sys.path.insert(0, str(HERE.parent)); import _쓰기공용 as w
assert str(w.L.AR).startswith(str(SRV)); w.WS = w.HERE = SRV/'_쓰기'; w.WS.mkdir(); w.LOCK = w.WS/'잠금.md'; w.LOCK.write_text('', encoding='utf8')
C = json.load(open(HERE/'던전새2_칸.json', encoding='utf8'))['칸']
r = w.apply([{k: c[k] for k in ('x', 'y', 'z', '전', '후')} for c in C], '시험2', '쓰기', log=lambda *a: None)
print({k: v for k, v in r.items() if k != '건너뜀'})
assert r['건너뜀_수'] == 0 and r['다시읽기_불일치'] == 0
shutil.copytree(HERE/'시험팩/bt_dungeon', WD/'datapacks/bt_dungeon'); print('준비 끝', SRV)
