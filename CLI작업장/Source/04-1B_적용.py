"""04-1B 적용: 편집 목록(Editing/04-1B_편집_*.npz)을 작업장 월드에 쓴다. 늘 백업/04-1/(= 04-1B 전 작업장, B1·B2·B3 적용 상태)에서 다시 만든다.
순서: 백업 해시 확인(QA/04-1B_백업.json) → 편집 목록 모으기(겹침·허용 리전·보존 열 검사) → 7리전 새 바이트를 메모리에서 전부 만든 뒤 → 파일 쓰기(리전마다 임시 파일+재확인)
청크: 블록(바뀐 섹션만), WORLD_SURFACE 다시 계산(나머지 높이 지도 3종은 지워 게임이 다시 계산), 바뀐 칸의 block_ticks·fluid_ticks·블록 엔티티 정리. isLightOn=0(게임이 빛을 다시 계산)은 원래 값 유지.
실행: python -I Source/04-1B_적용.py [write]   (write 없으면 시험만)"""
import sys, json, time, shutil, hashlib
from pathlib import Path
import numpy as np
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
from b41_lib import *
from b31_io import payload, parse, serialize, chunk_volume, store_volume, pack_heightmap, write_region, build_region, gint
WRITE = 'write' in sys.argv
ED = WS/'Editing'; QA = WS/'QA'; OUTD = WS/'산출물'
t0 = time.time()
def log(*a): print(f'[{time.time()-t0:5.0f}s]', *a, flush=True)
PARTS = ['E1', 'E3', 'E4', '동굴1', '동굴2', '다리5', '다리3', '다리6', 'C다리']
# ---------------- 백업 확인
BJ = json.loads((QA/'04-1B_백업.json').read_text(encoding='utf8'))['리전']
for rn, info in BJ.items():
    h = hashlib.sha256((BK41/rn).read_bytes()).hexdigest()
    if h != info['백업해시']: raise SystemExit(f'{rn}: 백업 해시가 기록과 다르다 — 중단')
log('백업 7리전 해시 확인')
# ---------------- 편집 모으기
ALL = {}; SRC = {}; STAT = dict(부분={})
for p_ in PARTS:
    e, old, Z = load_edits(ED/f'04-1B_편집_{p_}.npz')
    n_over = 0
    for (x, y, z, s) in e:
        k = (int(x), int(y), int(z))
        if k in ALL: n_over += 1
        ALL[k] = int(s); SRC[k] = p_
    STAT['부분'][p_] = dict(칸=len(e), 겹침=n_over)
    if n_over: raise SystemExit(f'{p_}: 다른 편집과 겹치는 칸 {n_over} — 중단')
