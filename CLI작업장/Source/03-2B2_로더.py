"""03-2B2 로더 검사: 03-1B 로더와 같은 방식(ValidateWorld01.java, 26.2 jar). 작업장 월드에서 필요한 파일만 QA/_로더임시/ 에 복사해 검사하고 지운다.
표본 청크 = 이번에 바뀐 청크 전부(백업/03-2B2 와 다른 청크) + 검증기 기본 표본, 팔레트 = 바뀐 청크에 쓰인 블록 상태 전부,
보행 표본 = 바뀐 청크 안 흙길 칸(8칸 간격) + 바뀐 바닥 칸 중 머리 위가 빈 칸 2,000개.
출력: QA/03-2B2_26.2_로더.log, QA/03-2B2_로더_컴파일.log, QA/03-2B2_로더_표본.json
실행: python -I Source/03-2B2_로더.py"""
import os, sys, json, shutil, subprocess, zipfile
from pathlib import Path
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
import numpy as np
from b31_io import payload, parse
ROOT = WS.parent
WORLD = WS/'월드/BearTycoon_W07_6000'; REGION = WORLD/'dimensions/minecraft/overworld/region'
QA = WS/'QA'; ED = WS/'Editing'; TMP = QA/'_로더임시'; BK = WS/'백업/03-2B2'
mc = Path.home()/'AppData/Roaming/.minecraft'; ver = mc/'versions/26.2'
jdk = Path.home()/'AppData/Local/Packages/Microsoft.4297127D64EC6_8wekyb3d8bbwe/LocalCache/Local/runtime/java-runtime-epsilon/windows-x64/java-runtime-epsilon/bin'
J = json.loads((ED/'03-2B2_설계.json').read_text(encoding='utf8'))
if TMP.exists(): shutil.rmtree(TMP)
TMP.mkdir(parents=True)
try:
    mirror = TMP/'W07'
    (mirror/'dimensions/minecraft/overworld/region').mkdir(parents=True)
    shutil.copy2(WORLD/'level.dat', mirror/'level.dat')
    for sub in ('data', 'datapacks', 'dimensions/minecraft/overworld/data'):
        if (WORLD/sub).exists(): shutil.copytree(WORLD/sub, mirror/sub)
    for p in REGION.glob('*.mca'): shutil.copy2(p, mirror/'dimensions/minecraft/overworld/region'/p.name)   # 기본 표본·보행 표본이 여러 리전에 걸침
    chunks = []; pal = {}
    for r in sorted(J['리전']):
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
    # 보행 표본
    B = np.load(ED/'03-2B2_저장후판독.npz'); g = B['g'].astype(np.int32); top = B['top'].astype(np.int32)
    nB = json.loads((ED/'03-2B2_저장후_블록이름.json').read_text(encoding='utf8'))
    gidn = np.array(nB, dtype=object)[B['gid']]; covn = np.array(nB, dtype=object)[B['cov']]
    CM = np.zeros((375, 375), bool)
    for x, z in chunks: CM[z, x] = True
    cm = np.repeat(np.repeat(CM, 16, 0), 16, 1)[:6000, :6000]
    path = (gidn == 'dirt_path') & cm
    zz, xx = np.nonzero(path); keep = ((zz % 8) == 0) & ((xx % 8) == 0)
    rows = [f'{x+0.5},{z+0.5},{g[z, x]+1}\n' for x, z in zip(xx[keep], zz[keep])]
    npath = len(rows)
    gm = np.zeros(g.shape, bool); ngate = 0     # B2는 관문(지형 변경) 없음
    C = np.load(ED/'03-2B2_검수.npz')['chg_floor'] & ~gm
    cz, cx = np.nonzero(C)
    ok = np.isin(covn[cz, cx], ['air', 'snow', 'short_grass', 'fern', 'leaf_litter']) & (top[cz, cx] <= g[cz, cx]+1)
    cz, cx = cz[ok], cx[ok]
    sel = np.random.default_rng(5).choice(len(cz), min(2000, len(cz)), replace=False)
    rows += [f'{cx[i]+0.5},{cz[i]+0.5},{g[cz[i], cx[i]]+1}\n' for i in sel]
    PL = []
    for f in ED.glob('03-2B2_심은나무_*.json'): PL += [q for q in json.loads(f.read_text(encoding='utf8')) if q[5]]
    nnew = 0
    for q in PL:
        for dx, dz in ((3, 0), (-3, 0), (0, 3), (0, -3)):
            x, z = q[0]+dx, q[2]+dz
            if top[z, x] <= g[z, x]+1: rows.append(f'{x+0.5},{z+0.5},{g[z, x]+1}\n'); nnew += 1; break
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
        (QA/logname).write_bytes(p.stdout); print(p.stdout[-1500:].decode('utf8', errors='replace'), flush=True)
        return p.returncode
    rc = call([jdk/'javac.exe', '-encoding', 'UTF-8', '-cp', cp, '-d', TMP, src], '03-2B2_로더_컴파일.log')
    if rc == 0:
        rc = call([jdk/'java.exe', '-Xmx6G', '-Dfile.encoding=UTF-8', '-Djava.library.path='+str(TMP), '-cp', cp, 'ValidateWorld01', mirror, TMP/'walk.csv', TMP/'palette.json', TMP/'chunks.csv'], '03-2B2_26.2_로더.log')
    (QA/'03-2B2_로더_표본.json').write_text(json.dumps(dict(표본청크_바뀐것=len(chunks), 팔레트상태=len(pal), 보행표본=len(rows), 흙길=npath, 관문=ngate, 새로심은나무밑동=nnew, 바뀐바닥=len(sel), 종료코드=rc), ensure_ascii=False), encoding='utf8')
    print('표본청크', len(chunks), '팔레트', len(pal), '보행', len(rows), 'rc', rc)
finally:
    shutil.rmtree(TMP, ignore_errors=True)
