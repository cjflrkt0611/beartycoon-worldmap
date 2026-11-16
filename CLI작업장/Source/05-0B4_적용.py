"""05-0B4 적용: Editing/05-0B4_설계.npz·json 을 작업장 월드에 쓴다. 늘 백업/05-0B4/(시작 때 작업장 = 기준 해시)에서 다시 만든다.
순서: 지면 맨 위 → 덮개 → 두 칸 윗부분 → 바이옴(지면−8칸부터 위, 동굴·지하 그대로) → WORLD_SURFACE. 27리전만(B3 남긴띠 5리전은 마스크 안만). 폭포 동굴 발자국 칸은 동굴 바닥−4칸부터 칠함.
블록 허용 = 설계 ALLOW(EDIT 안), 바이옴 허용 = 설계 BALc(ALLOW 4칸 칸 − 03-1 설산 눈 바이옴 칸).
덮개 바꿈: 지금 칸이 공기·풀·고사리·큰 풀·큰 고사리·마른 풀·고사 관목·덤불·눈층(녹일 칸만 설계에 있음)일 때만. 아래 칸이 두 칸 식물이면 윗칸도 지움.
실행: python -I Source/05-0B4_적용.py [write|verify]"""
import sys, json, time, hashlib
from pathlib import Path
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
import numpy as np
from b31_io import *
WRITE = 'write' in sys.argv
REGION = WS/'월드/BearTycoon_W07_6000/dimensions/minecraft/overworld/region'; BK = WS/'백업/05-0B4'; ED = WS/'Editing'; QA = WS/'QA'
t0 = time.time()
def log(*a): print(f'[{time.time()-t0:5.0f}s]', *a, flush=True)
J = json.loads((ED/'05-0B4_설계.json').read_text(encoding='utf8')); Z = np.load(ED/'05-0B4_설계.npz')
BJ = json.loads((QA/'05-0B4_백업.json').read_text(encoding='utf8'))
ALLOWR = [r+'.mca' for r in J['리전']]
assert len(ALLOWR) == 27
S = np.load(ED/'05-0B4_전판독.npz'); G = S['g'].astype(np.int32); GIDN = S['gid']
names = json.loads((ED/'05-0B4_전블록이름.json').read_text(encoding='utf8'))
CAVEY = np.load(ED/'05-0B4_동굴발자국.npz')['CAVEY']
def key_state(k):
    k = k.replace('minecraft:', '')
    if '[' not in k: return REG.get(k)
    nm, rest = k.split('[', 1)
    return REG.get(nm, **dict(kv.split('=') for kv in rest[:-1].split(',')))
