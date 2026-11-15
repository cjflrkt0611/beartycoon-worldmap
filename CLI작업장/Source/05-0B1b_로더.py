"""05-0B1b 로더 검사(05-0B1_로더.py 복사)(05-0A3_로더.py 복사, 대상·백업·판독 이름만 바꿈): 통합월드_W01/Source/ValidateWorld01.java, 26.2 jar, 읽기만.
작업장 월드 필요한 파일만 QA/_로더임시_05-0B1b/ 에 복사해 검사하고 지운다. r.9.3 은 복사하지 않는다(읽지 않음).
표본 청크 = 이번에 바뀐 청크 전부(백업/05-0B1 과 다른 청크), 팔레트 = 바뀐 청크에 쓰인 블록 상태 전부, 보행 표본 = 바뀐 바닥·덮개 칸 중 2,000개.
출력: QA/05-0B1b_26.2_로더.log, QA/05-0B1b_로더_컴파일.log, QA/05-0B1b_로더_표본.json. 실행: python -I Source/05-0B1b_로더.py"""
import os, sys, json, shutil, subprocess, zipfile
from pathlib import Path
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
import numpy as np
from b31_io import payload, parse
ROOT = WS.parent
WORLD = WS/'월드/BearTycoon_W07_6000'; REGION = WORLD/'dimensions/minecraft/overworld/region'
QA = WS/'QA'; ED = WS/'Editing'; TMP = QA/'_로더임시_05-0B1b'; BK = WS/'백업/05-0B1b'
mc = Path.home()/'AppData/Roaming/.minecraft'; ver = mc/'versions/26.2'
jdk = Path.home()/'AppData/Local/Packages/Microsoft.4297127D64EC6_8wekyb3d8bbwe/LocalCache/Local/runtime/java-runtime-epsilon/windows-x64/java-runtime-epsilon/bin'
BJ = json.loads((QA/'05-0B1b_백업.json').read_text(encoding='utf8'))
if TMP.exists(): shutil.rmtree(TMP)
TMP.mkdir(parents=True)
try:
    mirror = TMP/'W07'
    (mirror/'dimensions/minecraft/overworld/region').mkdir(parents=True)
    shutil.copy2(WORLD/'level.dat', mirror/'level.dat')
    for sub in ('data', 'datapacks', 'dimensions/minecraft/overworld/data'):
        if (WORLD/sub).exists(): shutil.copytree(WORLD/sub, mirror/sub)
    for p in REGION.glob('*.mca'):
        if p.name == 'r.9.3.mca': continue
        shutil.copy2(p, mirror/'dimensions/minecraft/overworld/region'/p.name)
    chunks = []; pal = {}
    for r in BJ['허용리전']:
        rn = r+'.mca'; a = (REGION/rn).read_bytes(); b = (BK/rn).read_bytes()
        rx, rz = map(int, r.split('.')[1:3])
        for i in range(1024):
            pa = payload(a, i); pb = payload(b, i)
            if pa is None: continue
            if pa != pb:
                _, root = parse(pa)
                chunks.append((rx*32+i % 32, rz*32+i//32))
                for s in root['sections'][1][1]:
                    if 'block_states' not in s: continue
                    for e in s['block_states'][1]['palette'][1][1]:
                        nm = e['Name'][1]; pr = {k: v[1] for k, v in e['Properties'][1].items()} if 'Properties' in e else {}
                        pal[nm+json.dumps(pr, sort_keys=True)] = {'Name': nm, **({'Properties': pr} if pr else {})}
    (TMP/'chunks.csv').write_text(''.join(f'{x},{z}\n' for x, z in chunks), encoding='utf8')
    (TMP/'palette.json').write_text(json.dumps(list(pal.values())), encoding='utf8')
    A = np.load(ED/'05-0B1b_전판독.npz'); B = np.load(ED/'05-0B1b_적용후판독.npz')
    na = np.array(json.loads((ED/'05-0B1b_전블록이름.json').read_text(encoding='utf8')), dtype=object)
    nb = np.array(json.loads((ED/'05-0B1b_적용후블록이름.json').read_text(encoding='utf8')), dtype=object)
    chg = (na[A['gid']] != nb[B['gid']]) | (na[A['cov']] != nb[B['cov']])
    g = B['g'].astype(int); top = B['top'].astype(int)
    dbl = np.isin(nb[B['tid']], ['tall_grass', 'large_fern', 'sunflower', 'lilac', 'peony', 'rose_bush'])
    cz, cx = np.nonzero(chg & ((top <= g+1) | ((top == g+2) & dbl)))
    sel = np.random.default_rng(5).choice(len(cz), min(2000, len(cz)), replace=False)
    rows = [f'{cx[i]+0.5},{cz[i]+0.5},{g[cz[i], cx[i]]+1}\n' for i in sel]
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
    a_ = 'for(int[] q:samples){int cx=q[0],cz=q[1];'
    assert a_ in code
    code = code.replace(a_, a_ + 'if(cx/32==9&&cz/32==3){System.out.println("SKIP_R93 "+cx+","+cz);continue;}')
    src = TMP/'ValidateWorld01.java'; src.write_text(code, encoding='utf8')
    def call(args, logname):
        p = subprocess.run([str(a) for a in args], cwd=TMP, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        (QA/logname).write_bytes(p.stdout); print(p.stdout[-1500:].decode('utf8', errors='replace'), flush=True)
        return p.returncode
    rc = call([jdk/'javac.exe', '-encoding', 'UTF-8', '-cp', cp, '-d', TMP, src], '05-0B1b_로더_컴파일.log')
    if rc == 0:
        rc = call([jdk/'java.exe', '-Xmx6G', '-Dfile.encoding=UTF-8', '-Djava.library.path='+str(TMP), '-cp', cp, 'ValidateWorld01', mirror, TMP/'walk.csv', TMP/'palette.json', TMP/'chunks.csv'], '05-0B1b_26.2_로더.log')
    lg = (QA/'05-0B1b_26.2_로더.log').read_text(encoding='utf8', errors='replace') if (QA/'05-0B1b_26.2_로더.log').exists() else ''
    nunk = lg.count('Unknown registry key'); nerr = lg.count('/ERROR]')
    (QA/'05-0B1b_로더_표본.json').write_text(json.dumps(dict(표본청크_바뀐것=len(chunks), 팔레트상태=len(pal), 보행표본=len(rows), 종료코드=rc, 로그_모르는레지스트리키=nunk, 로그_ERROR줄=nerr,
                                                     r93='복사·읽기 안 함'), ensure_ascii=False, indent=1), encoding='utf8')
    print('표본청크', len(chunks), '팔레트', len(pal), '보행', len(rows), 'rc', rc, '모르는키', nunk, 'ERROR줄', nerr)
    if rc != 0 or nunk or nerr: sys.exit(4)
finally:
    shutil.rmtree(TMP, ignore_errors=True)
