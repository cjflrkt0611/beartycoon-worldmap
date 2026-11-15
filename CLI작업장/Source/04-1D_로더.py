"""04-1D 로더 검사(04-1C_로더.py 와 같음, 0018 리전 9개는 복사하지 않음): 04-1B 로더와 같은 방식(ValidateWorld01.java, 26.2 jar). 작업장 월드에서 필요한 파일만 QA/_로더임시/ 에 복사해 검사하고 지운다.
표본 청크 = r.9.3 에서 백업/04-1C(출발) 와 다른 청크 전부, 팔레트 = 그 청크에 쓰인 블록 상태 전부, 보행 표본 = 새 C 다리 걷는 칸 전부(상판 윗면 높이).
출력: QA/04-1D_26.2_로더.log, QA/04-1D_로더_컴파일.log, QA/04-1D_로더_표본.json
실행: python -I Source/04-1D_로더.py"""
import os, sys, json, shutil, subprocess, zipfile, math
from pathlib import Path
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
from b31_io import payload, parse
ROOT = WS.parent
WORLD = WS/'월드/BearTycoon_W07_6000'; REGION = WORLD/'dimensions/minecraft/overworld/region'
QA = WS/'QA'; ED = WS/'Editing'; TMP = QA/'_로더임시'; BK = WS/'백업/04-1C'
mc = Path.home()/'AppData/Roaming/.minecraft'; ver = mc/'versions/26.2'
jdk = Path.home()/'AppData/Local/Packages/Microsoft.4297127D64EC6_8wekyb3d8bbwe/LocalCache/Local/runtime/java-runtime-epsilon/windows-x64/java-runtime-epsilon/bin'
REGS = ['r.9.3.mca']
if TMP.exists(): shutil.rmtree(TMP)
TMP.mkdir(parents=True)
try:
    mirror = TMP/'W07'
    (mirror/'dimensions/minecraft/overworld/region').mkdir(parents=True)
    shutil.copy2(WORLD/'level.dat', mirror/'level.dat')
    for sub in ('data', 'datapacks', 'dimensions/minecraft/overworld/data'):
        if (WORLD/sub).exists(): shutil.copytree(WORLD/sub, mirror/sub)
    SKIP = {'r.1.4.mca', 'r.2.4.mca', 'r.3.4.mca', 'r.3.5.mca', 'r.7.2.mca', 'r.7.3.mca', 'r.8.3.mca', 'r.9.5.mca', 'r.10.5.mca'}   # 0018 리전: 읽지 않음
    for p in REGION.glob('*.mca'):
        if p.name in SKIP: continue
        shutil.copy2(p, mirror/'dimensions/minecraft/overworld/region'/p.name)
    # 검사기가 144리전 파일을 모두 열므로, 0018 리전 자리에는 작업장 월드 대신 백업/05-0A결과 사본(05-0A 뒤·05-0A2 전)을 넣는다
    ALT = WS/'백업/05-0A결과'
    for rn in sorted(SKIP): shutil.copy2(ALT/rn, mirror/'dimensions/minecraft/overworld/region'/rn)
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
    M = json.loads((ED/'04-1D_다리_meta.json').read_text(encoding='utf8'))
    rows = []
    for x, z, y, isf, rep, s in M['cells']:
        if isf: continue
        top = rep[1]
        rows.append(f'{x+0.5},{z+0.5},{int(math.ceil(top))}\n')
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
    rc = call([jdk/'javac.exe', '-encoding', 'UTF-8', '-cp', cp, '-d', TMP, src], '04-1D_로더_컴파일.log')
    if rc == 0:
        rc = call([jdk/'java.exe', '-Xmx6G', '-Dfile.encoding=UTF-8', '-Djava.library.path='+str(TMP), '-cp', cp, 'ValidateWorld01', mirror, TMP/'walk.csv', TMP/'palette.json', TMP/'chunks.csv'], '04-1D_26.2_로더.log')
    lg = (QA/'04-1D_26.2_로더.log').read_text(encoding='utf8', errors='replace') if (QA/'04-1D_26.2_로더.log').exists() else ''
    nunk = lg.count('Unknown registry key'); nerr = lg.count('/ERROR]')
    (QA/'04-1D_로더_표본.json').write_text(json.dumps(dict(표본청크_바뀐것=len(chunks), 팔레트상태=len(pal), 보행표본=len(rows), 종료코드=rc,
                                                    로그_모르는레지스트리키=nunk, 로그_ERROR줄=nerr, 작업장에서복사안한리전=sorted(SKIP), 그자리에넣은사본='백업/05-0A결과'), ensure_ascii=False), encoding='utf8')
    print('표본청크', len(chunks), '팔레트', len(pal), '보행', len(rows), 'rc', rc, '모르는키', nunk, 'ERROR줄', nerr)
finally:
    shutil.rmtree(TMP, ignore_errors=True)
