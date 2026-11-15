"""05-0A2 강도 시험 적용: Editing/05-0A2_지면설계.npz·json 을 작업장 월드에 쓴다. 늘 백업/05-0시험/(05-0A 전 작업장)에서 다시 만든다.
05-0A_적용.py 와 같은 방식(지면 맨 위 → 덮개 → 두 칸 윗부분 → 바이옴 → WORLD_SURFACE). 허용 9리전만, 바뀐 청크가 없는 리전은 쓰지 않음. r.9.3 절대 안 씀.
실행: python -I Source/05-0A2_적용.py [write|verify]"""
import sys, json, time, hashlib
from pathlib import Path
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
import numpy as np
from b31_io import *
WRITE = 'write' in sys.argv
REGION = WS/'월드/BearTycoon_W07_6000/dimensions/minecraft/overworld/region'; BK = WS/'백업/05-0시험'; ED = WS/'Editing'; QA = WS/'QA'
t0 = time.time()
def log(*a): print(f'[{time.time()-t0:5.0f}s]', *a, flush=True)
J = json.loads((ED/'05-0A2_지면설계.json').read_text(encoding='utf8')); Z = np.load(ED/'05-0A2_지면설계.npz')
BJ = json.loads((QA/'05-0A_백업.json').read_text(encoding='utf8'))
ALLOW = [r+'.mca' for r in ['r.1.4', 'r.2.4', 'r.3.4', 'r.3.5', 'r.7.2', 'r.7.3', 'r.8.3', 'r.9.5', 'r.10.5']]
assert 'r.9.3.mca' not in ALLOW
S = np.load(ED/'05-0A_판독.npz'); G = S['g'].astype(np.int32); GIDN = S['gid']
names = json.loads((ED/'05-0A_블록이름.json').read_text(encoding='utf8'))
def key_state(k):
    k = k.replace('minecraft:', '')
    if '[' not in k: return REG.get(k)
    nm, rest = k.split('[', 1)
    return REG.get(nm, **dict(kv.split('=') for kv in rest[:-1].split(',')))
KID = np.array([key_state(k) for k in J['KEYS']], np.int32)
H = W = 6000
NT = np.full((H, W), -1, np.int32); NC = NT.copy(); NU = NT.copy()
BT = np.full((1500, 1500), -1, np.int32)
for zn, zi in J['구역'].items():
    x0, z0 = zi['x0'], zi['z0']
    nt = Z[f'{zn}|NT']; h, w = nt.shape
    NT[z0:z0+h, x0:x0+w] = np.where(nt >= 0, nt, NT[z0:z0+h, x0:x0+w])
    nc = Z[f'{zn}|NC']; NC[z0:z0+h, x0:x0+w] = np.where(nc >= 0, nc, NC[z0:z0+h, x0:x0+w])
    nu = Z[f'{zn}|NU']; NU[z0:z0+h, x0:x0+w] = np.where(nu >= 0, nu, NU[z0:z0+h, x0:x0+w])
    bt = Z[f'{zn}|BIO']; bh, bw = bt.shape
    sub = BT[z0//4:z0//4+bh, x0//4:x0//4+bw]; BT[z0//4:z0//4+bh, x0//4:x0//4+bw] = np.where(bt[:sub.shape[0], :sub.shape[1]] >= 0, bt[:sub.shape[0], :sub.shape[1]], sub)
# 허용 밖 편집 0 확인
AL = np.zeros((H, W), bool)
for rn in ALLOW:
    rx, rz = map(int, rn.split('.')[1:3]); AL[rz*512:rz*512+512, rx*512:rx*512+512] = True
ALc = AL[::4, ::4]
outside = dict(바닥=int(((NT >= 0) & ~AL).sum()), 덮개=int(((NC >= 0) & ~AL).sum()), 바이옴칸=int(((BT >= 0) & ~ALc).sum()))
log('허용 밖 편집', outside); assert sum(outside.values()) == 0
BIONAMES = J['BIONAMES']
def ns(n): return REG.get(n)
AIRS = {AIR, ns('cave_air')}
REPLACEABLE_COV = {AIR, ns('short_grass'), ns('fern')}
STATS = dict(리전={}, 허용밖편집=outside)
for rn in ALLOW:
    rx, rz = map(int, rn.split('.')[1:3])
    X0, Z0 = rx*512, rz*512
    sub_nt = NT[Z0:Z0+512, X0:X0+512]; sub_nc = NC[Z0:Z0+512, X0:X0+512]; sub_bt = BT[Z0//4:Z0//4+128, X0//4:X0//4+128]
    raw = (BK/rn).read_bytes()
    assert hashlib.sha256(raw).hexdigest() == BJ['리전'][rn]['백업해시'], rn
    st = dict(바닥=0, 바닥_불일치건너뜀=0, 덮개=0, 덮개_막힘건너뜀=0, 윗칸=0, 윗칸_막힘=0, 바이옴칸=0, 청크=0)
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
                        c = nv[yi+1, lz, lx]
                        if c in REPLACEABLE_COV or REG.names[c] in ('short_grass', 'tall_grass', 'fern', 'large_fern', 'snow') and REG.names[KID[bnc[lz, lx]]] == 'air':
                            newc = KID[bnc[lz, lx]]
                            if REG.names[c] in ('tall_grass', 'large_fern') and REG.props[c].get('half') == 'lower' and REG.names[nv[yi+2, lz, lx]] == REG.names[c]:
                                nv[yi+2, lz, lx] = AIR
                            up = NU[gz, gx]
                            if up >= 0:
                                if nv[yi+2, lz, lx] in AIRS: nv[yi+2, lz, lx] = KID[up]; st['윗칸'] += 1
                                else: st['윗칸_막힘'] += 1; continue
                            nv[yi+1, lz, lx] = newc; st['덮개'] += 1
                        else: st['덮개_막힘건너뜀'] += 1
            bold = chunk_biomes(root); bnew = bold.copy()
            for bz in range(4):
                for bx in range(4):
                    t_ = int(bbt[bz, bx]) if bbt.shape == (4, 4) else -1
                    if t_ < 0: continue
                    bid = BIO.get(BIONAMES[t_])
                    gmin = int(G[gz0+bz*4:gz0+bz*4+4, gx0+bx*4:gx0+bx*4+4].min())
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
            store_biomes(root, bnew, bold)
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
            st['저장'] = '바뀐 청크 없음(쓰지 않음)'
    STATS['리전'][rn] = st; log(rn, st)
(QA/('05-0A2_적용_기록.json' if WRITE else '05-0A2_적용_시험.json')).write_text(json.dumps(STATS, ensure_ascii=False, indent=1), encoding='utf8')
log('끝', '쓰기' if WRITE else '시험')
