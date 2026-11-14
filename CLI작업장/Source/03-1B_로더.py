"""03-1B 로더 검사: ..\\통합월드_W07\\QA\\02_26.2_로더.log 와 같은 방식(ValidateWorld01.java, 26.2 jar).
작업장 월드에서 필요한 파일만 QA/_로더임시/ 에 복사해 검사하고, 끝나면 임시 폴더를 지운다. 원본·작업장 월드에는 쓰지 않는다.
표본 청크 = 이번에 바뀐 청크 전부, 보행 표본 = 이번 동선 4개 칸(경사로 벽 칸 제외).
출력: QA/03-1B_26.2_로더.log, QA/03-1B_로더_컴파일.log
실행: python -I Source/03-1B_로더.py"""
import os, sys, json, shutil, subprocess, zipfile
from pathlib import Path
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
import numpy as np
from b31_io import payload, parse, gint
ROOT = WS.parent
WORLD = WS/'월드/BearTycoon_W07_6000'; REGION = WORLD/'dimensions/minecraft/overworld/region'
QA = WS/'QA'; ED = WS/'Editing'; TMP = QA/'_로더임시'
mc = Path.home()/'AppData/Roaming/.minecraft'; ver = mc/'versions/26.2'
jdk = Path.home()/'AppData/Local/Packages/Microsoft.4297127D64EC6_8wekyb3d8bbwe/LocalCache/Local/runtime/java-runtime-epsilon/windows-x64/java-runtime-epsilon/bin'
REC = json.loads((QA/'03-1B_적용_기록.json').read_text(encoding='utf8'))
if TMP.exists(): shutil.rmtree(TMP)
TMP.mkdir(parents=True)
try:
    mirror = TMP/'W07'
    (mirror/'dimensions/minecraft/overworld/region').mkdir(parents=True)
    shutil.copy2(WORLD/'level.dat', mirror/'level.dat')
    for sub in ('data', 'datapacks', 'dimensions/minecraft/overworld/data'):
        if (WORLD/sub).exists(): shutil.copytree(WORLD/sub, mirror/sub)
    regs = set(REC['리전']) | {'r.7.1.mca'}
    for r in regs: shutil.copy2(REGION/r, mirror/'dimensions/minecraft/overworld/region'/r)
    # 표본 청크: 바뀐 청크(백업과 다른 청크)
    chunks = []
    for r in sorted(REC['리전']):
        a = (REGION/r).read_bytes(); b = (WS/'백업/03-1'/r).read_bytes()
        rx, rz = map(int, r.split('.')[1:3])
        for i in range(1024):
            pa = payload(a, i)
            if pa is not None and pa != payload(b, i):
                chunks.append((rx*32+i % 32, rz*32+i//32))
    (TMP/'chunks.csv').write_text(''.join(f'{x},{z}\n' for x, z in chunks), encoding='utf8')
    # 보행 표본
    M = np.load(ED/'03-1B_저장후지도.npz'); WALK = M['WALKA']; TID = M['TIDA']
    KEYS = json.loads((ED/'03-1B_블록번호.json').read_text(encoding='utf8'))
    iswall = np.array([k.split('[')[0].endswith('_wall') for k in KEYS])
    half = np.array([any(t in k.split('[')[0] for t in ('slab', 'stairs', 'fence', 'carpet', 'trapdoor', 'path', 'farmland', 'pane', 'bars')) for k in KEYS])
    DONG = json.loads((ED/'03-1A_동선_9차.json').read_text(encoding='utf8'))
    rows = []; skipped = 0; moved = []
    # 직전 실행에서 실패한 표본만 옮긴다(인자 move=x,z;x,z). 동선 끝점(4772,1565–1566)은 동선 단계에서 이미 (4770,1566)으로 옮김
    ONLY_FAILED = {tuple(map(int, p.split(','))) for a in sys.argv if a.startswith('move=') for p in a[5:].split(';')}
    for r in DONG['동선']:
        for x, zc, _ in r['좌표']:
            if iswall[TID[zc, x]]: skipped += 1; continue
            if half[TID[zc, x]] and ONLY_FAILED and (x, zc) in ONLY_FAILED:
                # 반블록·울타리 등 위에 잡힌 표본은 가까운 온블록 칸(같은 걷는 높이 ±1)으로 옮긴다
                best = None
                for dz in range(-3, 4):
                    for dx in range(-3, 4):
                        q = (x+dx, zc+dz)
                        if not half[TID[q[1], q[0]]] and not iswall[TID[q[1], q[0]]] and abs(int(WALK[q[1], q[0]])-int(WALK[zc, x])) <= 1:
                            dd = abs(dx)+abs(dz)
                            if best is None or dd < best[0]: best = (dd, q)
                if best is None: skipped += 1; continue
                moved.append([x, zc, best[1][0], best[1][1]]); x, zc = best[1]
            rows.append(f'{x+0.5},{zc+0.5},{int(WALK[zc, x])+1}\n')
    (TMP/'walk.csv').write_text(''.join(rows), encoding='utf8')
    pal = []
    for k in KEYS:
        if '[' in k:
            nm, rest = k.split('[', 1); pal.append({'Name': nm, 'Properties': dict(kv.split('=') for kv in rest[:-1].split(','))})
        else: pal.append({'Name': k})
    (TMP/'palette.json').write_text(json.dumps(pal), encoding='utf8')
    libs = []
    for e in json.loads((ver/'26.2.json').read_text())['libraries']:
        jar = mc/'libraries'/e.get('downloads', {}).get('artifact', {}).get('path', '')
        if not jar.is_file(): continue
        if ':natives-' in e['name']:
            if not e['name'].endswith(':natives-windows'): continue
            with zipfile.ZipFile(jar) as zf:
                for n in zf.namelist():
                    if n.lower().endswith('.dll'): (TMP/Path(n).name).write_bytes(zf.read(n))
        libs.append(jar)
    cp = os.pathsep.join(map(str, [TMP, ver/'26.2.jar', *libs]))
    code = (ROOT/'통합월드_W01/Source/ValidateWorld01.java').read_text(encoding='utf8')
    code = code.replace('for(int[] q:samples)', 'samples.clear(); for(String pos:Files.readAllLines(Path.of(args[3]))) {String[] parts=pos.split(","); samples.add(new int[]{Integer.parseInt(parts[0]),Integer.parseInt(parts[1])});} for(int[] q:samples)')
    src = TMP/'ValidateWorld01.java'; src.write_text(code, encoding='utf8')
    def call(args, logname):
        p = subprocess.run([str(a) for a in args], cwd=TMP, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        (QA/logname).write_bytes(p.stdout); print(p.stdout[-1500:].decode('utf8', errors='replace'), flush=True)
        return p.returncode
    rc = call([jdk/'javac.exe', '-encoding', 'UTF-8', '-cp', cp, '-d', TMP, src], '03-1B_로더_컴파일.log')
    if rc == 0:
        rc = call([jdk/'java.exe', '-Xmx4G', '-Dfile.encoding=UTF-8', '-Djava.library.path='+str(TMP), '-cp', cp, 'ValidateWorld01', mirror, TMP/'walk.csv', TMP/'palette.json', TMP/'chunks.csv'], '03-1B_26.2_로더.log')
    (QA/'03-1B_로더_표본.json').write_text(json.dumps(dict(표본청크=len(chunks), 보행표본=len(rows), 벽칸이라_뺀보행표본=skipped, 반블록이라_옮긴표본=moved,
                                                          NW고원_끝점='(4772,1565–1566) 울타리 위 → 동선 끝점을 (4770,1566) 풀 블록으로 옮김', 팔레트상태=len(pal), 종료코드=rc), ensure_ascii=False), encoding='utf8')
    print('표본청크', len(chunks), '보행표본', len(rows), '뺀칸', skipped, 'rc', rc)
finally:
    shutil.rmtree(TMP, ignore_errors=True)
