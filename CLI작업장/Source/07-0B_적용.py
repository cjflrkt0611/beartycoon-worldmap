"""07-0B 적용: 편집(Editing/07-0B_편집_{학원,바람,뒷정리}.npz) + 블록 엔티티(학원·바람 pkl) + 엔티티(학원 갑옷 거치대)를 작업장 월드에 쓴다.
늘 백업/07-0B(= 07-0B 전 작업장)에서 다시 만든다(06-0 규칙 1).
청크: 바뀐 섹션만 다시 씀, WORLD_SURFACE 다시 계산(나머지 높이 지도 3종은 지워 게임이 계산 — 06-9와 같음), 바뀐 칸의 틱·옛 블록 엔티티 지움,
      새 블록 엔티티를 그 청크에 넣음, 섹션 빛 배열이 있으면 지우고 isLightOn=0(작업장 청크는 원래 빛 배열 없음·isLightOn=0).
엔티티: entities/r.3.8.mca 를 새로 만든다(작업장에 entities 폴더 없음). r.9.3·r.10.3 은 다리·쉼터(인공) 블록 변경 0 확인 뒤에만 씀.
실행: python -I Source/07-0B_적용.py [write]"""
import sys, json, time, shutil, hashlib, pickle, struct
from pathlib import Path
from collections import Counter
import numpy as np
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
from b41_lib import load_edits, props
from b31_io import REG, payload, parse, serialize, chunk_volume, store_volume, pack_heightmap, write_region, build_region, gint
from b7b import be_pos, sval, entity_chunk, build_new_region, dlist, cats
WRITE = 'write' in sys.argv
ED = WS/'Editing'; QA = WS/'QA'; OUTD = WS/'산출물'; BK = WS/'백업/07-0B'
OW = WS/'월드/BearTycoon_W07_6000/dimensions/minecraft/overworld'; REGION = OW/'region'; ENTD = OW/'entities'
t0 = time.time()
def log(*a): print(f'[{time.time()-t0:5.0f}s]', *a, flush=True)
BJ = json.loads((QA/'07-0B_백업.json').read_text(encoding='utf8'))['리전']
for rn, info in BJ.items():
    if hashlib.sha256((BK/rn).read_bytes()).hexdigest() != info['백업해시']: raise SystemExit(f'{rn}: 백업 해시가 기록과 다르다 — 중단')
log('백업', len(BJ), '리전 해시 확인')
ALL = {}; OLD = {}; STAT = dict(부분={})
for p_ in ('학원', '바람', '뒷정리'):
    e, old, Z = load_edits(ED/f'07-0B_편집_{p_}.npz')
    n_over = 0
    for (x, y, z, s), o in zip(e.tolist(), old.tolist()):
        k = (x, y, z)
        if k in ALL: n_over += 1
        ALL[k] = s; OLD[k] = o
    STAT['부분'][p_] = dict(칸=int(len(e)), 겹침=n_over, 리전=sorted({f'r.{x//512}.{z//512}.mca' for x, z in zip(e[:, 0].tolist(), e[:, 2].tolist())}))
    if n_over: raise SystemExit(f'{p_}: 겹침 {n_over} — 중단')
log('편집', len(ALL), {k: v['칸'] for k, v in STAT['부분'].items()})
regs = sorted({f'r.{x//512}.{z//512}.mca' for (x, y, z) in ALL})
bad = [r for r in regs if r not in BJ]
if bad: raise SystemExit(f'백업 밖 리전 {bad} — 중단')
# 블록 엔티티
from b7b import set_int
DYX = json.loads((QA/'07-0B_설계_바람.json').read_text(encoding='utf8'))['dy']-114     # 바람 설계에서 더 올린 높이
BW = pickle.load(open(ED/'07-0B_블록엔티티_바람.pkl', 'rb'))
for e in BW:
    x, y, z = be_pos(e); set_int(e, 'y', y+DYX)
