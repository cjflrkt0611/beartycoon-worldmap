"""08-0 옛 레아루카리아(07-0C) 걷기: 지정한 세계의 r.3.9에서 07-0C가 바꾼 칸(Editing/07-0C_편집.npz)을 그 전 블록으로 되돌린다.
 - 07-0C 뒤에 다른 작업이 바꾼 칸(지금 블록 ≠ 07-0C가 넣은 블록)은 건드리지 않음
 - 되돌린 칸의 블록 엔티티·틱 지움, WORLD_SURFACE 다시 계산
 - entities/r.3.9: 07-0C가 넣은 갑옷 거치대 4(UUID 일치)만 지움
 - 시작 전 그 세계의 r.3.9(region·entities)를 백업/08-0/<세계이름>/ 에 복사
실행: python -I Source/08-0_레아루카리아걷기.py <세계 폴더> [write]"""
import sys, re, shutil, pickle, hashlib, json
from pathlib import Path
import numpy as np
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
import b31_io as io
W_ = Path(sys.argv[1]); WRITE = 'write' in sys.argv
RG = W_/'dimensions/minecraft/overworld/region'/'r.3.9.mca'; EN = W_/'dimensions/minecraft/overworld/entities'/'r.3.9.mca'
BK = WS/'백업/08-0'/W_.name; BK.mkdir(parents=True, exist_ok=True)
if WRITE:
    for p, sub in ((RG, 'region'), (EN, 'entities')):
        (BK/sub).mkdir(exist_ok=True)
        if p.exists() and not (BK/sub/p.name).exists(): shutil.copy2(p, BK/sub/p.name)
E = np.load(WS/'Editing/07-0C_편집.npz', allow_pickle=True)
keys = [str(k) for k in E['keys']]
def rid(k):
    m = re.match(r'([^\[]+)(?:\[(.*)\])?$', k)
    props = dict(p.split('=', 1) for p in m.group(2).split(',')) if m.group(2) else {}
    return io.REG.get(m.group(1), **props)
kid = np.array([rid(k) for k in keys], np.int32)
e = E['e']; X, Y, Z = e[:, 0], e[:, 1], e[:, 2]; NEW = kid[e[:, 3]]; OLD = kid[E['old']]
raw = RG.read_bytes()
ch = (Z//16 % 32)*32+(X//16 % 32)
patches = {}; st = dict(되돌린칸=0, 그뒤바뀌어둔칸=0, 지운블록엔티티=0)
for c in np.unique(ch):
    m = ch == c
    pl = io.payload(raw, int(c))
    if pl is None: continue
    name, root = io.parse(pl); v = io.chunk_volume(root); nv = v.copy()
    yy, zz, xx = Y[m]+64, Z[m] % 16, X[m] % 16
    same = nv[yy, zz, xx] == NEW[m]
    nv[yy[same], zz[same], xx[same]] = OLD[m][same]
    st['되돌린칸'] += int(same.sum()); st['그뒤바뀌어둔칸'] += int((~same).sum())
    d = nv != v
    if not d.any(): continue
    for tag in ('fluid_ticks', 'block_ticks', 'block_entities'):
        if tag in root:
            et, arr = root[tag][1]; keep = [x for x in arr if not d[io.gint(x, 'y')+64, io.gint(x, 'z') % 16, io.gint(x, 'x') % 16]]
            if tag == 'block_entities': st['지운블록엔티티'] += len(arr)-len(keep)
            root[tag] = (9, (et, keep))
    io.store_volume(root, nv, v)
    names = io.REG.names; air = np.array([n.endswith('air') for n in names])
    nonair = ~air[nv]; t_ = 384-np.argmax(nonair[::-1], axis=0); t_[~nonair.any(0)] = 0
    hms = root['Heightmaps'][1]; hms['WORLD_SURFACE'] = (12, io.pack_heightmap(t_))
    for kk in ('MOTION_BLOCKING', 'MOTION_BLOCKING_NO_LEAVES', 'OCEAN_FLOOR'): hms.pop(kk, None)
    patches[int(c)] = io.serialize(name, root)
# 엔티티
uu = {bytes(x['UUID'][1]) for x in pickle.load(open(WS/'Editing/07-0C_엔티티.pkl', 'rb')) if 'UUID' in x}
eraw = EN.read_bytes() if EN.exists() else None; epatch = {}; st['지운엔티티'] = 0
if eraw:
    for i in range(1024):
        pl = io.payload(eraw, i)
        if pl is None: continue
        name, root = io.parse(pl)
        if 'Entities' not in root: continue
        et, arr = root['Entities'][1]
        keep = [x for x in arr if not ('UUID' in x and bytes(x['UUID'][1]) in uu)]
        if len(keep) != len(arr):
            st['지운엔티티'] += len(arr)-len(keep); root['Entities'] = (9, (et, keep)); epatch[i] = io.serialize(name, root)
st['바뀐청크'] = len(patches)
if WRITE:
    io.write_region(RG, raw, patches)
    if epatch: io.write_region(EN, eraw, epatch)
    st['저장해시'] = hashlib.sha256(RG.read_bytes()).hexdigest()
(WS/'QA'/f'08-0_레아루카리아걷기_{W_.name}.json').write_text(json.dumps(st, ensure_ascii=False, indent=1), encoding='utf8')
print(st, '쓰기' if WRITE else '시험')
