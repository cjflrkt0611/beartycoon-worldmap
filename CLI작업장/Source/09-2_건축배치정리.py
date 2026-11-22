"""09-2 건축배치 세계 정리: 설치된 건물·흙길·나무·키 작은/큰 잔디를 걷는다. 엘프 고목과 큰 나무(고목 후보)는 남긴다.
순서(리전마다, 둘레 32칸을 같이 읽어 리전 경계의 나무도 한 덩어리로 판단, 쓰기는 자기 리전만):
 1. 건물: 설치 기록(log) 상자 + 여유 2칸 안을 작업장 세계(설치 전 상태)의 블록·블록 엔티티로 되돌림. 그 안 건물 개체(액자·갑옷 거치대·display 등, 작업장에 없는 UUID) 지움
 2. 흙길 dirt_path → 4방 이웃 지표 재질 중 가장 흔한 것(없으면 둘레 5×5, 그래도 없으면 잔디 블록). 위 눈 층은 그대로
 3. 나무: 자연 원목 덩어리(26방 연결) + 가장 가까운 줄기로 나눈 잎(잎 사이 8걸음 안) = 한 그루.
    남김: 엘프 고목(Editing/09-2/elder_wood.npy 덩어리), 줄기 3×3 이상·높이 25 이상(고목 후보), 인공 블록에 4면 이상 붙은 원목(구조물), 잎 없는 원목
    걷은 뒤: 붙은 덩굴·코코아·벌집·창백한 이끼, 잎 위 눈 층·이끼 카펫, 떠 있는 잎(남은 원목·받침 없음) 걷음. 물에 잠긴 칸은 물로.
    줄기 밑 흙(뿌리 흙 포함 3칸)은 둘레 지표 재질로
 4. short_grass, tall_grass → 공기
실행: python -I Source/09-2_건축배치정리.py [plan|write]   (plan = 쓰지 않고 수만)
결과: QA/09-2/정리_통계.json, QA/09-2/걷은나무.csv, QA/09-2/고목후보.csv"""
import sys, os, re, json, gzip, struct, collections, time, csv
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
from multiprocessing import Pool
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
import b31_io as io
AW = Path(os.path.expandvars(r'%APPDATA%\.minecraft\saves\BearTycoon_W07_건축배치'))
AR = AW/'dimensions/minecraft/overworld/region'; AE = AW/'dimensions/minecraft/overworld/entities'
WW = WS/'월드/BearTycoon_W07_6000/dimensions/minecraft/overworld'
WR, WE = WW/'region', WW/'entities'
QA = WS/'QA/09-2'; QA.mkdir(parents=True, exist_ok=True)
MODE = sys.argv[1] if len(sys.argv) > 1 else 'plan'
M = 32; BOXM = 2
t0 = time.time()
def log(*a): print(f'[{time.time()-t0:6.0f}s]', *a, flush=True)
# ---------------------------------------------------------------- 블록 분류
STONE = 'stone deepslate andesite diorite granite tuff calcite dripstone_block basalt smooth_basalt blackstone magma_block obsidian'.split()
SOIL = 'dirt grass_block podzol mycelium coarse_dirt rooted_dirt mud clay gravel sand red_sand sandstone red_sandstone terracotta snow_block moss_block pale_moss_block'.split()
OPEN = set('air cave_air void_air snow short_grass tall_grass fern large_fern bush firefly_bush leaf_litter sweet_berry_bush sugar_cane vine glow_lichen moss_carpet pale_moss_carpet pale_hanging_moss dead_bush short_dry_grass tall_dry_grass wildflowers pink_petals brown_mushroom red_mushroom cobweb hanging_roots dandelion poppy blue_orchid allium azure_bluet red_tulip orange_tulip white_tulip pink_tulip oxeye_daisy cornflower lily_of_the_valley sunflower lilac rose_bush peony torchflower open_eyeblossom closed_eyeblossom'.split())
NATX = set(STONE + SOIL) | OPEN | set('water lava fire ice packed_ice blue_ice powder_snow mangrove_roots muddy_mangrove_roots cocoa bee_nest cactus cactus_flower bamboo azalea flowering_azalea lily_pad seagrass tall_seagrass kelp kelp_plant pumpkin melon pointed_dripstone bedrock suspicious_sand suspicious_gravel spore_blossom big_dripleaf big_dripleaf_stem small_dripleaf mangrove_propagule'.split())
def is_natlog(n): return (n.endswith('_log') or n.endswith('_wood')) and not n.startswith('stripped_')
def is_natural(n):
    return n in NATX or n.endswith('_ore') or n.endswith('_leaves') or is_natlog(n) or (n.endswith('_terracotta') and 'glazed' not in n)
