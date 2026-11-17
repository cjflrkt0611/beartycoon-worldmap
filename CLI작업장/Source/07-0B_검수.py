"""07-0B 검수(읽기만): 저장된 작업장 월드를 다시 읽어 확인한다.
 1 바뀐 리전 = 목록, 작업장 전체 리전 해시 대조(기준 QA/리전해시_작업장월드.txt), entities 폴더 파일
 2 옮긴 칸 = 세이브(회전 반영) 칸마다 대조(학원 A·B, 바람 본섬·본체·작은 섬[올린 만큼]), A 열 Y70↑ 세이브 공기 칸이 공기인지
 3 블록 엔티티: 수·종류·내용(NBT 바이트) 대조, 책 든 조각된 책장 수, 블록 이름과 맞는지
 4 엔티티 파일: 갑옷 거치대 수·위치, 명령 블록(블록·블록 엔티티) 0
 5 뜬 블록(바뀐 청크 안 6방향 공기 고체: 백업 대비 새로 생긴 것, 놓은 칸 안/밖), 뜬 통나무(밑이 공기인 줄기, 놓은 칸 밖), 수도교 뜬 기둥(밑동 아래가 공기·물)
 6 물: 물 아래 공기(바뀐 청크), 잠금: 바뀐 칸 중 옛 값이 인공(길·다리·쉼터)인 칸 위치별
 7 06-0 규칙 6 자동 검사(높이 바뀐 열): 곧은 절벽(4칸↑ 단차 24칸↑ 직선), 경사 분포(바뀐 열 vs 둘레 자연), 같은 높이 평지 비율
출력: QA/07-0B_검수.json
실행: python -I Source/07-0B_검수.py"""
import sys, json, time, hashlib, pickle
from pathlib import Path
from collections import Counter
import numpy as np
from scipy import ndimage as ndi
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
from b31_io import REG, AIR, payload, parse, chunk_volume, serialize, gint
from b41_vol import load_box, clear_cache
from b7b import reg_of, be_pos, sval, dlist, cats
from b7b_terrain import tables, ground_top, slope_map
t0 = time.time()
def log(*a): print(f'[{time.time()-t0:5.0f}s]', *a, flush=True)
QA = WS/'QA'; ED = WS/'Editing'; BK = WS/'백업/07-0B'
OW = WS/'월드/BearTycoon_W07_6000/dimensions/minecraft/overworld'; REGION = OW/'region'
R = {}
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
# ---------------- 1
base = {}
for l in (QA/'리전해시_작업장월드.txt').read_text(encoding='utf8').splitlines():
    p_ = l.split('\t')
    if len(p_) >= 3 and p_[0].endswith('.mca'): base[Path(p_[0]).name] = p_[2]
diff = sorted(p.name for p in REGION.glob('*.mca') if base.get(p.name) != sha(p))
lst = [l.strip() for l in (WS/'산출물/07-0B_변경리전.txt').read_text(encoding='utf8').splitlines() if l.strip()]
ents = sorted(p.name for p in (OW/'entities').glob('*')) if (OW/'entities').exists() else []
R['1_리전'] = dict(기준과다른리전=diff, 변경리전목록=lst, 같음=diff == lst, 기준없는리전=[p.name for p in REGION.glob('*.mca') if p.name not in base], entities폴더=ents)
log('1', R['1_리전'])
# ---------------- 2 옮긴 칸
T = None
def check_place(tag, mx, my, mz, ids, box):
    x0, z0, x1, z1, y0, y1 = box
    V = load_box(x0, z0, x1, z1, y0, y1, src=REGION, fallback=None)
    got = V[my-y0, mz-z0, mx-x0]
    bad = got != ids
    ex = [(int(a), int(b), int(c), REG.keys[int(g)], REG.keys[int(i)]) for a, b, c, g, i in zip(mx[bad][:10], my[bad][:10], mz[bad][:10], got[bad][:10], ids[bad][:10])]
    return V, dict(칸=int(len(ids)), 다름=int(bad.sum()), 예=ex)
