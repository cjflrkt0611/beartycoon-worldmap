"""시험 서버 복사본 준비 + 칸 넣기(정본은 읽기만) + 시험 함수."""
import os, sys, shutil, json, re, subprocess
from pathlib import Path
HERE = Path(__file__).resolve().parent; R0 = HERE.parent/'던전반복'; sys.path.insert(0, str(HERE)); from 옮김 import D1, D2, sh
SAVE = Path(os.path.expandvars(r'%APPDATA%\.minecraft\saves\BearTycoon_W07_건축배치')); OW = 'dimensions/minecraft/overworld'
SRV = HERE/(sys.argv[1] if len(sys.argv) > 1 else '서버'); WD = SRV/'world'; assert not WD.exists()
for s in ('region', 'entities'): (WD/OW/s).mkdir(parents=True)
(SRV/'in').mkdir(); (WD/'datapacks').mkdir(); shutil.copy2(SAVE/'level.dat', WD/'level.dat'); shutil.copytree(SAVE/'data/minecraft', WD/'data/minecraft')
for s in ('region', 'entities'):
    for r in ('r.7.4.mca', 'r.8.7.mca'):
        if (SAVE/OW/s/r).exists(): shutil.copy2(SAVE/OW/s/r, WD/OW/s/r); print(s, r)
shutil.copy2(R0/'서버/cp.txt', SRV/'cp.txt'); (SRV/'eula.txt').write_text('eula=true\n')
(SRV/'server.properties').write_text((R0/'서버/server.properties').read_text(encoding='utf8').replace('server-port=25611', 'server-port=25617'), encoding='utf8')
os.environ['BT_AR'] = str(WD/OW/'region'); sys.path.insert(0, str(HERE.parent/'보정_1212c')); import _쓰기공용 as w
assert str(w.L.AR).startswith(str(SRV)), w.L.AR
w.WS = SRV/'_쓰기'; w.HERE = SRV/'_쓰기'; w.WS.mkdir(); w.LOCK = SRV/'_쓰기/잠금.md'; w.LOCK.write_text('', encoding='utf8')
for no in (1, 2): r = w.apply([{k: c[k] for k in ('x', 'y', 'z', '전', '후')} for c in json.load(open(HERE/f'옮김{no}_칸.json', encoding='utf8'))['칸']], f'시험{no}', '쓰기'); assert r['건너뜀_수'] == 0 and r['다시읽기_불일치'] == 0
shutil.copytree(HERE/'bt_dungeon', WD/'datapacks/bt_dungeon')
# 시험 함수: 옛 시험 스크립트를 이 폴더에서 돌리고 좌표만 옮김
t1 = (R0/'시험1호.py').read_text(encoding='utf8').replace("- 88}", "- 80}"); t1 = re.sub(r"shutil\.copytree\(HERE / 'bt_dungeon', t\)", 'pass', t1).replace("HERE = Path(__file__).resolve().parent; SRV = HERE / (sys.argv[1] if len(sys.argv) > 1 else '서버1')", f"HERE = Path(r'{HERE}'); SRV = Path(r'{SRV}')").replace("if t.exists():", "if False:")
exec(compile(t1, 't1', 'exec'), {'__file__': str(HERE/'x.py'), '__name__': 'x'})
os.replace(SRV/'in/01.txt', SRV/'d1.raw')
F2 = WD/'datapacks/bt_t/data/bt_t/function'; F2.mkdir(parents=True); (WD/'datapacks/bt_t/pack.mcmeta').write_text((WD/'datapacks/bt_t1/pack.mcmeta').read_text())
t2 = (R0/'시험2.py').read_text(encoding='utf8').replace("HERE = Path(__file__).resolve().parent; E = HERE.parent", f"HERE = Path(r'{HERE}'); E = HERE.parent").replace("HERE / '서버", f"Path(r'{SRV.parent}') / '{SRV.name}")
av = sys.argv; sys.argv = ['t', 'raw2', 'setup', 'd2', 'stop']; exec(compile(t2, 't2', 'exec'), {'__file__': 'x', '__name__': 'x'}); sys.argv = av
os.replace(SRV/'in/raw2.txt', SRV/'d2.raw')
for pk, D in (('bt_t1', D1), ('bt_t', D2)):
    for f in (WD/'datapacks'/pk).rglob('*.mcfunction'): f.write_text('\n'.join(sh(l, D) for l in f.read_text(encoding='utf8').splitlines())+'\n', encoding='utf8')
a = [sh(l, D1) for l in (SRV/'d1.raw').read_text(encoding='utf8').splitlines() if l != 'stop']
b = [sh(l, D2) for l in (SRV/'d2.raw').read_text(encoding='utf8').splitlines() if 'fix6' not in l and 'fix2' not in l and 'forceload add 3' not in l and '512 2704' not in l]
pre = ['say AUTOFIRST 시작', 'scoreboard players get #d1_new bt_dg', 'scoreboard players get #d2_new bt_dg', 'forceload add 3650 2469 3722 2532', 'forceload add 4412 3627 4457 3690', '#wait 12', 'scoreboard players get #d1_new bt_dg', 'scoreboard players get #d2_new bt_dg', 'scoreboard players get #d1_count bt_dg', 'data get block 3712 53 2498', 'data get block 4434 57 3665 Items', 'data get block 4436 68 3690 front_text']
(SRV/'in/01.txt').write_text('\n'.join(pre+a+b)+'\n', encoding='utf8'); print('명령', len(pre+a+b)); print('\n'.join(b[:14]))
