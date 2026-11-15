"""05-0A3 적용: Editing/05-0A3_지면설계.npz·json 을 작업장 월드에 쓴다. 늘 백업/05-0A3/(지금 작업장 = 05-0A2 적용 상태)에서 다시 만든다.
05-0A2_적용.py 와 같은 방식(지면 맨 위 → 덮개 → 두 칸 윗부분 → WORLD_SURFACE). 바이옴은 쓰지 않는다. 대상 6리전만, r.9.3 은 읽지도 쓰지도 않음.
덮개 바꿈: 지금 칸이 공기·풀·고사리·큰 풀·큰 고사리·마른 풀·고사 관목·덤불일 때만(꽃·깔개·그 밖은 건드리지 않음). 아래 칸이 두 칸 식물이면 윗칸을 지움.
실행: python -I Source/05-0A3_적용.py [write|verify]"""
import sys, json, time, hashlib
from pathlib import Path
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
import numpy as np
from b31_io import *
WRITE = 'write' in sys.argv
REGION = WS/'월드/BearTycoon_W07_6000/dimensions/minecraft/overworld/region'; BK = WS/'백업/05-0A3'; ED = WS/'Editing'; QA = WS/'QA'
t0 = time.time()
def log(*a): print(f'[{time.time()-t0:5.0f}s]', *a, flush=True)
J = json.loads((ED/'05-0A3_지면설계.json').read_text(encoding='utf8')); Z = np.load(ED/'05-0A3_지면설계.npz')
BJ = json.loads((QA/'05-0A3_백업.json').read_text(encoding='utf8'))
ALLOW = [r+'.mca' for r in ['r.0.3', 'r.8.5', 'r.1.4', 'r.2.4', 'r.9.5', 'r.10.5']]
assert 'r.9.3.mca' not in ALLOW
S = np.load(ED/'05-0A3_전판독.npz'); G = S['g'].astype(np.int32); GIDN = S['gid']
names = json.loads((ED/'05-0A3_전블록이름.json').read_text(encoding='utf8'))
def key_state(k):
    k = k.replace('minecraft:', '')
    if '[' not in k: return REG.get(k)
    nm, rest = k.split('[', 1)
    return REG.get(nm, **dict(kv.split('=') for kv in rest[:-1].split(',')))
KID = np.array([key_state(k) for k in J['KEYS']], np.int32)
H = W = 6000
NT = np.full((H, W), -1, np.int32); NC = NT.copy(); NU = NT.copy()
for zn, zi in J['구역'].items():
    x0, z0 = zi['x0'], zi['z0']
    nt = Z[f'{zn}|NT']; h, w = nt.shape
    NT[z0:z0+h, x0:x0+w] = np.where(nt >= 0, nt, NT[z0:z0+h, x0:x0+w])
    nc = Z[f'{zn}|NC']; NC[z0:z0+h, x0:x0+w] = np.where(nc >= 0, nc, NC[z0:z0+h, x0:x0+w])
    nu = Z[f'{zn}|NU']; NU[z0:z0+h, x0:x0+w] = np.where(nu >= 0, nu, NU[z0:z0+h, x0:x0+w])
AL = np.zeros((H, W), bool)
for rn in ALLOW:
    rx, rz = map(int, rn.split('.')[1:3]); AL[rz*512:rz*512+512, rx*512:rx*512+512] = True
outside = dict(바닥=int(((NT >= 0) & ~AL).sum()), 덮개=int(((NC >= 0) & ~AL).sum()))
log('허용 밖 편집', outside); assert sum(outside.values()) == 0
def ns(n): return REG.get(n)
AIRS = {AIR, ns('cave_air')}
SWAPN = ('short_grass', 'tall_grass', 'fern', 'large_fern', 'short_dry_grass', 'tall_dry_grass', 'dead_bush', 'bush')
DBL = ('tall_grass', 'large_fern')
STATS = dict(리전={}, 허용밖편집=outside)
for rn in ALLOW:
    rx, rz = map(int, rn.split('.')[1:3])
    X0, Z0 = rx*512, rz*512
    sub_nt = NT[Z0:Z0+512, X0:X0+512]; sub_nc = NC[Z0:Z0+512, X0:X0+512]
    raw = (BK/rn).read_bytes()
    assert hashlib.sha256(raw).hexdigest() == BJ['리전'][rn]['백업해시'], rn
    st = dict(바닥=0, 바닥_불일치건너뜀=0, 덮개=0, 덮개_막힘건너뜀=0, 윗칸=0, 윗칸_막힘=0, 윗칸지움=0, 청크=0)
    patches = {}
    if (sub_nt >= 0).any() or (sub_nc >= 0).any():
        for i in range(1024):
            cxl, czl = i % 32, i//32
            lx0, lz0 = cxl*16, czl*16
            bnt = sub_nt[lz0:lz0+16, lx0:lx0+16]; bnc = sub_nc[lz0:lz0+16, lx0:lx0+16]
            if not ((bnt >= 0).any() or (bnc >= 0).any()): continue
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
            delta = nv != v
            if not delta.any(): continue
            for tag in ('fluid_ticks', 'block_ticks'):
                if tag in root:
                    et, arr = root[tag][1]
                    root[tag] = (9, (et, [e for e in arr if not delta[gint(e, 'y')+64, gint(e, 'z') % 16, gint(e, 'x') % 16]]))
            store_volume(root, nv, v)
            top_ = 384-np.argmax((nv != AIR)[::-1], axis=0); top_[~(nv != AIR).any(0)] = 0
            root['Heightmaps'][1]['WORLD_SURFACE'] = (12, pack_heightmap(top_))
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
                (REGION/rn).write_bytes(raw)        # 바뀐 청크가 없으면 백업 그대로
            st['저장'] = '바뀐 청크 없음(백업과 같음)'
    STATS['리전'][rn] = st; log(rn, st)
(QA/('05-0A3_적용_기록.json' if WRITE else '05-0A3_적용_시험.json')).write_text(json.dumps(STATS, ensure_ascii=False, indent=1), encoding='utf8')
log('끝', '쓰기' if WRITE else '시험')
