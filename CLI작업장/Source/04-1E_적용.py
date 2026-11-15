"""04-1E 적용: 편집 목록(Editing/04-1E_편집_{동굴1,동굴2,T11}.npz)을 작업장 월드에 쓴다. 늘 백업/04-1E/(= 04-1E 전 작업장)에서 다시 만든다.
순서: 백업 해시 확인(QA/04-1E_백업.json) → 편집 모으기(겹침·허용 리전·r.9.3·보존 열 검사) → 리전 새 바이트를 메모리에서 만든 뒤 → 쓰기
청크: 바뀐 섹션만, WORLD_SURFACE 다시 계산(나머지 높이 지도 3종은 지워 게임이 계산), 바뀐 칸의 틱·블록 엔티티 정리(04-1B와 같음)
실행: python -I Source/04-1E_적용.py [write]"""
import sys, json, time, shutil, hashlib
from pathlib import Path
import numpy as np
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
from b41_lib import *
from b31_io import payload, parse, serialize, chunk_volume, store_volume, pack_heightmap, write_region, build_region, gint
WRITE = 'write' in sys.argv
ED = WS/'Editing'; QA = WS/'QA'; OUTD = WS/'산출물'; BKE = WS/'백업/04-1E'
t0 = time.time()
def log(*a): print(f'[{time.time()-t0:5.0f}s]', *a, flush=True)
PARTS = ['동굴1', '동굴2', 'T11']
ALLOW = ['r.8.3', 'r.8.4', 'r.9.2', 'r.9.4', 'r.10.3', 'r.10.4']
BJ = json.loads((QA/'04-1E_백업.json').read_text(encoding='utf8'))['리전']
for rn, info in BJ.items():
    if hashlib.sha256((BKE/rn).read_bytes()).hexdigest() != info['백업해시']: raise SystemExit(f'{rn}: 백업 해시가 기록과 다르다 — 중단')
log('백업 6리전 해시 확인')
ALL = {}; SRC = {}; STAT = dict(부분={})
for p_ in PARTS:
    e, old, Z = load_edits(ED/f'04-1E_편집_{p_}.npz')
    n_over = 0
    for (x, y, z, s) in e:
        k = (int(x), int(y), int(z))
        if k in ALL: n_over += 1
        ALL[k] = int(s); SRC[k] = p_
    STAT['부분'][p_] = dict(칸=len(e), 겹침=n_over)
    if n_over: raise SystemExit(f'{p_}: 다른 편집과 겹치는 칸 {n_over} — 중단')
log('편집 칸', len(ALL), STAT['부분'])
keys = np.array(list(ALL.keys()), np.int64)
regs = {f'r.{x//512}.{z//512}.mca' for x, z in set(zip((keys[:, 0]//512*512).tolist(), (keys[:, 2]//512*512).tolist()))}
bad = [r for r in regs if r[:-4] not in ALLOW]
if bad: raise SystemExit(f'허용 밖 리전 {bad} — 중단')
STAT['편집리전'] = sorted(regs)
# 보존 열(04-1B와 같은 기준)
DG = np.load(ED/'03-2A_진단.npz')
SNOW = np.unpackbits(np.load(ED/'04-1B_설산핵심층.npy'))[:36000000].reshape(6000, 6000).astype(bool)
CORE = SNOW | DG['chg9']
B12 = np.load(ED/'03-2B3_설계.npz')['b12']; B3C = np.load(ED/'03-2B3_검수.npz')['chg_any']
cols = {}
for (x, y, z), s in ALL.items(): cols.setdefault((x, z), SRC[(x, y, z)])
core_bad = sum(1 for (x, z) in cols if CORE[z, x])
bch = {}
for (x, z), p_ in cols.items():
    if B12[z, x] or B3C[z, x]: bch[p_] = bch.get(p_, 0)+1
STAT['보존'] = dict(설산핵심층9차열_바뀐열=core_bad, B123바뀐열_부분별=bch)
log('보존', STAT['보존'])
if core_bad: raise SystemExit('03-1 핵심층·9차 열 변경 — 중단')
newbytes = {}; rstat = {}
byreg = {}
for (x, y, z), s in ALL.items():
    byreg.setdefault(f'r.{x//512}.{z//512}.mca', {}).setdefault(((x//16) % 32, (z//16) % 32), []).append((x % 16, y, z % 16, s))
for rn in sorted(BJ):
    raw = (BKE/rn).read_bytes()
    patches = {}; nb = 0; nbe = 0; nt = 0
    for (cx, cz), lst in byreg.get(rn, {}).items():
        i = 32*cz+cx
        pl = payload(raw, i)
        if pl is None: raise SystemExit(f'{rn} 청크 {cx},{cz} 없음')
        name, root = parse(pl)
        v = chunk_volume(root); nv = v.copy()
        for (lx, y, lz, s) in lst: nv[y+64, lz, lx] = s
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
        def hmap(m):
            t = 384-np.argmax(m[::-1], axis=0); t[~m.any(0)] = 0; return t
        hms = root['Heightmaps'][1]
        hms['WORLD_SURFACE'] = (12, pack_heightmap(hmap(nonair)))
        for k in ('MOTION_BLOCKING', 'MOTION_BLOCKING_NO_LEAVES', 'OCEAN_FLOOR'): hms.pop(k, None)
        patches[i] = serialize(name, root)
    newbytes[rn] = (raw, patches)
    rstat[rn] = dict(바뀐청크=len(patches), 바뀐블록=nb, 지운틱=nt, 지운블록엔티티=nbe)
    log(rn, rstat[rn])
STAT['리전'] = rstat
if WRITE:
    for rn, (raw, patches) in newbytes.items():
        if patches: write_region(REGION/rn, raw, patches)
        else: shutil.copy2(BKE/rn, REGION/rn)
        rstat[rn]['저장'] = time.strftime('%Y-%m-%d %H:%M:%S', time.localtime((REGION/rn).stat().st_mtime))
        rstat[rn]['해시'] = hashlib.sha256((REGION/rn).read_bytes()).hexdigest()
    ch = [rn for rn in sorted(BJ) if hashlib.sha256((REGION/rn).read_bytes()).hexdigest() != BJ[rn]['백업해시']]
    (OUTD/'04-1E_변경리전.txt').write_text(''.join(r+'\n' for r in ch), encoding='utf8')
    STAT['변경리전'] = ch
    # 저장해시(06-0 공통 규칙 2): 바뀐 리전 + 확인한 리전 전부(리전·크기·sha256)
    lines = [f'region/{rn}\t{(REGION/rn).stat().st_size}\t{hashlib.sha256((REGION/rn).read_bytes()).hexdigest()}' for rn in sorted(BJ)]
    (QA/'04-1E_저장해시.txt').write_text('\n'.join(lines)+'\n', encoding='utf8')
    log('저장 끝, 바뀐 리전', ch)
else:
    # 시험: 메모리 바이트를 만들어 백업과 다른지만
    for rn, (raw, patches) in newbytes.items():
        if patches: rstat[rn]['시험바이트'] = len(build_region(raw, patches))
(QA/('04-1E_적용_기록.json' if WRITE else '04-1E_적용_시험.json')).write_text(json.dumps(STAT, ensure_ascii=False, indent=1), encoding='utf8')
log('끝', '쓰기' if WRITE else '시험(쓰지 않음)')
