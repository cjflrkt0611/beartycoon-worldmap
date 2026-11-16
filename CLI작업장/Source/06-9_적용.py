"""06-9 적용: 블록 편집(Editing/06-9_편집_{쌍둥이,선인장,설산}.npz) + 바이옴(Editing/06-9_화산비.npz, 06-9_쌍둥이눈.npz)을 작업장 월드에 쓴다.
늘 백업/06-9/(= 06-9 전 작업장)에서 다시 만든다(06-0 규칙 1).
순서: 백업 해시 확인 → 블록 편집 모으기(겹침·백업 리전 밖·r.9.3 금지, 옛 값 = 백업 값) → 바이옴 모으기 → 리전 새 바이트 → 쓰기(write 인자일 때만) → 변경리전·저장해시
청크: 바뀐 섹션만, WORLD_SURFACE 다시 계산(나머지 높이 지도 3종은 지워 게임이 계산), 바뀐 칸의 틱·블록 엔티티 정리
실행: python -I Source/06-9_적용.py [write]"""
import sys, json, time, shutil, hashlib
from pathlib import Path
import numpy as np
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
from b41_lib import load_edits, props
from b31_io import REG, BIO, payload, parse, serialize, chunk_volume, store_volume, pack_heightmap, write_region, build_region, gint, chunk_biomes, store_biomes
WRITE = 'write' in sys.argv
ED = WS/'Editing'; QA = WS/'QA'; OUTD = WS/'산출물'; BK = WS/'백업/06-9'
REGION = WS/'월드/BearTycoon_W07_6000/dimensions/minecraft/overworld/region'
t0 = time.time()
def log(*a): print(f'[{time.time()-t0:5.0f}s]', *a, flush=True)
PARTS = ['쌍둥이', '선인장', '설산']
BJ = json.loads((QA/'06-9_백업.json').read_text(encoding='utf8'))['리전']
for rn, info in BJ.items():
    if hashlib.sha256((BK/rn).read_bytes()).hexdigest() != info['백업해시']: raise SystemExit(f'{rn}: 백업 해시가 기록과 다르다 — 중단')
log('백업', len(BJ), '리전 해시 확인')
ALL = {}; SRC = {}; OLD = {}; STAT = dict(부분={})
for p_ in PARTS:
    e, old, Z = load_edits(ED/f'06-9_편집_{p_}.npz')
    n_over = 0
    for (x, y, z, s), o in zip(e.tolist(), old.tolist()):
        k = (x, y, z)
        if k in ALL: n_over += 1
        ALL[k] = s; SRC[k] = p_; OLD[k] = o
    STAT['부분'][p_] = dict(칸=int(len(e)), 겹침=n_over, 리전=sorted({f'r.{x//512}.{z//512}.mca' for x, y, z in zip(e[:, 0].tolist(), e[:, 1].tolist(), e[:, 2].tolist())}))
    if n_over: raise SystemExit(f'{p_}: 다른 편집과 겹치는 칸 {n_over} — 중단')