NONLIVING = {'item_frame', 'glow_item_frame', 'painting', 'armor_stand', 'block_display', 'item_display', 'text_display', 'interaction', 'marker', 'leash_knot',
             'minecart', 'chest_minecart', 'hopper_minecart', 'furnace_minecart', 'tnt_minecart', 'end_crystal'}
class LUT:
    """REG 번호 → 분류. REG가 늘면 다시 만든다."""
    def __init__(self): self.n = -1
    def up(self):
        N = io.REG.names
        if len(N) == self.n: return self
        self.n = len(N); P = io.REG.props
        f = lambda c: np.array([c(i, n) for i, n in enumerate(N)], bool)
        self.log = f(lambda i, n: is_natlog(n) or n == 'mangrove_roots')
        self.leaf = f(lambda i, n: n.endswith('_leaves'))
        self.open = f(lambda i, n: n in OPEN)
        self.ground = f(lambda i, n: n in STONE or n in SOIL)
        self.water = f(lambda i, n: n == 'water' or P[i].get('waterlogged') == 'true')
        self.art = f(lambda i, n: not is_natural(n))
        self.path = f(lambda i, n: n == 'dirt_path')
        self.grass = f(lambda i, n: n in ('short_grass', 'tall_grass'))
        self.attach = f(lambda i, n: n in ('cocoa', 'bee_nest'))
        self.vine = f(lambda i, n: n == 'vine')
        self.hang = f(lambda i, n: n == 'pale_hanging_moss')
        self.carpet = f(lambda i, n: n in ('snow', 'moss_carpet', 'pale_moss_carpet'))
        self.rooted = f(lambda i, n: n in ('dirt', 'rooted_dirt', 'coarse_dirt', 'podzol', 'grass_block', 'mud', 'moss_block', 'mycelium', 'snow_block', 'pale_moss_block'))
        self.fluid = f(lambda i, n: n in ('water', 'lava'))
        self.air = f(lambda i, n: n in ('air', 'cave_air', 'void_air'))
        return self
L = LUT()
AIR = io.AIR; WATER = io.REG.get('water', level=0)
GRASS_F = io.REG.get('grass_block', snowy='false'); GRASS_T = io.REG.get('grass_block', snowy='true')
DIRT = io.REG.get('dirt')
def norm_surface(i):
    n = io.REG.names[i]
    if n == 'grass_block': return GRASS_F
    if n in ('podzol', 'mycelium'): return io.REG.get(n, snowy='false')
    return i
# ---------------------------------------------------------------- 건물 상자
MAN = {m['n']: m for m in json.load(open(WS/'Editing/08-0_설치팩/목록.json', encoding='utf8'))}
def rot(x, z, R): return [(x, z), (-z, x), (-x, -z), (z, -x)][R % 4]
def read_log():
    # 정리 뒤엔 세계의 기록이 비어 있으므로 정리 전 백업의 기록을 쓴다
    f = WS/'백업/09-2/건축배치_정리전/data/bt_place/command_storage.dat'
    if not f.exists(): f = AW/'data/bt_place/command_storage.dat'
    name, root = io.parse(gzip.decompress(f.read_bytes()))
    s = root['data'][1]['contents'][1]['s'][1]; out = []
    for e in s['log'][1][1]:
        out.append(dict(n=e['n'][1], label=e['label'][1], **{k: io.gint(e, k) for k in ('x', 'y', 'z', 'r', 'u', 't')}))
    return out
