"""06-5 적용: 편집 목록(Editing/06-5_편집_{동굴1,동굴2,쌍둥이,선인장}.npz)을 작업장 월드에 쓴다. 늘 백업/06-5/(= 06-5 전 작업장)에서 다시 만든다.
순서: 백업 해시 확인 → 편집 모으기(겹침·백업 리전 안·r.9.3 금지·03-1 핵심층 열 검사, 편집의 옛 값 = 백업 값 확인) → 리전 새 바이트 → 쓰기(write 인자일 때만) → 변경리전·저장해시
청크: 바뀐 섹션만, WORLD_SURFACE 다시 계산(나머지 높이 지도 3종은 지워 게임이 계산), 바뀐 칸의 틱·블록 엔티티 정리
실행: python -I Source/06-5_적용.py [write]"""
import sys, json, time, shutil, hashlib
from pathlib import Path
import numpy as np
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
from b41_lib import *
from b31_io import payload, parse, serialize, chunk_volume, store_volume, pack_heightmap, write_region, build_region, gint
WRITE = 'write' in sys.argv
ED = WS/'Editing'; QA = WS/'QA'; OUTD = WS/'산출물'; BK = WS/'백업/06-5'
t0 = time.time()
def log(*a): print(f'[{time.time()-t0:5.0f}s]', *a, flush=True)
PARTS = ['동굴1', '동굴2', '쌍둥이', '선인장']
BJ = json.loads((QA/'06-5_백업.json').read_text(encoding='utf8'))['리전']
for rn, info in BJ.items():
    if hashlib.sha256((BK/rn).read_bytes()).hexdigest() != info['백업해시']: raise SystemExit(f'{rn}: 백업 해시가 기록과 다르다 — 중단')
log('백업', len(BJ), '리전 해시 확인')
ALL = {}; SRC = {}; OLD = {}; STAT = dict(부분={})
for p_ in PARTS:
    e, old, Z = load_edits(ED/f'06-5_편집_{p_}.npz')
    n_over = 0
    for (x, y, z, s), o in zip(e, old):
        k = (int(x), int(y), int(z))
        if k in ALL: n_over += 1
        ALL[k] = int(s); SRC[k] = p_; OLD[k] = int(o)
    STAT['부분'][p_] = dict(칸=int(len(e)), 겹침=n_over)
    if n_over: raise SystemExit(f'{p_}: 다른 편집과 겹치는 칸 {n_over} — 중단')
log('편집 칸', len(ALL), STAT['부분'])
keys = np.array(list(ALL.keys()), np.int64)
regs = sorted({f'r.{x//512}.{z//512}.mca' for x, z in set(zip((keys[:, 0]//512*512).tolist(), (keys[:, 2]//512*512).tolist()))})
bad = [r for r in regs if r not in BJ]
if bad: raise SystemExit(f'백업 밖 리전 {bad} — 중단')
if 'r.9.3.mca' in regs: raise SystemExit('r.9.3 편집 — 중단')
STAT['편집리전'] = regs
SNOW = np.unpackbits(np.load(ED/'04-1B_설산핵심층.npy'))[:36000000].reshape(6000, 6000).astype(bool)
DG = np.load(ED/'03-2A_진단.npz'); CORE = SNOW | DG['chg9']
cols = {(x, z) for (x, y, z) in ALL}
core_bad = sum(1 for (x, z) in cols if CORE[z, x])
STAT['03-1핵심층_바뀐열'] = core_bad
if core_bad: raise SystemExit('03-1 핵심층 열 변경 — 중단')
byreg = {}
for (x, y, z), s in ALL.items():
    byreg.setdefault(f'r.{x//512}.{z//512}.mca', {}).setdefault(((x//16) % 32, (z//16) % 32), []).append((x % 16, y, z % 16, s, OLD[(x, y, z)]))
newbytes = {}; rstat = {}; oldmis = 0
for rn in sorted(BJ):
    raw = (BK/rn).read_bytes()
    patches = {}; nb = 0; nbe = 0; nt = 0
    for (cx, cz), lst in byreg.get(rn, {}).items():
        i = 32*cz+cx
        pl = payload(raw, i)
        if pl is None: raise SystemExit(f'{rn} 청크 {cx},{cz} 없음')
        name, root = parse(pl)
        v = chunk_volume(root); nv = v.copy()
        for (lx, y, lz, s, o) in lst:
            if v[y+64, lz, lx] != o: oldmis += 1
            nv[y+64, lz, lx] = s
        delta = nv != v
        if not delta.any(): continue
        nb += int(delta.sum())
        for tag in ('fluid_ticks', 'block_ticks'):
            if tag in root:
                et, arr = root[tag][1]; n0 = len(arr)
                arr2 = [e_ for e_ in arr if not delta[gint(e_, 'y')+64, gint(e_, 'z') % 16, gint(e_, 'x') % 16]]
                nt += n0-len(arr2); root[tag] = (9, (et, arr2))
        if 'block_entities' in root:
            et, arr = root['block_entities'][1]; n0 = len(arr)
            arr2 = [e_ for e_ in arr if not delta[gint(e_, 'y')+64, gint(e_, 'z') % 16, gint(e_, 'x') % 16]]
            nbe += n0-len(arr2); root['block_entities'] = (9, (et, arr2))
        store_volume(root, nv, v)
        P = props()
        nonair = ~P['air'][nv]
        t = 384-np.argmax(nonair[::-1], axis=0); t[~nonair.any(0)] = 0
        hms = root['Heightmaps'][1]
        hms['WORLD_SURFACE'] = (12, pack_heightmap(t))
        for k in ('MOTION_BLOCKING', 'MOTION_BLOCKING_NO_LEAVES', 'OCEAN_FLOOR'): hms.pop(k, None)
        patches[i] = serialize(name, root)
    newbytes[rn] = (raw, patches)
    rstat[rn] = dict(바뀐청크=len(patches), 바뀐블록=nb, 지운틱=nt, 지운블록엔티티=nbe)
    if patches: log(rn, rstat[rn])
STAT['옛값불일치'] = oldmis
if oldmis: raise SystemExit(f'편집의 옛 값이 백업과 다른 칸 {oldmis} — 중단')
STAT['리전'] = rstat
if WRITE:
    for rn, (raw, patches) in newbytes.items():
        if patches: write_region(REGION/rn, raw, patches)
        else: shutil.copy2(BK/rn, REGION/rn)
        rstat[rn]['저장'] = time.strftime('%Y-%m-%d %H:%M:%S', time.localtime((REGION/rn).stat().st_mtime))
    ch = [rn for rn in sorted(BJ) if hashlib.sha256((REGION/rn).read_bytes()).hexdigest() != BJ[rn]['백업해시']]
    (OUTD/'06-5_변경리전.txt').write_text(''.join(r+'\n' for r in ch), encoding='utf8')
    STAT['변경리전'] = ch
    lines = [f'region/{rn}\t{(REGION/rn).stat().st_size}\t{hashlib.sha256((REGION/rn).read_bytes()).hexdigest()}' for rn in sorted(BJ)]
    (QA/'06-5_저장해시.txt').write_text('\n'.join(lines)+'\n', encoding='utf8')
    log('저장 끝, 바뀐 리전', ch)
else:
    for rn, (raw, patches) in newbytes.items():
        if patches: rstat[rn]['시험바이트'] = len(build_region(raw, patches))
(QA/('06-5_적용_기록.json' if WRITE else '06-5_적용_시험.json')).write_text(json.dumps(STAT, ensure_ascii=False, indent=1), encoding='utf8')
log('끝', '쓰기' if WRITE else '시험(쓰지 않음)')