log('편집 칸', len(ALL), {k: v['칸'] for k, v in STAT['부분'].items()})
regs = sorted({f'r.{x//512}.{z//512}.mca' for (x, y, z) in ALL})
bad = [r for r in regs if r not in BJ]
if bad: raise SystemExit(f'백업 밖 리전 {bad} — 중단')
if 'r.9.3.mca' in regs: raise SystemExit('r.9.3 편집 — 중단')
byreg = {}
for (x, y, z), s in ALL.items():
    byreg.setdefault(f'r.{x//512}.{z//512}.mca', {}).setdefault(((x//16) % 32, (z//16) % 32), []).append((x % 16, y, z % 16, s, OLD[(x, y, z)]))
# ---------------- 바이옴
BIOED = {}       # (rn, cxl, czl) → [(sec, k, 새 전역 바이옴)]
BSTAT = {}
for nm_, f, fn in (('화산비', '06-9_화산비.npz', '06-9_화산비_이름.json'), ('쌍둥이눈', '06-9_쌍둥이눈.npz', '06-9_쌍둥이눈_이름.json')):
    D = np.load(ED/f); NB = D['NB']; bx0, bz0 = int(D['x0']), int(D['z0'])
    names = json.loads((ED/fn).read_text(encoding='utf8')); gid = {i: BIO.get(n) for i, n in enumerate(names)}
    z4, x4, l4 = np.nonzero(NB != 255)
    cnt = 0
    for a, b_, l in zip(z4.tolist(), x4.tolist(), l4.tolist()):
        X4 = bx0//4+b_; Z4 = bz0//4+a
        cx, cz = X4//4, Z4//4
        rn = f'r.{cx//32}.{cz//32}.mca'
        if rn not in BJ: raise SystemExit(f'바이옴 {nm_}: 백업 밖 리전 {rn}')
        if rn == 'r.9.3.mca': raise SystemExit('r.9.3 바이옴 — 중단')
        sec, yq = l//4, l % 4
        BIOED.setdefault((rn, cx % 32, cz % 32), []).append((sec, yq*16+(Z4 % 4)*4+(X4 % 4), gid[int(NB[a, b_, l])]))
        cnt += 1
    BSTAT[nm_] = dict(층칸=cnt)
log('바이옴 층칸', BSTAT)
newbytes = {}; rstat = {}; oldmis = 0
for rn in sorted(BJ):
    raw = (BK/rn).read_bytes()
    patches = {}; nb = 0; nbe = 0; nt = 0; nbio = 0
    chs = set(byreg.get(rn, {}).keys()) | {(cxl, czl) for (r_, cxl, czl) in BIOED if r_ == rn}
    for (cx, cz) in sorted(chs):
        i = 32*cz+cx
        pl = payload(raw, i)
        if pl is None: raise SystemExit(f'{rn} 청크 {cx},{cz} 없음')
        name, root = parse(pl)
        lst = byreg.get(rn, {}).get((cx, cz), [])
        if lst:
            v = chunk_volume(root); nv = v.copy()
            for (lx, y, lz, s, o) in lst:
                if v[y+64, lz, lx] != o: oldmis += 1
                nv[y+64, lz, lx] = s
            delta = nv != v
            if delta.any():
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
                P = props(); nonair = ~P['air'][nv]
                t = 384-np.argmax(nonair[::-1], axis=0); t[~nonair.any(0)] = 0
                hms = root['Heightmaps'][1]; hms['WORLD_SURFACE'] = (12, pack_heightmap(t))
                for k in ('MOTION_BLOCKING', 'MOTION_BLOCKING_NO_LEAVES', 'OCEAN_FLOOR'): hms.pop(k, None)
        bl = BIOED.get((rn, cx, cz))
        if bl:
            bold = chunk_biomes(root); bnew = bold.copy()
            for (sec, k, gidv) in bl:
                if bnew[sec, k] >= 0: bnew[sec, k] = gidv
            d_ = int((bnew != bold).sum())
            if d_: nbio += d_; store_biomes(root, bnew, bold)
        patches[i] = serialize(name, root)
    newbytes[rn] = (raw, patches)
    rstat[rn] = dict(바뀐청크=len(patches), 바뀐블록=nb, 바뀐바이옴칸=nbio, 지운틱=nt, 지운블록엔티티=nbe)
    if patches: log(rn, rstat[rn])
STAT['옛값불일치'] = oldmis
if oldmis: raise SystemExit(f'편집의 옛 값이 백업과 다른 칸 {oldmis} — 중단')
STAT['리전'] = rstat; STAT['바이옴'] = BSTAT
if WRITE:
    for rn, (raw, patches) in newbytes.items():
        if patches: write_region(REGION/rn, raw, patches)
        else: shutil.copy2(BK/rn, REGION/rn)
        rstat[rn]['저장'] = time.strftime('%Y-%m-%d %H:%M:%S', time.localtime((REGION/rn).stat().st_mtime))
    ch = [rn for rn in sorted(BJ) if hashlib.sha256((REGION/rn).read_bytes()).hexdigest() != BJ[rn]['백업해시']]
    (OUTD/'06-9_변경리전.txt').write_text(''.join(r+'\n' for r in ch), encoding='utf8')
    STAT['변경리전'] = ch
    lines = [f'region/{rn}\t{(REGION/rn).stat().st_size}\t{hashlib.sha256((REGION/rn).read_bytes()).hexdigest()}' for rn in sorted(BJ)]
    (QA/'06-9_저장해시.txt').write_text('\n'.join(lines)+'\n', encoding='utf8')
    log('저장 끝, 바뀐 리전', ch)
else:
    for rn, (raw, patches) in newbytes.items():
        if patches: rstat[rn]['시험바이트'] = len(build_region(raw, patches))
(QA/('06-9_적용_기록.json' if WRITE else '06-9_적용_시험.json')).write_text(json.dumps(STAT, ensure_ascii=False, indent=1), encoding='utf8')
log('끝', '쓰기' if WRITE else '시험(쓰지 않음)')
