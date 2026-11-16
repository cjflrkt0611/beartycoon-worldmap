"""06-9 로더 검사: 04-1B·06-7 로더와 같은 방식(ValidateWorld01.java, 26.2 jar). 작업장 월드에서 필요한 파일만 QA/_로더임시/ 에 복사해 검사하고 지운다.
표본 청크 = 바뀐 청크 전부(바이옴만 바뀐 화산 청크 포함), 팔레트 = 바뀐 청크 블록 상태 전부, 보행 표본 = 쌍둥이산·설산 A 바뀐 열 맨 위 + 선인장 4곳 둘레.
출력: QA/06-9_26.2_로더.log, QA/06-9_로더_컴파일.log, QA/06-9_로더_표본.json
실행: python -I Source/06-9_로더.py"""
import os, sys, json, shutil, subprocess, zipfile
from pathlib import Path
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
import numpy as np
from b31_io import payload, parse
ROOT = WS.parent
WORLD = WS/'월드/BearTycoon_W07_6000'; REGION = WORLD/'dimensions/minecraft/overworld/region'
QA = WS/'QA'; ED = WS/'Editing'; TMP = QA/'_로더임시'; BK = WS/'백업/06-9'
mc = Path.home()/'AppData/Roaming/.minecraft'; ver = mc/'versions/26.2'
jdk = Path.home()/'AppData/Local/Packages/Microsoft.4297127D64EC6_8wekyb3d8bbwe/LocalCache/Local/runtime/java-runtime-epsilon/windows-x64/java-runtime-epsilon/bin'
REGS = [l.strip() for l in (WS/'산출물/06-9_변경리전.txt').read_text(encoding='utf8').splitlines() if l.strip()]
if TMP.exists(): shutil.rmtree(TMP)
TMP.mkdir(parents=True)
try:
    mirror = TMP/'W07'
    (mirror/'dimensions/minecraft/overworld/region').mkdir(parents=True)
    shutil.copy2(WORLD/'level.dat', mirror/'level.dat')
    for sub in ('data', 'datapacks', 'dimensions/minecraft/overworld/data'):
        if (WORLD/sub).exists(): shutil.copytree(WORLD/sub, mirror/sub)
    for p in REGION.glob('*.mca'): shutil.copy2(p, mirror/'dimensions/minecraft/overworld/region'/p.name)
    chunks = []; pal = {}
    for r in REGS:
        a = (REGION/r).read_bytes(); b = (BK/r).read_bytes()
        rx, rz = map(int, r.split('.')[1:3])
        for i in range(1024):
            pa = payload(a, i)
            if pa is not None and pa != payload(b, i):
                chunks.append((rx*32+i % 32, rz*32+i//32))
                _, root = parse(pa)
                for s in root['sections'][1][1]:
                    if 'block_states' not in s: continue
                    for e in s['block_states'][1]['palette'][1][1]:
                        nm = e['Name'][1]; pr = {k: v[1] for k, v in e['Properties'][1].items()} if 'Properties' in e else {}
                        pal[nm+json.dumps(pr, sort_keys=True)] = {'Name': nm, **({'Properties': pr} if pr else {})}
    (TMP/'chunks.csv').write_text(''.join(f'{x},{z}\n' for x, z in chunks), encoding='utf8')
    (TMP/'palette.json').write_text(json.dumps(list(pal.values())), encoding='utf8')
    rows = []
    from b41_vol import load_box
    from b31_io import REG as _R
    PASS_ = ('air', 'cave_air', 'short_grass', 'short_dry_grass', 'tall_dry_grass', 'dead_bush', 'snow')
    cand = []
    rng = np.random.default_rng(9)
    Z = np.load(ED/'06-9_편집_쌍둥이.npz', allow_pickle=True)
    H1 = Z['H1']; H0 = Z['H0']; bx = Z['box']
    zz, xx = np.nonzero(H1 != H0)
    for i in rng.choice(len(zz), min(1400, len(zz)), replace=False): cand.append((int(xx[i]+bx[0]), int(zz[i]+bx[1]), int(H1[zz[i], xx[i]])+1))
    D = np.load(ED/'06-9_설산_설계.npz', allow_pickle=True); w = D['창']
    zz, xx = np.nonzero(D['MOD'])
    for i in rng.choice(len(zz), min(1400, len(zz)), replace=False): cand.append((int(xx[i]+w[0]), int(zz[i]+w[1]), int(D['new'][zz[i], xx[i]])+1))
    J = json.loads((QA/'06-8_선인장조형_설계.json').read_text(encoding='utf8'))['목록']
    for c in J:
        if c.get('번호') not in (4, 6, 9, 16) or '새중심' not in c: continue
        x, y, z = c['새중심']
        for dx in range(-9, 10, 3):
            for dz in range(-9, 10, 3):
                for yy in range(y-3, y+4): cand.append((x+dx, z+dz, yy))
    nskip = 0
    for (x, z, y) in cand:
        V = load_box(x, z, x+1, z+1, y-1, y+2, src=REGION, fallback=None)
        if all(_R.names[V[k, 0, 0]] in PASS_ for k in (1, 2)) and _R.names[V[0, 0, 0]] not in PASS_+('water',): rows.append(f'{x+0.5},{z+0.5},{y}\n')
        else: nskip += 1
        if len(rows) >= 3000: break
    print('보행 표본 뺀 수', nskip)
    (TMP/'walk.csv').write_text(''.join(rows), encoding='utf8')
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
    code = code.replace('for(int[] q:samples)', 'for(String pos:Files.readAllLines(Path.of(args[3]))) {String[] parts=pos.split(","); samples.add(new int[]{Integer.parseInt(parts[0]),Integer.parseInt(parts[1])});} for(int[] q:samples)')
    src = TMP/'ValidateWorld01.java'; src.write_text(code, encoding='utf8')
    def call(args, logname):
        p = subprocess.run([str(a) for a in args], cwd=TMP, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        (QA/logname).write_bytes(p.stdout); print(p.stdout[-1800:].decode('utf8', errors='replace'), flush=True)
        return p.returncode
    rc = call([jdk/'javac.exe', '-encoding', 'UTF-8', '-cp', cp, '-d', TMP, src], '06-9_로더_컴파일.log')
    if rc == 0:
        rc = call([jdk/'java.exe', '-Xmx6G', '-Dfile.encoding=UTF-8', '-Djava.library.path='+str(TMP), '-cp', cp, 'ValidateWorld01', mirror, TMP/'walk.csv', TMP/'palette.json', TMP/'chunks.csv'], '06-9_26.2_로더.log')
    lg = (QA/'06-9_26.2_로더.log').read_text(encoding='utf8', errors='replace') if (QA/'06-9_26.2_로더.log').exists() else ''
    nunk = lg.count('Unknown registry key'); nerr = lg.count('/ERROR]')
    (QA/'06-9_로더_표본.json').write_text(json.dumps(dict(표본청크_바뀐것=len(chunks), 팔레트상태=len(pal), 보행표본=len(rows), 종료코드=rc,
                                                    로그_모르는레지스트리키=nunk, 로그_ERROR줄=nerr), ensure_ascii=False), encoding='utf8')
    print('표본청크', len(chunks), '팔레트', len(pal), '보행', len(rows), 'rc', rc, '모르는키', nunk, 'ERROR줄', nerr)
finally:
    shutil.rmtree(TMP, ignore_errors=True)