D = np.load(ED/'07-0B_칸_학원.npz', allow_pickle=True)
ids = np.array([reg_of(k) for k in D['keys']], np.int32)[D['st']]
boxA = (1600, 4160, 1961, 4601, 20, 320)
VA, r = check_place('학원', D['mx'], D['my'], D['mz'], ids, boxA)
R['2_학원_옮긴칸'] = r
# A 열 Y70↑ 세이브 공기 = 맵 공기
Acol = np.zeros((441, 361), bool); Acol[D['afp_mz']-4160, D['afp_mx']-1600] = True
placed = np.zeros(VA.shape, bool); placed[D['my']-20, D['mz']-4160, D['mx']-1600] = True
T = tables()
airA = T['air'][VA]
need_air = Acol[None] & ~placed; need_air[:70-20] = False
R['2_학원_A열세이브공기'] = dict(칸=int(need_air.sum()), 공기아님=int((need_air & ~airA).sum()))
log('2 학원', r['칸'], r['다름'], R['2_학원_A열세이브공기'])
W = np.load(ED/'07-0B_칸_바람.npz', allow_pickle=True)
SW = json.loads((QA/'07-0B_설계_바람.json').read_text(encoding='utf8'))
dyx = SW['dy']-114
wy = W['my']+dyx
for g, d in SW['작은섬']['올림'].items():
    m = (W['part'] == 2) & (W['grp'] == int(g)); wy[m] += d
idw = np.array([reg_of(k) for k in W['keys']], np.int32)[W['st']]
boxW = (4820, 1600, 5170, 1900, 170, 320)
VW, r = check_place('바람', W['mx'], wy, W['mz'], idw, boxW)
R['2_바람_옮긴칸'] = r
Icol = np.zeros((300, 350), bool); Icol[W['isl_mz']-1600, W['isl_mx']-4820] = True
placedW = np.zeros(VW.shape, bool); placedW[wy-170, W['mz']-1600, W['mx']-4820] = True
T = tables()
needW = np.zeros(VW.shape, bool)
for z, x, rt in zip(W['isl_mz']-1600, W['isl_mx']-4820, W['isl_rtop']+dyx):
    needW[rt-3-170:, z, x] = True
needW &= ~placedW
R['2_바람_본섬열세이브공기'] = dict(칸=int(needW.sum()), 공기아님=int((needW & ~T['air'][VW]).sum()))
log('2 바람', r['칸'], r['다름'], R['2_바람_본섬열세이브공기'])
# ---------------- 3·4 블록 엔티티·명령 블록
want = {}
from b7b import set_int
for f in ('학원', '바람'):
    for e in pickle.load(open(ED/f'07-0B_블록엔티티_{f}.pkl', 'rb')):
        if f == '바람':
            x, y, z = be_pos(e); set_int(e, 'y', y+dyx)
        want[be_pos(e)] = serialize('', e)
got = {}; idc = Counter(); books = 0; cmd_blocks = 0; cmd_be = 0; mism_block = []
chk = {'r.3.8.mca', 'r.9.3.mca', 'r.10.3.mca', 'r.3.7.mca'}
for rn in sorted(chk):
    raw = (REGION/rn).read_bytes(); rawb = (BK/rn).read_bytes()
    for i in range(1024):
        pl = payload(raw, i)
        if pl is None or pl == payload(rawb, i): continue
        _, root = parse(pl); v = chunk_volume(root)
        cmd_blocks += int(np.isin(v, [k for k, n in enumerate(REG.names) if 'command_block' in n]).sum())
        for e in root.get('block_entities', (9, (0, [])))[1][1]:
            p = be_pos(e); idv = sval(e, 'id')
            if 'command_block' in (idv or ''): cmd_be += 1
            if p in want:
                got[p] = serialize('', e); idc[idv] += 1
                if idv == 'minecraft:chiseled_bookshelf' and 'Items' in e and len(e['Items'][1][1]) > 0: books += 1
                bn = REG.names[v[p[1]+64, p[2] % 16, p[0] % 16]]
                short_id = idv.split(':')[1]
                okn = short_id in bn or (short_id == 'sign' and 'sign' in bn) or (short_id == 'banner' and 'banner' in bn) or (short_id == 'skull' and ('head' in bn or 'skull' in bn)) or (short_id == 'bed' and 'bed' in bn)
                if not okn: mism_block.append((p, idv, bn))
