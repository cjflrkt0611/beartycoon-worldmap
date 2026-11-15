"""04-1D 적용: Editing/04-1D_편집_C다리.npz 를 작업장 월드 r.9.3 에 쓴다. 늘 백업/04-1C/(= 04-1C 전 작업장, 활 모양 다리 없음)에서 다시 만든다.
(지금 작업장 r.9.3 = 백업/04-1D = 04-1C 결과. 백업/04-1C 위에 04-1D 편집을 쓰면 활 모양 다리는 남지 않는다.)
순서: 백업 해시 확인(QA/04-1C_백업.json) → 편집 모으기(허용 리전 r.9.3 만) → 보존 검사(03-1 핵심층·9차 열, 03-2 B1·B2·B3 열, 다리5 편집 칸, 동굴①② 상자+16,
      다른 가문비 구조물, 물) → 새 바이트를 메모리에서 만든 뒤 → 파일 쓰기
청크: 블록(바뀐 섹션만), WORLD_SURFACE 다시 계산(나머지 높이 지도 3종은 지워 게임이 다시 계산), 바뀐 칸의 틱·블록 엔티티 정리.
실행: python -I Source/04-1D_적용.py [write]"""
import sys, json, time, shutil, hashlib
from pathlib import Path
import numpy as np
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
from b41_lib import *
from b31_io import payload, parse, serialize, chunk_volume, store_volume, pack_heightmap, write_region, gint
WRITE = 'write' in sys.argv
ED = WS/'Editing'; QA = WS/'QA'; OUTD = WS/'산출물'; BK = WS/'백업/04-1C'
REGION = WS/'월드/BearTycoon_W07_6000/dimensions/minecraft/overworld/region'
RN = 'r.9.3.mca'
t0 = time.time()
def log(*a): print(f'[{time.time()-t0:5.0f}s]', *a, flush=True)
BJ = json.loads((QA/'04-1C_백업.json').read_text(encoding='utf8'))['리전']
if hashlib.sha256((BK/RN).read_bytes()).hexdigest() != BJ[RN]['백업해시']: raise SystemExit('백업 해시가 기록과 다르다 — 중단')
BD = json.loads((QA/'04-1D_백업.json').read_text(encoding='utf8'))['리전'][RN]
if hashlib.sha256((WS/'백업/04-1D'/RN).read_bytes()).hexdigest() != BD['백업해시']: raise SystemExit('04-1D 백업 해시가 기록과 다르다 — 중단')
log('백업 해시 확인(04-1C 출발·04-1D 직전)')
e, old, Z = load_edits(ED/'04-1D_편집_C다리.npz')
ALL = {(int(x), int(y), int(z)): int(s) for x, y, z, s in e}
STAT = dict(편집칸=len(ALL))
regs = {f'r.{x//512}.{z//512}.mca' for (x, y, z) in ALL}
if regs != {RN}: raise SystemExit(f'허용 밖 리전 {regs} — 중단')
# ---------------- 보존 검사(열 단위)
cols = {(x, z) for (x, y, z) in ALL}
DG = np.load(ED/'03-2A_진단.npz')
SNOW = np.unpackbits(np.load(ED/'04-1B_설산핵심층.npy'))[:36000000].reshape(6000, 6000).astype(bool)
CORE = SNOW | DG['chg9']
B12 = np.load(ED/'03-2B3_설계.npz')['b12']; B3C = np.load(ED/'03-2B3_검수.npz')['chg_any']
e5, _, _ = load_edits(ED/'04-1B_편집_다리5.npz')
c5 = {(int(x), int(z)) for x, y, z, s in e5}
def boxcols(nm, pad):
    b = np.load(ED/f'04-1B_편집_{nm}.npz', allow_pickle=True)['box']
    return (int(b[0])-pad, int(b[1])-pad, int(b[2])+pad, int(b[3])+pad)
cave = [boxcols('동굴1', 16), boxcols('동굴2', 16)]
def in_box(x, z, b): return b[0] <= x < b[2] and b[1] <= z < b[3]
eo, _, _ = load_edits(ED/'04-1B_편집_C다리.npz'); oldc = {(int(x), int(z)) for x, y, z, s in eo}
pres = dict(설산핵심층_9차열=sum(1 for c in cols if CORE[c[1], c[0]]), B123바뀐열=sum(1 for c in cols if B12[c[1], c[0]] or B3C[c[1], c[0]]),
            다리5_편집열=len(cols & c5), 동굴상자_16칸=sum(1 for c in cols if any(in_box(c[0], c[1], b) for b in cave)))