def log_box(e):
    m = MAN[e['n']]; ax, ay, az = m['a']; R = (e['r']+m['rb']) % 4; xs, zs, ys = [], [], []
    for t in m['tiles']:
        ox, oy, oz = t['o']; sx, sy, sz = t['size']
        for c in (rot(ox-ax, oz-az, R), rot(ox+sx-1-ax, oz+sz-1-az, R)): xs.append(c[0]); zs.append(c[1])
        ys += [oy-ay, oy+sy-1-ay]
    return [e['x']+min(xs), e['y']+min(ys), e['z']+min(zs), e['x']+max(xs), e['y']+max(ys), e['z']+max(zs)]
# 기록 상자 밖 인공 덩어리 중 상자에 붙은 것(블록 비교 QA/09-2/차이덩어리.json): 로비 길드 회관 상자 동쪽 바로 밖 돌벽돌 6칸
EXTRA = [dict(label='(기록 밖) 길드 회관 상자 동쪽 돌벽돌 6칸', box=[3206, 197, 3242, 3206, 198, 3244])]
def all_boxes():
    LG = read_log(); out = []
    for e in LG:
        b = log_box(e); out.append(dict(label=e['label'], n=e['n'], at=[e['x'], e['y'], e['z']], r=e['r'], box=b))
    out += EXTRA
    for o in out:
        b = o['box']; o['boxm'] = [b[0]-BOXM, b[1]-BOXM, b[2]-BOXM, b[3]+BOXM, b[4]+BOXM, b[5]+BOXM]
    return out