R['3_블록엔티티'] = dict(기대=len(want), 찾음=len(got), 내용같음=sum(1 for p in got if got[p] == want[p]), 없음=[list(p) for p in want if p not in got][:10],
                       종류=dict(idc), 책든조각책장=books, 블록이름안맞음=len(mism_block), 안맞음예=[[list(a), b, c] for a, b, c in mism_block[:10]])
R['4_명령블록'] = dict(블록=cmd_blocks, 블록엔티티=cmd_be)
log('3', {k: v for k, v in R['3_블록엔티티'].items() if k != '종류'}, R['4_명령블록'])
ER = OW/'entities'/'r.3.8.mca'
er = ER.read_bytes(); EL = []
for i in range(1024):
    pl = payload(er, i)
    if pl is None: continue
    _, root = parse(pl)
    for e in root['Entities'][1][1]: EL.append((sval(e, 'id'), [round(c, 3) for c in dlist(e, 'Pos')]))
    R.setdefault('4_엔티티청크', []).append(dict(i=i, DataVersion=gint(root, 'DataVersion'), Position=list(np.frombuffer(root['Position'][1], '>i4').tolist())))
# 갑옷 거치대 발밑
amb = []
for idv, (x, y, z) in EL:
    X, Y, Z = int(np.floor(x)), int(np.floor(y)), int(np.floor(z))
    amb.append(dict(위치=[x, y, z], 발밑=REG.names[VA[Y-1-20, Z-4160, X-1600]], 그칸=REG.names[VA[Y-20, Z-4160, X-1600]]))
R['4_엔티티'] = dict(파일='entities/r.3.8.mca', 목록=EL, 갑옷거치대자리=amb)
log('4 엔티티', EL)
# ---------------- 5·6 뜬 블록·물·잠금 (바뀐 청크, 백업 대비)
nm = np.array(REG.names, dtype=object)
def flo(v, air):
    s = ~air & ~np.isin(nm[v], ['water', 'bubble_column'])
    f = np.zeros(v.shape, bool)
    f[1:-1, 1:-1, 1:-1] = s[1:-1, 1:-1, 1:-1] & air[2:, 1:-1, 1:-1] & air[:-2, 1:-1, 1:-1] & air[1:-1, 2:, 1:-1] & air[1:-1, :-2, 1:-1] & air[1:-1, 1:-1, 2:] & air[1:-1, 1:-1, :-2]
    return f
placed_set = {}
for (mx, my, mz) in ((D['mx'], D['my'], D['mz']), (W['mx'], wy, W['mz'])):
    for a, b, c in zip(mx.tolist(), my.tolist(), mz.tolist()): placed_set[(a, b, c)] = 1