# 다른 가문비 구조물(다리 1·2·3·4·6·5): 백업 상태에서 가문비 블록인데 옛 C 다리 칸이 아닌 칸을 바꾸는가
P = props()
isspr = np.array([n.startswith('spruce_') and n not in ('spruce_leaves', 'spruce_log', 'spruce_sapling') for n in REG.names])
isw = P['water']
ox0, oz0, ox1, oz1, oy0, oy1 = map(int, Z['box'])
V0 = load_box(ox0-1, oz0-1, ox1+1, oz1+1, oy0, oy1, src=BK)
eo_set = {(int(x), int(y), int(z)) for x, y, z, s in eo}
n_spr = 0; n_wat = 0; n_watnb = 0
for (x, y, z), s in ALL.items():
    v = V0[y-oy0, z-oz0+1, x-ox0+1]
    if isspr[v] and (x, y, z) not in eo_set: n_spr += 1
    if isw[v]: n_wat += 1
    for dx, dy, dz in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)):
        yy = y+dy-oy0
        if 0 <= yy < V0.shape[0] and isw[V0[yy, z+dz-oz0+1, x+dx-ox0+1]]: n_watnb += 1; break
pres.update(다른가문비구조물칸=n_spr, 물칸=n_wat, 물옆칸=n_watnb)
STAT['보존'] = pres
log('보존', pres)
if any(v for v in pres.values()): raise SystemExit('보존 대상 변경 — 중단')
# ---------------- 리전 만들기
raw = (BK/RN).read_bytes()
byc = {}
for (x, y, z), s in ALL.items(): byc.setdefault(((x//16) % 32, (z//16) % 32), []).append((x % 16, y, z % 16, s))
patches = {}; nb = nt = nbe = 0
for (cx, cz), lst in byc.items():
    i = 32*cz+cx
    pl = payload(raw, i)
    if pl is None: raise SystemExit(f'청크 {cx},{cz} 없음')
    name, root = parse(pl)
    v = chunk_volume(root); nv = v.copy()
    for (lx, y, lz, s) in lst: nv[y+64, lz, lx] = s
    delta = nv != v
    if not delta.any(): continue
    nb += int(delta.sum())
    for tag in ('fluid_ticks', 'block_ticks'):
        if tag in root:
            et, arr = root[tag][1]; n0 = len(arr)
            arr2 = [q for q in arr if not delta[gint(q, 'y')+64, gint(q, 'z') % 16, gint(q, 'x') % 16]]
            nt += n0-len(arr2); root[tag] = (9, (et, arr2))
    if 'block_entities' in root:
        et, arr = root['block_entities'][1]; n0 = len(arr)
        arr2 = [q for q in arr if not delta[gint(q, 'y')+64, gint(q, 'z') % 16, gint(q, 'x') % 16]]
        nbe += n0-len(arr2); root['block_entities'] = (9, (et, arr2))
    store_volume(root, nv, v)
    P = props()
    nonair = ~P['air'][nv]
    t_ = 384-np.argmax(nonair[::-1], axis=0); t_[~nonair.any(0)] = 0
    hms = root['Heightmaps'][1]
    hms['WORLD_SURFACE'] = (12, pack_heightmap(t_))
    for k in ('MOTION_BLOCKING', 'MOTION_BLOCKING_NO_LEAVES', 'OCEAN_FLOOR'): hms.pop(k, None)
    patches[i] = serialize(name, root)
STAT['리전'] = {RN: dict(바뀐청크=len(patches), 바뀐블록=nb, 지운틱=nt, 지운블록엔티티=nbe)}
log(STAT['리전'])
if WRITE:
    write_region(REGION/RN, raw, patches)
    STAT['리전'][RN]['저장'] = time.strftime('%Y-%m-%d %H:%M:%S', time.localtime((REGION/RN).stat().st_mtime))
    STAT['리전'][RN]['해시'] = hashlib.sha256((REGION/RN).read_bytes()).hexdigest()
    # 작업장 144리전 중 해시 목록과 다른 리전
    REF = {}
    for l in (QA/'리전해시_작업장월드.txt').read_text(encoding='utf8').splitlines():
        p_ = l.split('\t')
        if p_[0].startswith('region/'): REF[p_[0][7:]] = p_[2]
    SKIP = {f'{r}.mca' for r in ('r.1.4', 'r.2.4', 'r.3.4', 'r.3.5', 'r.7.2', 'r.7.3', 'r.8.3', 'r.9.5', 'r.10.5')}   # 0018(05-0A2) 리전: 읽지 않음
    ch = [r for r in sorted(REF) if r not in SKIP and hashlib.sha256((REGION/r).read_bytes()).hexdigest() != REF[r]]
    STAT['해시대조_제외리전'] = sorted(SKIP)
    STAT['해시목록과다른리전'] = ch
    (OUTD/'04-1D_변경리전.txt').write_text(''.join(r+'\n' for r in ch), encoding='utf8')
    # 저장 후 다시 읽어 편집 대조
    from b41_vol import clear_cache
    clear_cache()
    V1 = load_box(ox0, oz0, ox1, oz1, oy0, oy1, src=REGION)
    mism = sum(1 for (x, y, z), s in ALL.items() if V1[y-oy0, z-oz0, x-ox0] != s)
    STAT['저장후대조_불일치'] = mism
    log('저장 끝', ch, '불일치', mism)
(QA/('04-1D_적용_기록.json' if WRITE else '04-1D_적용_시험.json')).write_text(json.dumps(STAT, ensure_ascii=False, indent=1), encoding='utf8')
log('끝', '쓰기' if WRITE else '시험(쓰지 않음)')
