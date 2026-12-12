"""시험 서버: python -I -X utf8 서버.py <이름> <포트> <리전,리전…> [칸json …] — 정본은 읽어서 복사만."""
import os, sys, shutil, json; from pathlib import Path
HERE = Path(__file__).resolve().parent; R0 = HERE.parent/'던전반복'; SAVE = Path(os.path.expandvars(r'%APPDATA%\.minecraft\saves\BearTycoon_W07_건축배치')); OW = 'dimensions/minecraft/overworld'
SRV = HERE/sys.argv[1]; WD = SRV/'world'; assert not WD.exists()
for s in ('region', 'entities'): (WD/OW/s).mkdir(parents=True)
(SRV/'in').mkdir(); (WD/'datapacks').mkdir(); shutil.copy2(SAVE/'level.dat', WD/'level.dat'); shutil.copytree(SAVE/'data/minecraft', WD/'data/minecraft')
for r in sys.argv[3].split(','):
    for s in ('region', 'entities'):
        f = SAVE/OW/s/f'r.{r}.mca'
        if f.exists(): shutil.copy2(f, WD/OW/s/f.name)
shutil.copy2(R0/'서버/cp.txt', SRV/'cp.txt'); (SRV/'eula.txt').write_text('eula=true\n')
(SRV/'server.properties').write_text((R0/'서버/server.properties').read_text(encoding='utf8').replace('server-port=25611', f'server-port={sys.argv[2]}'), encoding='utf8')
os.environ['BT_AR'] = str(WD/OW/'region'); sys.path.insert(0, str(HERE)); import _쓰기공용 as w
assert str(w.L.AR).startswith(str(SRV)); w.WS = w.HERE = SRV/'_쓰기'; w.WS.mkdir(); w.LOCK = w.WS/'잠금.md'; w.LOCK.write_text('', encoding='utf8')
for i, f in enumerate(sys.argv[4:]):
    r = w.apply([{k: c[k] for k in ('x', 'y', 'z', '전', '후')} for c in json.load(open(HERE/f, encoding='utf8'))['칸']], f'시험{i}', '쓰기'); assert r['건너뜀_수'] == 0 and r['다시읽기_불일치'] == 0
shutil.copytree(HERE/'bt_dungeon', WD/'datapacks/bt_dungeon'); print('준비 끝')