log('편집 칸', len(ALL))
keys = np.array(list(ALL.keys()), np.int64); vals = np.array(list(ALL.values()), np.int64)
regs = {f'r.{x//512}.{z//512}.mca' for x, z in set(zip((keys[:, 0]//512*512).tolist(), (keys[:, 2]//512*512).tolist()))}
bad = [r for r in regs if r[:-4] not in ALLOW41]
if bad: raise SystemExit(f'허용 밖 리전 {bad} — 중단')
# ---------------- 보존 열 검사
DG = np.load(ED/'03-2A_진단.npz')
SNOW = np.unpackbits(np.load(ED/'04-1B_설산핵심층.npy'))[:36000000].reshape(6000, 6000).astype(bool)   # 04-1B_보존마스크.py
CORE = SNOW | DG['chg9']; CORE31 = DG['core31']
B12 = np.load(ED/'03-2B3_설계.npz')['b12']; B3C = np.load(ED/'03-2B3_검수.npz')['chg_any']
cols = {}
for (x, y, z), s in ALL.items(): cols.setdefault((x, z), []).append((y, s, SRC[(x, y, z)]))
P = props()
core_bad = 0; core_e3 = 0; bchg = {}; c31 = {}
for (x, z), lst in cols.items():
    if CORE[z, x]:
        for (y, s, p_) in lst:
            if p_ == 'E3' and REG.names[s] == 'air': core_e3 += 1
            else: core_bad += 1
    if CORE31[z, x]:
        p_ = lst[0][2]; c31[p_] = c31.get(p_, 0)+1
    if B12[z, x] or B3C[z, x]:
        p_ = lst[0][2]; bchg[p_] = bchg.get(p_, 0)+1
STAT['보존'] = dict(설산핵심층9차열_바뀐칸_E3제거외=core_bad, 설산핵심층열_E3블록제거=core_e3, B123바뀐열_부분별=bchg,
                  참고_03_2A_core31열_부분별=c31, 참고='core31 에는 03-1 단계 보존 영역(바람 고원 몸체)이 들어 있어 판정에는 설산 요소만(04-1B_보존마스크.py)')
log('보존', STAT['보존'])
if core_bad: raise SystemExit('03-1 핵심층·9차 열에 블록 제거 말고 다른 변경 — 중단')
# ---------------- 리전 만들기(메모리)
HM = ('WORLD_SURFACE', 'MOTION_BLOCKING', 'MOTION_BLOCKING_NO_LEAVES', 'OCEAN_FLOOR')
newbytes = {}; rstat = {}
byreg = {}
for (x, y, z), s in ALL.items():
    byreg.setdefault(f'r.{x//512}.{z//512}.mca', {}).setdefault(((x//16) % 32, (z//16) % 32), []).append((x % 16, y, z % 16, s))
for rn in sorted(BJ):
    raw = (BK41/rn).read_bytes()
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
                arr2 = [e for e in arr if not delta[gint(e, 'y')+64, gint(e, 'z') % 16, gint(e, 'x') % 16]]
                nt += n0-len(arr2); root[tag] = (9, (et, arr2))
        if 'block_entities' in root:
            et, arr = root['block_entities'][1]; n0 = len(arr)
            arr2 = [e for e in arr if not delta[gint(e, 'y')+64, gint(e, 'z') % 16, gint(e, 'x') % 16]]
            nbe += n0-len(arr2); root['block_entities'] = (9, (et, arr2))
        store_volume(root, nv, v)
        P = props()
        nonair = ~P['air'][nv]
        motion = (P['solid'][nv] & ~P['plant'][nv] | P['solid'][nv]) | P['water'][nv]
        noleaf = motion & ~P['leaf'][nv]
        ocean = P['solid'][nv]
        def hmap(m):
            t = 384-np.argmax(m[::-1], axis=0); t[~m.any(0)] = 0; return t
        hms = root['Heightmaps'][1]
        # WORLD_SURFACE(공기 아닌 맨 위)는 정확히 다시 계산. 나머지 3종은 게임 판정(blocksMotion)과 꼭 같게 만들 수 없어 지우고,
        # 게임이 불러올 때 빠진 높이 지도를 다시 계산하게 둔다(Heightmap.primeHeightmaps).
        hms['WORLD_SURFACE'] = (12, pack_heightmap(hmap(nonair)))
        for k in ('MOTION_BLOCKING', 'MOTION_BLOCKING_NO_LEAVES', 'OCEAN_FLOOR'):
            hms.pop(k, None)
        patches[i] = serialize(name, root)
    newbytes[rn] = (raw, patches)
    rstat[rn] = dict(바뀐청크=len(patches), 바뀐블록=nb, 지운틱=nt, 지운블록엔티티=nbe)
    log(rn, rstat[rn])
STAT['리전'] = rstat
# ---------------- 쓰기
REGION = WS/'월드/BearTycoon_W07_6000/dimensions/minecraft/overworld/region'
changed = []
if WRITE:
    for rn, (raw, patches) in newbytes.items():
        if patches:
            write_region(REGION/rn, raw, patches)
            changed.append(rn)
        else:
            shutil.copy2(BK41/rn, REGION/rn)
        rstat[rn]['저장'] = time.strftime('%Y-%m-%d %H:%M:%S', time.localtime((REGION/rn).stat().st_mtime))
        rstat[rn]['해시'] = hashlib.sha256((REGION/rn).read_bytes()).hexdigest()
    ch = [rn for rn in sorted(BJ) if hashlib.sha256((REGION/rn).read_bytes()).hexdigest() != BJ[rn]['백업해시']]
    (OUTD/'04-1B_변경리전.txt').write_text(''.join(r+'\n' for r in ch), encoding='utf8')
    STAT['변경리전'] = ch
    log('저장 끝, 바뀐 리전', ch)
(QA/('04-1B_적용_기록.json' if WRITE else '04-1B_적용_시험.json')).write_text(json.dumps(STAT, ensure_ascii=False, indent=1), encoding='utf8')
log('끝', '쓰기' if WRITE else '시험(쓰지 않음)')