BES = pickle.load(open(ED/'07-0B_블록엔티티_학원.pkl', 'rb'))+BW
BEBY = {}
for e in BES:
    x, y, z = be_pos(e)
    if (x, y, z) not in ALL: raise SystemExit(f'블록 엔티티 자리 {x,y,z} 가 편집 칸이 아님 — 중단')
    BEBY.setdefault(f'r.{x//512}.{z//512}.mca', {}).setdefault(((x//16) % 32, (z//16) % 32), []).append(e)
byreg = {}
for (x, y, z), s in ALL.items():
    byreg.setdefault(f'r.{x//512}.{z//512}.mca', {}).setdefault(((x//16) % 32, (z//16) % 32), []).append((x % 16, y, z % 16, s, OLD[(x, y, z)]))
C = cats(); nm = REG.names
artm = C == 9
newbytes = {}; rstat = {}; oldmis = 0; lock93 = Counter()
for rn in sorted(BJ):
    raw = (BK/rn).read_bytes()
    patches = {}; nb = 0; nbe = 0; nt = 0; nbe_new = 0; nlight = 0
    for (cx, cz) in sorted(byreg.get(rn, {})):
        i = 32*cz+cx
        pl = payload(raw, i)
        if pl is None: raise SystemExit(f'{rn} 청크 {cx},{cz} 없음')
        name, root = parse(pl)
        v = chunk_volume(root); nv = v.copy()
        for (lx, y, lz, s, o) in byreg[rn][(cx, cz)]:
            if v[y+64, lz, lx] != o: oldmis += 1
            nv[y+64, lz, lx] = s
        delta = nv != v
        if not delta.any() and not BEBY.get(rn, {}).get((cx, cz)): continue
        if rn in ('r.9.3.mca', 'r.10.3.mca'):
            # 다리·쉼터 등 인공 블록이 바뀌면 안 됨. 흙길 노면(dirt_path)과 남쪽 큰길 끝 계단 노면(5037–5043, Y238–240, Z1829–1834,
            # 남쪽 쌍정자 섬 발자국과 겹침 — 사용자 승인 "겹치는 흙길은 지워도 됨")만 허용
            for (yy_, zz_, xx_) in np.argwhere(delta):
                a = v[yy_, zz_, xx_]
                if not artm[a]: continue
                X, Y, Z_ = cx*16+int(rn.split('.')[1])*512+xx_, yy_-64, cz*16+int(rn.split('.')[2])*512+zz_
                if nm[a] == 'stone_brick_stairs' and 5037 <= X <= 5043 and 238 <= Y <= 240 and 1829 <= Z_ <= 1834: lock93['흙길계단노면(허용)'] += 1
                else: lock93[nm[a]] += 1
        nb += int(delta.sum())
        for tag in ('fluid_ticks', 'block_ticks'):
            if tag in root:
                et, arr = root[tag][1]; n0 = len(arr)
                arr2 = [e_ for e_ in arr if not delta[gint(e_, 'y')+64, gint(e_, 'z') % 16, gint(e_, 'x') % 16]]
                nt += n0-len(arr2); root[tag] = (9, (et, arr2))
        et, arr = root['block_entities'][1] if 'block_entities' in root else (10, [])
        n0 = len(arr)
        arr2 = [e_ for e_ in arr if not delta[gint(e_, 'y')+64, gint(e_, 'z') % 16, gint(e_, 'x') % 16]]
        nbe += n0-len(arr2)
        add = BEBY.get(rn, {}).get((cx, cz), [])
        arr2 += add; nbe_new += len(add)
        root['block_entities'] = (9, (10 if arr2 else et, arr2))
        store_volume(root, nv, v)
        P = props(); nonair = ~P['air'][nv]
        t = 384-np.argmax(nonair[::-1], axis=0); t[~nonair.any(0)] = 0
        hms = root['Heightmaps'][1]; hms['WORLD_SURFACE'] = (12, pack_heightmap(t))
        for k in ('MOTION_BLOCKING', 'MOTION_BLOCKING_NO_LEAVES', 'OCEAN_FLOOR'): hms.pop(k, None)
        for s in root['sections'][1][1]:
            for k in ('BlockLight', 'SkyLight'):
                if k in s: s.pop(k); nlight += 1
        root['isLightOn'] = (1, b'\x00')
        patches[i] = serialize(name, root)
    newbytes[rn] = (raw, patches)
    rstat[rn] = dict(바뀐청크=len(patches), 바뀐블록=nb, 지운틱=nt, 지운옛블록엔티티=nbe, 넣은블록엔티티=nbe_new, 지운빛배열=nlight)
    if patches: log(rn, rstat[rn])
STAT['옛값불일치'] = oldmis; STAT['리전'] = rstat
STAT['r.9.3·r.10.3_바뀐맵인공'] = dict(lock93)
if oldmis: raise SystemExit(f'편집의 옛 값이 백업과 다른 칸 {oldmis} — 중단')
# r.9.3: 바뀐 맵 인공 블록은 놓을 칸 자리의 흙길 흔적만 허용(dirt_path)·나무 잎(놓은 잎)만. 그 밖이면 멈춤
bad93 = {k: v for k, v in lock93.items() if k not in ('dirt_path', 'oak_leaves', 'birch_leaves', 'spruce_leaves', '흙길계단노면(허용)')}
STAT['r.9.3_다리쉼터블록변경'] = bad93
if bad93: raise SystemExit(f'r.9.3 인공 블록 변경 {bad93} — 중단')
# 엔티티
ENT = pickle.load(open(ED/'07-0B_엔티티_학원.pkl', 'rb'))
EBY = {}
for e in ENT:
    px, py, pz = dlist(e, 'Pos'); cx, cz = int(np.floor(px))//16, int(np.floor(pz))//16
    EBY.setdefault(f'r.{cx//32}.{cz//32}.mca', {}).setdefault(32*(cz % 32)+cx % 32, []).append(e)
ENTB = {rn: build_new_region({i: entity_chunk(rx*32+i % 32, rz*32+i//32, l) for i, l in d.items()})
        for rn, d in EBY.items() for rx, rz in [tuple(map(int, rn.split('.')[1:3]))]}
STAT['엔티티'] = {rn: dict(청크=len(d), 엔티티=sum(len(l) for l in d.values()), 위치=[[round(c, 2) for c in dlist(e, 'Pos')] for l in d.values() for e in l]) for rn, d in EBY.items()}
if WRITE:
    for rn, (raw, patches) in newbytes.items():
        if patches: write_region(REGION/rn, raw, patches)
        else: shutil.copy2(BK/rn, REGION/rn)
        rstat[rn]['저장'] = time.strftime('%Y-%m-%d %H:%M:%S', time.localtime((REGION/rn).stat().st_mtime))
    ENTD.mkdir(exist_ok=True)
    for rn, b in ENTB.items():
        p = ENTD/rn
        # 07-0B 전 작업장에는 entities 폴더가 없었다(QA/07-0B_백업.json). 있으면 이 단계가 앞서 쓴 파일이라 다시 만든다
        if p.exists() and json.loads((QA/'07-0B_백업.json').read_text(encoding='utf8'))['엔티티']['entities폴더있음']: raise SystemExit(f'{p}: 07-0B 전부터 있던 파일 — 중단')
        tmp = p.with_suffix('.b7tmp'); tmp.write_bytes(b); assert tmp.read_bytes() == b; tmp.replace(p)
    ch = [rn for rn in sorted(BJ) if hashlib.sha256((REGION/rn).read_bytes()).hexdigest() != BJ[rn]['백업해시']]
    (OUTD/'07-0B_변경리전.txt').write_text(''.join(r+'\n' for r in ch), encoding='utf8')
    (OUTD/'07-0B_변경엔티티.txt').write_text(''.join(f'entities/{r}\n' for r in sorted(ENTB)), encoding='utf8')
    STAT['변경리전'] = ch; STAT['새엔티티파일'] = sorted(ENTB)
    lines = [f'region/{rn}\t{(REGION/rn).stat().st_size}\t{hashlib.sha256((REGION/rn).read_bytes()).hexdigest()}' for rn in sorted(BJ)]
    lines += [f'entities/{rn}\t{(ENTD/rn).stat().st_size}\t{hashlib.sha256((ENTD/rn).read_bytes()).hexdigest()}' for rn in sorted(ENTB)]
    (QA/'07-0B_저장해시.txt').write_text('\n'.join(lines)+'\n', encoding='utf8')
    log('저장 끝, 바뀐 리전', ch, '새 엔티티', sorted(ENTB))
else:
    for rn, (raw, patches) in newbytes.items():
        if patches: rstat[rn]['시험바이트'] = len(build_region(raw, patches))
(QA/('07-0B_적용_기록.json' if WRITE else '07-0B_적용_시험.json')).write_text(json.dumps(STAT, ensure_ascii=False, indent=1, default=str), encoding='utf8')
log('끝', '쓰기' if WRITE else '시험(쓰지 않음)')