AIRS = np.isin(nm, ['air', 'cave_air', 'void_air'])
WATS = np.isin(nm, ['water', 'bubble_column'])
LOGS = np.array([(n.endswith('_log') or n.endswith('_wood')) and not n.startswith('stripped') for n in nm])
C = cats()
FL = Counter(); FLex = []; wab = Counter(); logfloat = Counter(); logex = []; lockc = Counter(); lockex = []
for rn in sorted(chk):
    raw = (REGION/rn).read_bytes(); rawb = (BK/rn).read_bytes(); rx, rz = map(int, rn.split('.')[1:3])
    for i in range(1024):
        pa, pb = payload(raw, i), payload(rawb, i)
        if pa is None or pa == pb: continue
        va = chunk_volume(parse(pa)[1]); vb = chunk_volume(parse(pb)[1])
        if len(AIRS) < len(REG.names):
            nm = np.array(REG.names, dtype=object); AIRS = np.isin(nm, ['air', 'cave_air', 'void_air']); WATS = np.isin(nm, ['water', 'bubble_column'])
            LOGS = np.array([(n.endswith('_log') or n.endswith('_wood')) and not n.startswith('stripped') for n in nm]); C = cats()
        X0c, Z0c = rx*512+(i % 32)*16, rz*512+(i//32)*16
        fa = flo(va, AIRS[va]); fb = flo(vb, AIRS[vb])
        for y, z, x in np.argwhere(fa & ~fb):
            k = (X0c+x, y-64, Z0c+z); inp = k in placed_set
            FL['놓은칸(세이브 그대로)' if inp else '놓은칸밖'] += 1
            if not inp: FLex.append((k, nm[va[y, z, x]]))
        w = WATS[va]; a = AIRS[va]
        wab['지금'] += int((w[1:] & a[:-1]).sum()); wab['전'] += int((WATS[vb][1:] & AIRS[vb][:-1]).sum())
        lg = LOGS[va] & np.vstack([np.zeros((1, 16, 16), bool), a[:-1]])
        lgb = LOGS[vb] & np.vstack([np.zeros((1, 16, 16), bool), AIRS[vb][:-1]])
        for y, z, x in np.argwhere(lg & ~lgb):
            k = (X0c+x, y-64, Z0c+z)
            if k in placed_set: logfloat['놓은칸'] += 1
            else: logfloat['놓은칸밖'] += 1; logex.append((k, nm[va[y, z, x]]))
        d = va != vb
        for y, z, x in np.argwhere(d & (C[vb] == 9)):
            n_ = nm[vb[y, z, x]]
            if n_.endswith('_leaves'): lockc['나무잎(놓은 잎)'] += 1; continue
            k = (X0c+x, y-64, Z0c+z); lockc[f'{rn}:{n_}'] += 1
            if len(lockex) < 30: lockex.append((k, n_, nm[va[y, z, x]]))
R['5_뜬블록_새로'] = dict(나눔=dict(FL), 놓은칸밖_예=[[list(k), n] for k, n in FLex[:30]])
# 놓은 칸 밖 뜬 통나무: 옮긴 나무의 원래 가지(옮기기 전에도 밑이 공기)인지
mv = [(tuple(p), d) for f in ('학원', '바람') for p, d in json.loads((QA/f'07-0B_설계_{f}.json').read_text(encoding='utf8'))['나무']['옮긴자리']]
branch = 0; real = []
for k, n_ in logex:
    ok = False
    for (bx, by, bz), d in mv:
        if abs(k[0]-bx) <= 8 and abs(k[2]-bz) <= 8:
            Vb = load_box(k[0], k[2], k[0]+1, k[2]+1, k[1]-d-1, k[1]-d+1, src=BK, fallback=None)
            if LOGS[Vb[1, 0, 0]] and AIRS[Vb[0, 0, 0]]: ok = True
    if ok: branch += 1
    else: real.append((k, n_))
logfloat['놓은칸밖_옮긴나무원래가지'] = branch; logfloat['놓은칸밖_그밖'] = len(real); logex = real
R['5_뜬통나무_새로(밑이 공기)'] = dict(나눔=dict(logfloat), 예=[[list(k), n] for k, n in logex[:20]])
R['6_물아래공기(바뀐청크)'] = dict(wab)
R['6_바뀐인공칸(옛값)'] = dict(종류=dict(lockc), 예=[[list(k), a, b] for k, a, b in lockex])
log('5', R['5_뜬블록_새로']['나눔'], R['5_뜬통나무_새로(밑이 공기)']['나눔'], '6', dict(wab), dict(lockc))
# 수도교 기둥: 이어 내린 밑동 아래
T = tables()
pm = D['part'] == 2
cols = {}
for x, y, z in zip(D['mx'][pm].tolist(), D['my'][pm].tolist(), D['mz'][pm].tolist()):
    cols[(x, z)] = min(cols.get((x, z), 999), y)
gr = D['grounded'] & pm
grc = set(zip(D['mx'][gr].tolist(), D['mz'][gr].tolist(), D['my'][gr].tolist()))
float_pier = []; depth = []
for (x, z), y in cols.items():
    if (x, z, y) not in grc: continue
    yy = y-1
    while T['art'][VA[yy-20, z-4160, x-1600]] or REG.names[VA[yy-20, z-4160, x-1600]] in ('stone', 'andesite', 'diorite'): yy -= 1
    below = VA[yy-20, z-4160, x-1600]
    if T['air'][below] or T['water'][below] or T['plant'][below]: float_pier.append((x, yy, z, REG.names[below]))
    depth.append(y-yy-1)
R['5_수도교_뜬기둥'] = dict(땅닿는밑동열=len(depth), 뜬기둥=len(float_pier), 예=float_pier[:10])
log('5 기둥', R['5_수도교_뜬기둥'])
# ---------------- 7 규칙 6 자동 검사
def rule6(tag, V0, V1, y0, foot, region_mask):
    T_ = tables()
    G0 = ground_top(V0, T_, y0); G1 = ground_top(V1, T_, y0)
    ch = (G0 != G1) & ~foot & region_mask
    out = dict(높이바뀐열=int(ch.sum()))
    def cliffs(G, m):
        best = 0; n24 = 0; where = []
        for ax in (0, 1):
            d = np.abs(np.diff(G.astype(np.int32), axis=ax)) >= 4
            mm = (m[:-1] | m[1:]) if ax == 0 else (m[:, :-1] | m[:, 1:])
            d &= mm
            # z 방향 단차(ax=0)는 x 방향으로 곧게 이어지는 길이, x 방향 단차(ax=1)는 z 방향 길이
            st = [[0, 0, 0], [1, 1, 1], [0, 0, 0]] if ax == 0 else [[0, 1, 0], [0, 1, 0], [0, 1, 0]]
            lab, n = ndi.label(d, structure=st)
            if n:
                s = ndi.sum(np.ones_like(lab), lab, range(1, n+1))
                best = max(best, int(s.max())); n24 += int((s >= 24).sum())
                for li in np.nonzero(s >= 20)[0]:
                    zz, xx = np.nonzero(lab == li+1); where.append(dict(길이=int(s[li]), x=[int(xx.min()), int(xx.max())], z=[int(zz.min()), int(zz.max())]))
        return best, n24, where
    b0, n0, w0 = cliffs(G0, ch); b1, n1, w1 = cliffs(G1, ch)
    out['곧은절벽(4칸↑ 단차 직선) 최장 전/후'] = [b0, b1]; out['24칸↑ 개수 전/후'] = [n0, n1]; out['20칸↑ 자리(상자 기준)'] = w1
    S1 = slope_map(G1.astype(np.float32)); S0 = slope_map(G0.astype(np.float32))
    ch = ch & ~ndi.binary_dilation(foot, iterations=1)      # 경사는 발자국에 바로 붙은 열 제외(건물 벽 단차)
    ring = ndi.binary_dilation(ch, iterations=24) & ~ch & ~ndi.binary_dilation(foot, iterations=2) & region_mask
    bins = [0, 0.5, 1, 2, 3, 5, 99]
    out['경사분포_바뀐열'] = (np.histogram(S1[ch], bins)[0]/max(1, ch.sum())).round(3).tolist()
    out['경사분포_둘레자연'] = (np.histogram(S0[ring], bins)[0]/max(1, ring.sum())).round(3).tolist()
    out['경사구간'] = bins
    flat = ch & (S1 == 0)
    lab, n = ndi.label(flat)
    s = ndi.sum(np.ones_like(lab), lab, range(1, n+1)) if n else np.array([0])
    out['같은높이평지덩어리_최대(바뀐열)'] = int(s.max())
    return out, G0, G1
V0A = load_box(*boxA[:4], boxA[4], boxA[5], src=BK, fallback=None)
r6a, G0A, G1A = rule6('학원', V0A, VA, 20, Acol | (np.isin(np.arange(441)[:, None]*0, [1])), np.ones((441, 361), bool))
R['7_규칙6_학원'] = r6a
V0W = load_box(*boxW[:4], boxW[4], boxW[5], src=BK, fallback=None)
FcolW = np.zeros((300, 350), bool); FcolW[W['mz']-1600, W['mx']-4820] = True     # 본섬·구름다리·정자 섬 열(띄운 칸 밑은 구조물 밑면을 따름)
r6w, G0W, G1W = rule6('바람', V0W, VW, 170, FcolW, np.ones((300, 350), bool))
R['7_규칙6_바람'] = r6w
log('7', r6a, r6w)
np.savez_compressed(ED/'07-0B_검수_높이.npz', G0A=G0A, G1A=G1A, G0W=G0W, G1W=G1W)
(QA/'07-0B_검수.json').write_text(json.dumps(R, ensure_ascii=False, indent=1, default=str), encoding='utf8')
log('끝')