# ---------------------------------------------------------------- 리전 읽기
def chunk_at(cache, base, X, Z):
    f = base/f'r.{X//512}.{Z//512}.mca'
    if f not in cache: cache[f] = f.read_bytes() if f.exists() else None
    raw = cache[f]
    if raw is None: return None
    return io.payload(raw, (Z % 512//16)*32 + X % 512//16)
def elder_mask(X0, Z0, S, Y0, Y1):
    E = np.load(WS/'Editing/09-2/elder_wood.npy').astype(np.int32)
    m = (E[:, 0] >= X0) & (E[:, 0] < X0+S) & (E[:, 2] >= Z0) & (E[:, 2] < Z0+S)
    E = E[m]; out = np.zeros((Y1-Y0, S, S), bool)
    y = E[:, 1]+64-Y0; k = (y >= 0) & (y < Y1-Y0)
    out[y[k], E[k, 2]-Z0, E[k, 0]-X0] = True
    return out
N6 = nd.generate_binary_structure(3, 1); N26 = np.ones((3, 3, 3), bool)
def dil6(a): return nd.binary_dilation(a, N6)
# ---------------------------------------------------------------- 리전 하나
def work(args):
    rx, rz, boxes = args
    S = 512+2*M; X0, Z0 = rx*512-M, rz*512-M
    st = collections.Counter(); trees = []; bigs = []; notes = collections.defaultdict(list)
    V = np.full((384, S, S), AIR, np.int32)
    cache = {}; own_raw = (AR/f'r.{rx}.{rz}.mca').read_bytes()
    bio = {}
    for cz in range(S//16):
        for cx in range(S//16):
            X, Z = X0+cx*16, Z0+cz*16
            p = chunk_at(cache, AR, X, Z)
            if p is None: continue
            r = io.parse(p)[1]
            V[:, cz*16:cz*16+16, cx*16:cx*16+16] = io.chunk_volume(r)
            if 2 <= cx < S//16-2 and 2 <= cz < S//16-2: bio[(cx-2, cz-2)] = io.chunk_biomes(r)
    cache.clear()
    V0 = V[:, M:M+512, M:M+512].copy()
    inner = (slice(None), slice(M, M+512), slice(M, M+512))
    # ---------- 1. 건물 되돌리기
    RESTORED = np.zeros((384, S, S), bool); wcache = {}; wbe = {}
    mybox = [b for b in boxes if not (b['boxm'][3] < X0 or b['boxm'][0] >= X0+S or b['boxm'][5] < Z0 or b['boxm'][2] >= Z0+S)]
    for b in mybox:
        x0, y0, z0, x1, y1, z1 = b['boxm']
        for cz in range(max(z0, Z0)//16, min(z1, Z0+S-1)//16+1):
            for cx in range(max(x0, X0)//16, min(x1, X0+S-1)//16+1):
                p = chunk_at(wcache, WR, cx*16, cz*16)
                if p is None: notes['작업장청크없음'].append((cx, cz)); continue
                wr = io.parse(p)[1]; wv = io.chunk_volume(wr)
                lx0, lz0 = cx*16-X0, cz*16-Z0
                xa, xb = max(x0, cx*16), min(x1, cx*16+15); za, zb = max(z0, cz*16), min(z1, cz*16+15)
                ya, yb = max(y0, -64)+64, min(y1, 319)+64
                sl = (slice(ya, yb+1), slice(za-Z0, zb-Z0+1), slice(xa-X0, xb-X0+1))
                wsl = (slice(ya, yb+1), slice(za-cz*16, zb-cz*16+1), slice(xa-cx*16, xb-cx*16+1))
                V[sl] = wv[wsl]; RESTORED[sl] = True
                if 'block_entities' in wr:
                    for e in wr['block_entities'][1][1]:
                        ex, ey, ez = io.gint(e, 'x'), io.gint(e, 'y'), io.gint(e, 'z')
                        if xa <= ex <= xb and za <= ez <= zb and ya <= ey+64 <= yb: wbe[(ex, ey, ez)] = e
    L.up()
    RI = RESTORED[inner]
    st['건물_되돌린칸'] = int(RI.sum()); st['건물_바뀐칸'] = int((V[inner] != V0)[RI].sum())
    # ---------- 2. 흙길
    L.up()
    def surface_cands(y, z, x, Vv):
        c = []
        for dz, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
            zz, xx = z+dz, x+dx
            if not (0 <= zz < S and 0 <= xx < S): continue
            for yy in (y, y-1, y+1):
                if not 1 <= yy < 383: continue
                b = Vv[yy, zz, xx]
                if L.ground[b] and not L.path[b] and L.open[Vv[yy+1, zz, xx]]:
                    c.append(norm_surface(int(b))); break
                if not L.open[b]: break
        return c
    py, pz, px = np.nonzero(L.path[V])
    todo = list(zip(py.tolist(), pz.tolist(), px.tolist())); st['흙길_읽은칸(둘레포함)'] = len(todo)
    for it in range(40):
        if not todo: break
        nxt = []; sets = []
        for (y, z, x) in todo:
            c = surface_cands(y, z, x, V)
            if c: sets.append((y, z, x, collections.Counter(c).most_common(1)[0][0]))
            else: nxt.append((y, z, x))
        for y, z, x, b in sets: V[y, z, x] = b
        if len(nxt) == len(todo): break
        todo = nxt
    for (y, z, x) in todo:   # 둘레 5×5 지표 / 잔디
        win = V[y-1:y+2, max(0, z-2):z+3, max(0, x-2):x+3].ravel(); g = [norm_surface(int(b)) for b in win if L.ground[b] and not L.path[b]]
        V[y, z, x] = collections.Counter(g).most_common(1)[0][0] if g else GRASS_F
        st['흙길_둘레5x5채움'] += 1
    L.up()
    pm = L.path[V0]
    st['흙길_걷은칸'] = int(pm.sum())
    if pm.any():
        rep = collections.Counter(io.REG.names[b] for b in V[inner][pm].tolist()); st.update({f'흙길→{k}': v for k, v in rep.items()})
        # 길 옆 다른 길 재질(건드리지 않음, 수만)
        near = dil6(np.pad(pm, 1))[1:-1, 1:-1, 1:-1] & ~pm
        for nm_ in ('gravel', 'coarse_dirt', 'cobblestone', 'mossy_cobblestone', 'stone_brick_stairs', 'cobblestone_stairs', 'stone_bricks', 'stone_brick_slab'):
            ids = [i for i, n in enumerate(io.REG.names) if n == nm_]
            k = int(np.isin(V0[near], ids).sum())
            if k: st[f'흙길옆_{nm_}'] = k
    # ---------- 3. 나무
    L.up()
    TL = L.log[V]; TF = L.leaf[V]
    ys = np.nonzero((TL | TF).any((1, 2)))[0]
    if len(ys):
        Y0, Y1 = max(1, ys.min()-4), min(383, ys.max()+3)
        Vc = V[Y0:Y1]; Lg = TL[Y0:Y1]; Lf = TF[Y0:Y1]; del TL, TF
        lab, n = nd.label(Lg, N26)
        EM = elder_mask(X0, Z0, S, Y0, Y1)
        elder_ids = set(np.unique(lab[EM & Lg]).tolist()) - {0}
        A = np.where(Lg, lab, 0)
        for k in range(8):
            D = nd.grey_dilation(A, footprint=N26)
            A = np.where(Lf & (A == 0), D, A)
        nleaf = np.bincount(A[Lf], minlength=n+1)
        nlog = np.bincount(lab[Lg], minlength=n+1)
        ART = L.art[Vc]
        contact = np.bincount(lab[Lg & dil6(ART)], minlength=n+1)
        objs = nd.find_objects(lab); objA = nd.find_objects(A)
        keep = np.zeros(n+1, bool); keep[0] = True; kind = {}
        for i in range(1, n+1):
            if i in elder_ids: keep[i] = True; kind[i] = '고목'; continue
            if nleaf[i] < 4: keep[i] = True; kind[i] = '잎없음'; continue
            if contact[i] >= 4: keep[i] = True; kind[i] = '구조물'; continue
            sl = objs[i-1]; slA = objA[i-1] if objA[i-1] is not None else sl
            hgt = max(sl[0].stop, slA[0].stop) - sl[0].start
            if hgt >= 25 and nlog[i] >= 9*12:
                sub = lab[sl] == i; thick = False
                for yy in range(min(8, sub.shape[0])):
                    if nd.binary_erosion(sub[yy], np.ones((3, 3), bool)).any(): thick = True; break
                if thick: keep[i] = True; kind[i] = '고목후보'; continue
            kind[i] = '나무'
        REM = (Lg & ~keep[lab]) | (Lf & ~keep[A])
        def base_of(i):
            sl = objs[i-1]; sub = lab[sl] == i; yy = int(np.nonzero(sub.any((1, 2)))[0][0])
            zz, xx = np.nonzero(sub[yy]); return sl[0].start+yy+Y0, int(round(zz.mean()))+sl[1].start, int(round(xx.mean()))+sl[2].start
        for i in range(1, n+1):
            if kind[i] == '잎없음' or kind[i] == '고목': continue
            by, bz, bx = base_of(i)
            if not (M <= bz < M+512 and M <= bx < M+512): continue
            sl = objs[i-1]; slA = objA[i-1] if objA[i-1] is not None else sl
            sp = io.REG.names[int(Vc[by-Y0, bz, bx])] if Lg[by-Y0, bz, bx] else io.REG.names[int(np.bincount(Vc[sl][lab[sl] == i]).argmax())]
            b = bio.get(((bx-M)//16, (bz-M)//16)); bn = ''
            if b is not None:
                q = (by)//4; bn = io.BIO.names[b[q//4, (q % 4)*16 + ((bz-M) % 16//4)*4 + (bx-M) % 16//4]] if b[q//4, 0] >= 0 else ''
            row = dict(x=bx+X0, y=by-64, z=bz+Z0, 줄기=sp, 원목칸=int(nlog[i]), 잎칸=int(nleaf[i]),
                       꼭대기Y=max(sl[0].stop, slA[0].stop)+Y0-1-64, 바이옴=bn.split(':')[-1])
            if kind[i] == '나무': trees.append(row)
            elif kind[i] == '고목후보': bigs.append(row)
            else: notes['구조물에붙은원목'].append(row)
        st['잎없는원목덩어리'] = sum(1 for i in range(1, n+1) if kind[i] == '잎없음' and objs[i-1][1].start < M+512 and objs[i-1][1].stop > M and objs[i-1][2].start < M+512 and objs[i-1][2].stop > M)
        # 떠 있는 잎: 남은 잎 덩어리 중 남은 원목에 닿지 않고 받침(잎·열린 칸이 아닌 블록)이 없는 것
        RL = Lf & ~REM
        solid = ~L.open[Vc] & ~Lf & ~(Lg & REM) & ~L.water[Vc] | (Lg & ~REM)
        sup = RL & dil6(solid)
        llab, ln = nd.label(RL, N26)
        okc = np.zeros(ln+1, bool); okc[np.unique(llab[sup])] = True; okc[0] = True
        FLO = RL & ~okc[llab]
        REM |= FLO
        st['떠있는잎_걷은칸'] = int(FLO[:, M:M+512, M:M+512].sum())
        # 붙은 것: 코코아·벌집(닿음), 덩굴·창백한 이끼(받침 잃음), 위 눈 층·이끼 카펫
        att = np.zeros_like(REM)
        for it in range(64):
            gone = REM | att
            a1 = L.attach[Vc] & dil6(gone) & ~att
            above_gone = np.zeros_like(gone); above_gone[1:] = gone[:-1]   # 아래가 걷힘
            a2 = L.carpet[Vc] & above_gone & ~att
            # 덩굴: 옆/위가 남은 고체(잎 포함) 또는 위가 남은 덩굴이면 붙어 있음
            vn = L.vine[Vc] & ~att
            keepsolid = (~L.open[Vc] & ~gone & ~L.water[Vc]) | (Lf & ~gone) | (Lg & ~gone)
            side = np.zeros_like(vn)
            for dz, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
                side |= np.roll(keepsolid, (dz, dx), (1, 2))
            up = np.zeros_like(vn); up[:-1] = keepsolid[1:]
            upv = np.zeros_like(vn); upv[:-1] = (L.vine[Vc] & ~gone)[1:]
            near_gone = dil6(gone)
            a3 = vn & near_gone & ~side & ~up & ~upv
            hm = L.hang[Vc] & ~att; uph = np.zeros_like(hm); uph[:-1] = gone[1:]
            a4 = hm & uph
            new = a1 | a2 | a3 | a4
            if not new.any(): break
            att |= new
        st['붙은것_걷은칸'] = int(att[:, M:M+512, M:M+512].sum())
        for nm_, lut in (('덩굴', L.vine), ('코코아·벌집', L.attach), ('눈층·카펫', L.carpet), ('창백한이끼', L.hang)):
            st[f'붙은것_{nm_}'] = int((att & lut[Vc])[:, M:M+512, M:M+512].sum())
        ALL = REM | att
        wet = ALL & L.water[Vc]
        st['나무_원목칸'] = int((REM & Lg)[:, M:M+512, M:M+512].sum()); st['나무_잎칸'] = int((REM & Lf)[:, M:M+512, M:M+512].sum())
        st['물에잠긴칸→물'] = int(wet[:, M:M+512, M:M+512].sum())
        Vc[ALL] = AIR; Vc[wet] = WATER
        # 줄기 밑 흙 → 둘레 지표
        L.up()
        RG = REM & Lg
        below = np.zeros_like(RG); below[:-1] = RG[1:]
        gy, gz, gx = np.nonzero(below & L.rooted[Vc])
        fixed = 0
        for y, z, x in zip(gy.tolist(), gz.tolist(), gx.tolist()):
            c = surface_cands(y+Y0, z, x, V)
            if not c:
                win = V[y+Y0-1:y+Y0+2, max(0, z-3):z+4, max(0, x-3):x+4].ravel()
                c = [norm_surface(int(b)) for b in win if L.ground[b] and not L.path[b] and io.REG.names[b] not in ('rooted_dirt',)]
            tgt = collections.Counter(c).most_common(1)[0][0] if c else GRASS_F
            if Vc[y, z, x] != tgt:
                Vc[y, z, x] = tgt; fixed += (M <= z < M+512 and M <= x < M+512)
            for d in (1, 2, 3):   # 뿌리 흙
                if y-d >= 0 and io.REG.names[Vc[y-d, z, x]] == 'rooted_dirt': Vc[y-d, z, x] = DIRT; st['뿌리흙→흙'] += (M <= z < M+512 and M <= x < M+512)
        st['줄기밑흙_고친칸'] = fixed
        st['고목후보'] = len(bigs); st['걷은나무'] = len(trees)
        del lab, A, Lg, Lf, REM, att, ALL
    # ---------- 4. 잔디
    L.up()
    g = L.grass[V]
    st['잔디_short'] = int((g & (V == io.REG.get('short_grass')))[inner].sum())
    st['잔디_tall칸'] = int(g[inner].sum()) - st['잔디_short']
    V[g] = AIR
    # 다른 식물·나무 아닌 것 수(남김)
    L.up(); vi = V[inner]
    for nm_ in ('fern', 'large_fern', 'bush', 'firefly_bush', 'dead_bush', 'short_dry_grass', 'tall_dry_grass', 'leaf_litter', 'sweet_berry_bush', 'cactus', 'bamboo', 'brown_mushroom_block', 'red_mushroom_block', 'mushroom_stem'):
        ids = [i for i, nn in enumerate(io.REG.names) if nn == nm_]
        k = int(np.isin(vi, ids).sum())
        if k: st[f'남김_{nm_}'] = k
    flw = [i for i, nn in enumerate(io.REG.names) if nn in OPEN and nn not in ('air', 'cave_air', 'void_air', 'snow', 'vine', 'glow_lichen', 'moss_carpet', 'pale_moss_carpet', 'cobweb', 'hanging_roots', 'short_grass', 'tall_grass', 'fern', 'large_fern', 'bush', 'firefly_bush', 'dead_bush', 'short_dry_grass', 'tall_dry_grass', 'leaf_litter', 'sweet_berry_bush', 'sugar_cane', 'brown_mushroom', 'red_mushroom', 'pale_hanging_moss')]
    st['남김_꽃'] = int(np.isin(vi, flw).sum())
    # ---------- 쓰기
    VN = V[inner]; del V
    D = VN != V0
    st['바뀐칸'] = int(D.sum())
    patches = {}
    for cz in range(32):
        for cx in range(32):
            sl = (slice(None), slice(cz*16, cz*16+16), slice(cx*16, cx*16+16))
            d = D[sl]; rmask = RI[sl]
            if not d.any() and not (rmask.any() and wbe): continue
            i = cz*32+cx; p = io.payload(own_raw, i)
            if p is None: continue
            name, root = io.parse(p)
            v = io.chunk_volume(root); new = VN[sl].astype(np.int32)
            assert (v == V0[sl]).all()
            kill = d | rmask
            for tag in ('fluid_ticks', 'block_ticks'):
                if tag in root:
                    et, arr = root[tag][1]; root[tag] = (9, (et, [e for e in arr if not kill[io.gint(e, 'y')+64, io.gint(e, 'z') % 16, io.gint(e, 'x') % 16]]))
            et, arr = root['block_entities'][1] if 'block_entities' in root else (10, [])
            keepb = [e for e in arr if not kill[io.gint(e, 'y')+64, io.gint(e, 'z') % 16, io.gint(e, 'x') % 16]]
            st['블록엔티티_지움'] += len(arr)-len(keepb)
            X, Z = rx*512+cx*16, rz*512+cz*16
            for (ex, ey, ez), e in wbe.items():
                if X <= ex < X+16 and Z <= ez < Z+16 and rmask[ey+64, ez-Z, ex-X]:
                    keepb.append(e); st['블록엔티티_작업장에서'] += 1
            root['block_entities'] = (9, (10, keepb)) if keepb else (9, (et if et else 10, []))
            if not d.any():
                if len(keepb) == len(arr): continue
            io.store_volume(root, new, v)
            nonair = ~L.up().air[new]; t_ = 384-np.argmax(nonair[::-1], axis=0); t_[~nonair.any(0)] = 0
            hms = root['Heightmaps'][1]; hms['WORLD_SURFACE'] = (12, io.pack_heightmap(t_))
            for k in ('MOTION_BLOCKING', 'MOTION_BLOCKING_NO_LEAVES', 'OCEAN_FLOOR'): hms.pop(k, None)
            for s in root['sections'][1][1]:
                for k in ('BlockLight', 'SkyLight'): s.pop(k, None)
            root['isLightOn'] = (1, b'\x00')
            patches[i] = io.serialize(name, root)
    st['바뀐청크'] = len(patches)
    # 엔티티
    epatch = {}; ef = AE/f'r.{rx}.{rz}.mca'
    eraw = ef.read_bytes() if ef.exists() else None
    if eraw:
        wuu = set()
        wf = WE/f'r.{rx}.{rz}.mca'
        if mybox and wf.exists():
            wraw = wf.read_bytes()
            for i in range(1024):
                p = io.payload(wraw, i)
                if p is None: continue
                r = io.parse(p)[1]
                for e in r.get('Entities', (9, (10, [])))[1][1]:
                    if 'UUID' in e: wuu.add(bytes(e['UUID'][1]))
        for i in range(1024):
            p = io.payload(eraw, i)
            if p is None: continue
            name, root = io.parse(p)
            if 'Entities' not in root: continue
            et, arr = root['Entities'][1]; keepe = []
            for e in arr:
                tid = e['id'][1].split(':')[-1] if 'id' in e else ''
                pos = [struct.unpack('>d', q)[0] for q in e['Pos'][1][1]] if 'Pos' in e else [0, 0, 0]
                tags = [t for t in e['Tags'][1][1]] if 'Tags' in e else []
                inb = any(b['boxm'][0] <= pos[0] < b['boxm'][3]+1 and b['boxm'][1] <= pos[1] < b['boxm'][4]+1 and b['boxm'][2] <= pos[2] < b['boxm'][5]+1 for b in mybox)
                drop = (any(str(t).startswith('bt_') for t in tags) and tid in NONLIVING) or \
                       (inb and tid in NONLIVING and not ('UUID' in e and bytes(e['UUID'][1]) in wuu))
                if drop: st[f'개체지움_{tid}'] += 1
                else: keepe.append(e)
            if len(keepe) != len(arr):
                root['Entities'] = (9, (et, keepe)); epatch[i] = io.serialize(name, root)
    if MODE == 'write':
        if patches: io.write_region(AR/f'r.{rx}.{rz}.mca', own_raw, patches)
        if epatch: io.write_region(ef, eraw, epatch)
    return f'r.{rx}.{rz}', dict(st), trees, bigs, {k: v for k, v in notes.items()}
if __name__ == '__main__':
    boxes = all_boxes()
    json.dump(boxes, open(QA/'건물상자.json', 'w', encoding='utf8'), ensure_ascii=False, indent=0)
    fs = sorted(AR.glob('r.*.mca'))
    jobs = [(int(f.name.split('.')[1]), int(f.name.split('.')[2]), boxes) for f in fs]
    if len(sys.argv) > 2: jobs = [j for j in jobs if f'r.{j[0]}.{j[1]}' in sys.argv[2:]]
    log('건물상자', len(boxes), '리전', len(jobs), MODE)
    ALL = {}; TR = []; BG = []; NT = collections.defaultdict(list); tot = collections.Counter()
    with Pool(int(os.environ.get('P', 4))) as p:
        for rn, st, tr, bg, nt in p.imap_unordered(work, jobs):
            ALL[rn] = st; TR += tr; BG += bg; tot.update(st)
            for k, v in nt.items(): NT[k] += v
            log(rn, {k: st.get(k, 0) for k in ('건물_바뀐칸', '흙길_걷은칸', '걷은나무', '고목후보', '잔디_short', '잔디_tall칸', '바뀐청크')})
    J = dict(모드=MODE, 합계=dict(tot), 리전=ALL, 메모={k: v[:200] for k, v in NT.items()}, 메모수={k: len(v) for k, v in NT.items()})
    tag = '' if MODE == 'write' else '_시험'
    json.dump(J, open(QA/f'정리_통계{tag}.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1, default=int)
    for fn, rows in ((f'걷은나무{tag}.csv', TR), (f'고목후보{tag}.csv', BG)):
        with open(QA/fn, 'w', newline='', encoding='utf-8-sig') as fh:
            w = csv.writer(fh); w.writerow(['x', 'y', 'z', '줄기', '원목칸', '잎칸', '꼭대기Y', '바이옴'])
            for r in sorted(rows, key=lambda r: (r['x'], r['z'])): w.writerow([r[k] for k in ('x', 'y', 'z', '줄기', '원목칸', '잎칸', '꼭대기Y', '바이옴')])
    log('끝', dict(tot.most_common(40)))
