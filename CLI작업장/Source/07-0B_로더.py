"""07-0B 로더 검사: 06-9 로더와 같은 방식(ValidateWorld01.java, 26.2 jar) + Check07B.java(엔티티·블록 엔티티 id 레지스트리).
작업장 월드에서 필요한 파일(region 전부 + entities)만 QA/_로더임시/ 에 복사해 검사하고 지운다.
표본 청크 = 바뀐 청크 전부, 팔레트 = 바뀐 청크 블록 상태 전부, 보행 표본 = 학원·바람 높이 바뀐 열 맨 위 + 학원 정문 광장·수도교 상판·안뜰, 바람 광장.
출력: QA/07-0B_26.2_로더.log, QA/07-0B_로더_컴파일.log, QA/07-0B_로더_엔티티.log, QA/07-0B_로더_표본.json
실행: python -I Source/07-0B_로더.py"""
import os, sys, json, shutil, subprocess, zipfile
from pathlib import Path
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
import numpy as np
from b31_io import payload, parse, REG as _R
from b41_vol import load_box
ROOT = WS.parent
WORLD = WS/'월드/BearTycoon_W07_6000'; OW = WORLD/'dimensions/minecraft/overworld'; REGION = OW/'region'
QA = WS/'QA'; ED = WS/'Editing'; TMP = QA/'_로더임시'; BK = WS/'백업/07-0B'
mc = Path.home()/'AppData/Roaming/.minecraft'; ver = mc/'versions/26.2'
jdk = Path.home()/'AppData/Local/Packages/Microsoft.4297127D64EC6_8wekyb3d8bbwe/LocalCache/Local/runtime/java-runtime-epsilon/windows-x64/java-runtime-epsilon/bin'
REGS = [l.strip() for l in (WS/'산출물/07-0B_변경리전.txt').read_text(encoding='utf8').splitlines() if l.strip()]
if TMP.exists(): shutil.rmtree(TMP)
TMP.mkdir(parents=True)
try:
    mirror = TMP/'W07'
    (mirror/'dimensions/minecraft/overworld/region').mkdir(parents=True)
    shutil.copy2(WORLD/'level.dat', mirror/'level.dat')
    for sub in ('data', 'datapacks', 'dimensions/minecraft/overworld/data', 'dimensions/minecraft/overworld/entities'):
        if (WORLD/sub).exists(): shutil.copytree(WORLD/sub, mirror/sub)
    for p in REGION.glob('*.mca'): shutil.copy2(p, mirror/'dimensions/minecraft/overworld/region'/p.name)
    chunks = []; pal = {}; elines = []
    for r in REGS:
        a = (REGION/r).read_bytes(); b = (BK/r).read_bytes()
        rx, rz = map(int, r.split('.')[1:3])
        for i in range(1024):
            pa = payload(a, i)
            if pa is not None and pa != payload(b, i):
                cx, cz = rx*32+i % 32, rz*32+i//32
                chunks.append((cx, cz)); elines.append(f'B,{mirror/"dimensions/minecraft/overworld/region"/r},{cx},{cz}')
                _, root = parse(pa)
                for s in root['sections'][1][1]:
                    if 'block_states' not in s: continue
                    for e in s['block_states'][1]['palette'][1][1]:
                        nm = e['Name'][1]; pr = {k: v[1] for k, v in e['Properties'][1].items()} if 'Properties' in e else {}
                        pal[nm+json.dumps(pr, sort_keys=True)] = {'Name': nm, **({'Properties': pr} if pr else {})}
    for p in (OW/'entities').glob('*.mca'):
        raw = p.read_bytes(); rx, rz = map(int, p.name.split('.')[1:3])
        for i in range(1024):
            if payload(raw, i) is not None: elines.append(f'E,{mirror/"dimensions/minecraft/overworld/entities"/p.name},{rx*32+i % 32},{rz*32+i//32}')
    (TMP/'chunks.csv').write_text(''.join(f'{x},{z}\n' for x, z in chunks), encoding='utf8')
    (TMP/'palette.json').write_text(json.dumps(list(pal.values())), encoding='utf8')
    (TMP/'ent.csv').write_text('\n'.join(elines)+'\n', encoding='utf8')
    rows = []
    PASS_ = ('air', 'cave_air', 'short_grass', 'fern', 'blue_orchid', 'snow', 'moss_carpet')
    cand = []; rng = np.random.default_rng(7)
    H = np.load(ED/'07-0B_검수_높이.npz')
    for (G0, G1, x0, z0) in ((H['G0A'], H['G1A'], 1600, 4160), (H['G0W'], H['G1W'], 4820, 1600)):
        zz, xx = np.nonzero(G1 != G0)
        for i in rng.choice(len(zz), min(1500, len(zz)), replace=False): cand.append((int(xx[i]+x0), int(zz[i]+z0), int(G1[zz[i], xx[i]])+1))
    nskip = 0
    for (x, z, y) in cand:
        V = load_box(x, z, x+1, z+1, y-1, y+2, src=REGION, fallback=None)
        if all(_R.names[V[k, 0, 0]] in PASS_ for k in (1, 2)) and _R.names[V[0, 0, 0]] not in PASS_+('water',): rows.append(f'{x+0.5},{z+0.5},{y}\n')
        else: nskip += 1
        if len(rows) >= 2500: break
    print('보행 표본', len(rows), '뺀 수', nskip)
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
    shutil.copy2(WS/'Source/Check07B.java', TMP/'Check07B.java')
    def call(args, logname):
        p = subprocess.run([str(a) for a in args], cwd=TMP, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        (QA/logname).write_bytes(p.stdout); print(p.stdout[-1500:].decode('utf8', errors='replace'), flush=True)
        return p.returncode
    rc = call([jdk/'javac.exe', '-encoding', 'UTF-8', '-cp', cp, '-d', TMP, src, TMP/'Check07B.java'], '07-0B_로더_컴파일.log')
    rc2 = None
    if rc == 0:
        rc = call([jdk/'java.exe', '-Xmx6G', '-Dfile.encoding=UTF-8', '-Djava.library.path='+str(TMP), '-cp', cp, 'ValidateWorld01', mirror, TMP/'walk.csv', TMP/'palette.json', TMP/'chunks.csv'], '07-0B_26.2_로더.log')
        rc2 = call([jdk/'java.exe', '-Xmx2G', '-Dfile.encoding=UTF-8', '-cp', cp, 'Check07B', TMP/'ent.csv'], '07-0B_로더_엔티티.log')
    lg = (QA/'07-0B_26.2_로더.log').read_text(encoding='utf8', errors='replace') if (QA/'07-0B_26.2_로더.log').exists() else ''
    lg2 = (QA/'07-0B_로더_엔티티.log').read_text(encoding='utf8', errors='replace') if (QA/'07-0B_로더_엔티티.log').exists() else ''
    nunk = lg.count('Unknown registry key')+lg2.count('Unknown registry key'); nerr = lg.count('/ERROR]')
    out = dict(표본청크_바뀐것=len(chunks), 팔레트상태=len(pal), 보행표본=len(rows), 종료코드=rc, 엔티티검사_종료코드=rc2,
               엔티티검사=[l for l in lg2.splitlines() if 'CHECK07B' in l or 'UNKNOWN' in l or 'BAD' in l or 'MISSING' in l][-5:],
               로그_모르는레지스트리키=nunk, 로그_ERROR줄=nerr)
    (QA/'07-0B_로더_표본.json').write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf8')
    print(out)
finally:
    shutil.rmtree(TMP, ignore_errors=True)