KID = np.array([key_state(k) for k in J['KEYS']], np.int32)
w = J['창']; X0w, Z0w = w['x0'], w['z0']
H = W = 6000
H = W = 6144
NT = np.full((H, W), -1, np.int32); NC = NT.copy(); NU = NT.copy(); BT = np.full((1536, 1536), -1, np.int32)
G = np.pad(G, ((0, 144), (0, 144)), mode='edge'); GIDN = np.pad(GIDN, ((0, 144), (0, 144)), mode='edge'); CAVEY = np.pad(CAVEY, ((0, 144), (0, 144)), constant_values=999)
h, ww = Z['NT'].shape
NT[Z0w:Z0w+h, X0w:X0w+ww] = Z['NT']; NC[Z0w:Z0w+h, X0w:X0w+ww] = Z['NC']; NU[Z0w:Z0w+h, X0w:X0w+ww] = Z['NU']
bh, bw = Z['BIO'].shape; BT[Z0w//4:Z0w//4+bh, X0w//4:X0w//4+bw] = Z['BIO']
AL = np.zeros((H, W), bool); AL[Z0w:Z0w+h, X0w:X0w+ww] = Z['ALLOW']
BAL = np.zeros((1536, 1536), bool); BAL[Z0w//4:Z0w//4+bh, X0w//4:X0w//4+bw] = Z['BALc']
ALR = np.zeros((H, W), bool)
for rn in ALLOWR:
    rx, rz = map(int, rn.split('.')[1:3]); ALR[rz*512:rz*512+512, rx*512:rx*512+512] = True
AL &= ALR; BAL &= ALR.reshape(1536, 4, 1536, 4).all((1, 3))
outside = dict(바닥=int(((NT >= 0) & ~AL).sum()), 덮개=int(((NC >= 0) & ~AL).sum()), 바이옴칸=int(((BT >= 0) & ~BAL).sum()))
log('허용 밖 편집', outside); assert sum(outside.values()) == 0
TWI6 = ('maple', 'copper', 'amber', 'russet', 'olive', 'old_lakebed')
BIONAMES = [('beartycoon:'+n if n in TWI6 else n) for n in J['BIONAMES']]     # 단풍 바이옴은 황혼 데이터팩 이름공간
def ns(n): return REG.get(n)
AIRS = {AIR, ns('cave_air')}
SWAPN = ('short_grass', 'tall_grass', 'fern', 'large_fern', 'short_dry_grass', 'tall_dry_grass', 'dead_bush', 'bush', 'snow')
DBL = ('tall_grass', 'large_fern')
STATS = dict(리전={}, 허용밖편집=outside)
for rn in ALLOWR:
    rx, rz = map(int, rn.split('.')[1:3])
    X0, Z0 = rx*512, rz*512
    sub_nt = NT[Z0:Z0+512, X0:X0+512]; sub_nc = NC[Z0:Z0+512, X0:X0+512]; sub_bt = BT[Z0//4:Z0//4+128, X0//4:X0//4+128]
    raw = (BK/rn).read_bytes()
    assert hashlib.sha256(raw).hexdigest() == BJ['리전'][rn]['백업해시'], rn
    st = dict(바닥=0, 바닥_불일치건너뜀=0, 덮개=0, 덮개_막힘건너뜀=0, 윗칸=0, 윗칸_막힘=0, 윗칸지움=0, 바이옴칸=0, 청크=0)
    patches = {}
    if (sub_nt >= 0).any() or (sub_nc >= 0).any() or (sub_bt >= 0).any():
        for i in range(1024):
            cxl, czl = i % 32, i//32
            lx0, lz0 = cxl*16, czl*16
            bnt = sub_nt[lz0:lz0+16, lx0:lx0+16]; bnc = sub_nc[lz0:lz0+16, lx0:lx0+16]; bbt = sub_bt[czl*4:czl*4+4, cxl*4:cxl*4+4]
            if not ((bnt >= 0).any() or (bnc >= 0).any() or (bbt >= 0).any()): continue
            pl = payload(raw, i)
            if pl is None: continue
            name, root = parse(pl)
            v = chunk_volume(root); nv = v.copy()
            gx0, gz0 = X0+lx0, Z0+lz0
            for lz in range(16):
                for lx in range(16):
                    gx, gz = gx0+lx, gz0+lz
                    y = int(G[gz, gx]); yi = y+64
                    if bnt[lz, lx] >= 0:
                        if REG.names[nv[yi, lz, lx]] == names[GIDN[gz, gx]]:
                            nv[yi, lz, lx] = KID[bnt[lz, lx]]; st['바닥'] += 1
                        else: st['바닥_불일치건너뜀'] += 1
                    if bnc[lz, lx] >= 0:
                        c = nv[yi+1, lz, lx]; cn = REG.names[c]
                        if c in AIRS or cn in SWAPN:
                            newc = KID[bnc[lz, lx]]; up = NU[gz, gx]
                            if up >= 0 and not (nv[yi+2, lz, lx] in AIRS or (cn in DBL and REG.names[nv[yi+2, lz, lx]] == cn)):
                                st['윗칸_막힘'] += 1; continue
                            if cn in DBL and REG.props[c].get('half') == 'lower' and REG.names[nv[yi+2, lz, lx]] == cn:
                                nv[yi+2, lz, lx] = AIR; st['윗칸지움'] += 1
                            if up >= 0: nv[yi+2, lz, lx] = KID[up]; st['윗칸'] += 1
                            nv[yi+1, lz, lx] = newc; st['덮개'] += 1
                        else: st['덮개_막힘건너뜀'] += 1
            bold = chunk_biomes(root); bnew = bold.copy()
            if bbt.shape == (4, 4) and (bbt >= 0).any():
                for bz in range(4):
                    for bx in range(4):
                        t_ = int(bbt[bz, bx])
                        if t_ < 0: continue
                        bid = BIO.get(BIONAMES[t_])
                        gmin = int(G[gz0+bz*4:gz0+bz*4+4, gx0+bx*4:gx0+bx*4+4].min())
                        cy = int(CAVEY[gz0+bz*4:gz0+bz*4+4, gx0+bx*4:gx0+bx*4+4].min())
                        if cy < 999: gmin = min(gmin, cy - 4)          # 폭포 동굴: 동굴 안도 지표 바이옴과 같게
                        c0 = max(0, (gmin-8+64)//4)
                        for c in range(c0, 96):
                            n_, k_ = c//4, (c % 4)*16+bz*4+bx
                            if bold[n_, k_] >= 0 and bnew[n_, k_] != bid: bnew[n_, k_] = bid; st['바이옴칸'] += 1
            delta = nv != v
            if not delta.any() and (bnew == bold).all(): continue
            if delta.any():
                for tag in ('fluid_ticks', 'block_ticks'):
                    if tag in root:
                        et, arr = root[tag][1]
                        root[tag] = (9, (et, [e for e in arr if not delta[gint(e, 'y')+64, gint(e, 'z') % 16, gint(e, 'x') % 16]]))
                store_volume(root, nv, v)
                top_ = 384-np.argmax((nv != AIR)[::-1], axis=0); top_[~(nv != AIR).any(0)] = 0
                root['Heightmaps'][1]['WORLD_SURFACE'] = (12, pack_heightmap(top_))
            if not (bnew == bold).all(): store_biomes(root, bnew, bold)
            patches[i] = serialize(name, root); st['청크'] += 1
    exp_ = build_region(raw, patches) if patches else raw
    st['만든해시'] = hashlib.sha256(exp_).hexdigest()
    if 'verify' in sys.argv:
        st['지금해시'] = hashlib.sha256((REGION/rn).read_bytes()).hexdigest(); st['같음'] = st['만든해시'] == st['지금해시']
    if WRITE:
        if patches:
            write_region(REGION/rn, raw, patches); st['저장'] = time.strftime('%Y-%m-%d %H:%M:%S', time.localtime((REGION/rn).stat().st_mtime))
            st['저장해시'] = hashlib.sha256((REGION/rn).read_bytes()).hexdigest()
        else:
            if hashlib.sha256((REGION/rn).read_bytes()).hexdigest() != hashlib.sha256(raw).hexdigest():
                (REGION/rn).write_bytes(raw)
            st['저장'] = '바뀐 청크 없음(백업과 같음)'
    STATS['리전'][rn] = st; log(rn, {k: v for k, v in st.items() if '해시' not in k})
(QA/('05-0B4_적용_기록.json' if WRITE else '05-0B4_적용_시험.json')).write_text(json.dumps(STATS, ensure_ascii=False, indent=1), encoding='utf8')
log('끝', '쓰기' if WRITE else '시험')
