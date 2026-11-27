"""12-1 공통: 정본 작업본(샌드박스) 상자 읽기·쓰기, 잠금, 지면 판독, 그림(위에서·눈높이).
원본(정본 백업)은 읽기만. 쓰는 곳은 월드\정본작업본_12-1\region 뿐.
다른 스크립트에서:  C = load_common()  (importlib, 파일 이름에 '-'가 있어 import 문을 못 씀)
"""
import sys, os, json, hashlib, shutil, struct, gzip, time
from pathlib import Path
import numpy as np
ROOT = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장')
sys.path.insert(0, str(ROOT / 'Source'))
import b31_io as io
from scipy import ndimage as nd

WORLD = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\output\월드정본\BearTycoon_W07_건축배치_정본_20261127_1429')
SRC = WORLD / 'dimensions/minecraft/overworld/region'
DST = ROOT / '월드/정본작업본_12-1/region'
ED = ROOT / 'Editing/12-1'
PV = ROOT / 'Preview/12-1'
QA = ROOT / 'QA'
for p in (DST, ED, PV, QA): p.mkdir(parents=True, exist_ok=True)
R = io.REG
AIR = io.AIR


def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def ensure_region(rx, rz):
    """작업본에 리전이 없으면 원본에서 복사하고 시작 해시를 적는다."""
    n = f'r.{rx}.{rz}.mca'
    d = DST / n
    if not d.exists():
        s = SRC / n
        if not s.exists(): return None
        shutil.copy2(s, d)
        h1, h2 = sha(s), sha(d)
        assert h1 == h2, ('복사 해시 다름', n)
        with open(QA / '12-1_시작해시.txt', 'a', encoding='utf8') as f:
            f.write(f'{n}\t{h1}\t원본=사본\t{time.strftime("%Y-%m-%d %H:%M:%S")}\n')
    return d


# ---------------- 블록 분류 ----------------
AIRS = {'air', 'cave_air', 'void_air'}
NATURAL = set('''grass_block dirt coarse_dirt podzol rooted_dirt mud moss_block pale_moss_block sand red_sand gravel clay sandstone
red_sandstone stone andesite diorite granite tuff deepslate calcite snow_block powder_snow ice packed_ice blue_ice basalt
smooth_basalt blackstone magma_block obsidian crying_obsidian terracotta mycelium bedrock dripstone_block pointed_dripstone
amethyst_block budding_amethyst muddy_mangrove_roots suspicious_sand suspicious_gravel netherrack soul_sand soul_soil
cobblestone mossy_cobblestone cobbled_deepslate infested_stone infested_deepslate sculk mud_bricks_no'''.split())
NATURAL.discard('mud_bricks_no')
FLUIDS = {'water', 'lava', 'bubble_column'}
WATERPL = {'seagrass', 'tall_seagrass', 'kelp', 'kelp_plant'}
COVER = set('''short_grass tall_grass fern large_fern snow dandelion poppy cornflower oxeye_daisy azure_bluet allium
lily_of_the_valley sweet_berry_bush dead_bush short_dry_grass tall_dry_grass bush firefly_bush wildflowers leaf_litter
pink_petals blue_orchid red_tulip orange_tulip white_tulip pink_tulip sunflower lilac rose_bush peony brown_mushroom
red_mushroom sugar_cane cactus cactus_flower bamboo vine glow_lichen moss_carpet pale_moss_carpet pale_hanging_moss lily_pad
big_dripleaf big_dripleaf_stem small_dripleaf spore_blossom hanging_roots cave_vines cave_vines_plant azalea
flowering_azalea mangrove_propagule sea_pickle torchflower pitcher_plant open_eyeblossom closed_eyeblossom
cocoa melon pumpkin sculk_vein twisting_vines weeping_vines crimson_roots warped_roots nether_sprouts fire'''.split())


def kind_of(name):
    """0 공기, 1 유체, 2 덮개 식물, 3 나무(줄기·잎), 4 자연 지형, 5 인공"""
    if name in AIRS: return 0
    if name in FLUIDS or name in WATERPL: return 1
    if name in COVER: return 2
    if name.endswith('_leaves') or name.endswith('_log') or name.endswith('_wood') or name.endswith('_stem') \
            or name in ('mangrove_roots', 'mushroom_stem', 'brown_mushroom_block', 'red_mushroom_block', 'bee_nest') \
            or name.endswith('_hyphae') or name.endswith('_sapling') or name in ('creaking_heart', 'resin_clump'):
        return 3
    if name in NATURAL or name.endswith('_ore') or (name.endswith('terracotta') and 'glazed' not in name): return 4
    return 5


def tables():
    """지금까지 등록된 전역 번호에 대한 표(이름, 종류). 상자를 다 읽은 뒤에 부른다."""
    names = np.array(R.names)
    kind = np.array([kind_of(n) for n in R.names], np.int8)
    return names, kind


# ---------------- 상자 읽기 ----------------
class Box:
    """V[y-y0, z-z0, x-x0] 전역 번호. x1,z1,y1 은 끝(미포함)."""

    def __init__(s, x0, z0, x1, z1, y0=-64, y1=320, src=False):
        s.x0, s.z0, s.x1, s.z1, s.y0, s.y1 = x0, z0, x1, z1, y0, y1
        s.src = src
        s.V = np.full((y1 - y0, z1 - z0, x1 - x0), AIR, np.int32)
        s.have = np.zeros((z1 - z0, x1 - x0), bool)
        raws = {}
        for cz in range(z0 >> 4, ((z1 - 1) >> 4) + 1):
            for cx in range(x0 >> 4, ((x1 - 1) >> 4) + 1):
                rk = (cx >> 5, cz >> 5)
                if rk not in raws:
                    p = (SRC / f'r.{rk[0]}.{rk[1]}.mca') if src else ensure_region(*rk)
                    raws[rk] = p.read_bytes() if p is not None and Path(p).exists() else None
                raw = raws[rk]
                if raw is None: continue
                pl = io.payload(raw, (cz & 31) * 32 + (cx & 31))
                if pl is None: continue
                _, root = io.parse(pl)
                cv = io.chunk_volume(root)[y0 + 64:y1 + 64]
                ax0, az0 = max(x0, cx * 16), max(z0, cz * 16)
                ax1, az1 = min(x1, cx * 16 + 16), min(z1, cz * 16 + 16)
                s.V[:, az0 - z0:az1 - z0, ax0 - x0:ax1 - x0] = cv[:, az0 - cz * 16:az1 - cz * 16, ax0 - cx * 16:ax1 - cx * 16]
                s.have[az0 - z0:az1 - z0, ax0 - x0:ax1 - x0] = True
        s.V0 = s.V.copy()

    # ----- 판독 -----
    def analyze(s):
        """지면(자연·인공 고체 맨 위) 높이·블록, 잠금 재료를 만든다."""
        names, kind = tables()
        s.names, s.kind = names, kind
        K = kind[s.V]
        solid = K >= 4
        ny = s.V.shape[0]
        top = ny - 1 - np.argmax(solid[::-1], axis=0)
        top[~solid.any(0)] = -1
        s.gi = top                                   # 지면 인덱스(상자 안), -1 없음
        s.g = top + s.y0                             # 지면 Y
        s.gb = np.take_along_axis(s.V, np.clip(top, 0, None)[None], 0)[0]   # 지면 블록 번호
        s.gname = names[s.gb]
        fl = K == 1
        ftop = ny - 1 - np.argmax(fl[::-1], axis=0); ftop[~fl.any(0)] = -1
        s.fi = ftop
        s.wet = ftop > top                           # 지면 위에 유체가 있음
        return s

    def locks(s, tree_above=True, margin_art=0):
        """열 잠금(2차원): 건물 상자(+8), 인공 블록이 지면 근처(지면-6 위)에 있는 열, 길 노면, 나무가 위에 있는 열, 유체가 덮은 열.
        반환 dict(이름→bool 2D)."""
        names, kind = s.names, s.kind
        K = kind[s.V]
        ny = s.V.shape[0]
        yy = np.arange(ny)[:, None, None]
        near = yy >= (s.gi[None] - 6)
        art = ((K == 5) & near).any(0)
        if margin_art: art = nd.binary_dilation(art, iterations=margin_art)
        path = np.isin(names, ['dirt_path', 'farmland'])[s.V].any(0)
        tree = (K == 3).any(0)
        L = dict(건물=building_mask(s.x0, s.z0, s.x1, s.z1), 인공=art, 길=path, 나무=tree, 유체=s.wet.copy(), 없음=~s.have)
        return L

    # ----- 쓰기 -----
    def save(s, tag):
        """s.V 와 처음 읽은 값(s.V0)의 차이를 작업본 리전에 쓴다. 반환: 바뀐 칸 수."""
        assert not s.src
        d = s.V != s.V0
        if not d.any(): print(tag, '바뀐 칸 0'); return 0
        zs, xs = np.nonzero(d.any(0))
        chunks = sorted(set(zip(((zs + s.z0) >> 4).tolist(), ((xs + s.x0) >> 4).tolist())))
        byreg = {}
        for cz, cx in chunks: byreg.setdefault((cx >> 5, cz >> 5), []).append((cz, cx))
        total = 0
        for (rx, rz), cl in byreg.items():
            p = DST / f'r.{rx}.{rz}.mca'
            raw = p.read_bytes(); patches = {}
            for cz, cx in cl:
                i = (cz & 31) * 32 + (cx & 31)
                name, root = io.parse(io.payload(raw, i))
                P = io.chunk_volume(root); new = P.copy()
                ax0, az0 = max(s.x0, cx * 16), max(s.z0, cz * 16)
                ax1, az1 = min(s.x1, cx * 16 + 16), min(s.z1, cz * 16 + 16)
                sub = s.V[:, az0 - s.z0:az1 - s.z0, ax0 - s.x0:ax1 - s.x0]
                sub0 = s.V0[:, az0 - s.z0:az1 - s.z0, ax0 - s.x0:ax1 - s.x0]
                tgt = new[s.y0 + 64:s.y1 + 64, az0 - cz * 16:az1 - cz * 16, ax0 - cx * 16:ax1 - cx * 16]
                assert (tgt == sub0).all(), ('작업본이 읽은 뒤 바뀜', rx, rz, cx, cz)
                m = sub != sub0
                tgt[m] = sub[m]
                ch = new != P
                if not ch.any(): continue
                total += int(ch.sum())
                for t in ('fluid_ticks', 'block_ticks', 'block_entities'):
                    if t in root:
                        et, arr = root[t][1]
                        keep = [e for e in arr if not ch[io.gint(e, 'y') + 64, io.gint(e, 'z') % 16, io.gint(e, 'x') % 16]]
                        if len(keep) != len(arr): root[t] = (9, (et, keep))
                io.store_volume(root, new, P)
                airt = np.isin(np.array(R.names), list(AIRS))
                na = ~airt[new]; t_ = 384 - np.argmax(na[::-1], axis=0); t_[~na.any(0)] = 0
                hms = root['Heightmaps'][1]; hms['WORLD_SURFACE'] = (12, io.pack_heightmap(t_))
                for kk in ('MOTION_BLOCKING', 'MOTION_BLOCKING_NO_LEAVES', 'OCEAN_FLOOR'): hms.pop(kk, None)
                for sec in root['sections'][1][1]:
                    for kk in ('BlockLight', 'SkyLight'): sec.pop(kk, None)
                root['isLightOn'] = (1, b'\x00')
                patches[i] = io.serialize(name, root)
            if patches: io.write_region(p, raw, patches)
            print(tag, f'r.{rx}.{rz}', '청크', len(patches), flush=True)
        # 바뀐 칸 기록(항목별)
        ys, zs, xs = np.nonzero(d)
        names = np.array(R.keys)
        np.savez_compressed(ED / f'{tag}_바뀐칸.npz', x=(xs + s.x0).astype(np.int32), y=(ys + s.y0).astype(np.int16), z=(zs + s.z0).astype(np.int32),
                            전=names[s.V0[d]].astype(str), 후=names[s.V[d]].astype(str))
        print(tag, '바뀐 칸', total, flush=True)
        return total


_BOXES = None
def building_boxes():
    global _BOXES
    if _BOXES is None:
        b = gzip.decompress((WORLD / 'data/bt_place/command_storage.dat').read_bytes())
        _, root = io.parse(b)
        log = root['data'][1]['contents'][1]['s'][1]['log'][1][1]
        _BOXES = []
        for e in log:
            bx = e['box'][1]
            _BOXES.append(tuple(io.gint(bx, k) for k in ('x1', 'z1', 'x2', 'z2')) + (e['label'][1],))
    return _BOXES


def building_mask(x0, z0, x1, z1, margin=8):
    m = np.zeros((z1 - z0, x1 - x0), bool)
    for bx1, bz1, bx2, bz2, _ in building_boxes():
        a0, a1 = min(bx1, bx2) - margin, max(bx1, bx2) + margin + 1
        c0, c1 = min(bz1, bz2) - margin, max(bz1, bz2) + margin + 1
        a0, a1 = max(a0, x0), min(a1, x1); c0, c1 = max(c0, z0), min(c1, z1)
        if a0 < a1 and c0 < c1: m[c0 - z0:c1 - z0, a0 - x0:a1 - x0] = True
    return m


# ---------------- 노이즈 ----------------
def noise(shape, scale, seed, octaves=3):
    """부드러운 값 노이즈(−1..1 근처). 격자 무작위 값을 3차 보간해 겹친다."""
    rng = np.random.default_rng(seed)
    out = np.zeros(shape, np.float32); amp = 1.0; tot = 0
    for o in range(octaves):
        sc = max(scale / (2 ** o), 1.5)
        gh, gw = int(shape[0] / sc) + 3, int(shape[1] / sc) + 3
        g = rng.standard_normal((gh, gw)).astype(np.float32)
        z = nd.zoom(g, sc, order=3)[:shape[0], :shape[1]]
        out += amp * z; tot += amp; amp *= 0.5
    return out / tot


# ---------------- 그림 ----------------
COL = {'grass_block': (110, 160, 70), 'dirt': (134, 96, 67), 'coarse_dirt': (119, 85, 59), 'podzol': (106, 75, 40), 'rooted_dirt': (140, 100, 70), 'mud': (60, 56, 58),
       'moss_block': (90, 110, 45), 'sand': (219, 207, 160), 'red_sand': (190, 103, 33), 'gravel': (130, 126, 124), 'clay': (160, 166, 179), 'sandstone': (216, 203, 155),
       'red_sandstone': (186, 99, 29), 'stone': (125, 125, 125), 'andesite': (136, 136, 137), 'diorite': (188, 188, 188), 'granite': (149, 103, 85), 'tuff': (108, 109, 102),
       'deepslate': (80, 80, 82), 'calcite': (223, 224, 220), 'snow_block': (240, 245, 250), 'powder_snow': (245, 248, 252), 'ice': (145, 183, 253), 'packed_ice': (141, 180, 250),
       'blue_ice': (116, 167, 253), 'basalt': (80, 80, 86), 'smooth_basalt': (72, 72, 78), 'blackstone': (42, 36, 41), 'magma_block': (142, 63, 31), 'obsidian': (20, 18, 30),
       'terracotta': (152, 94, 67), 'pale_moss_block': (105, 112, 100), 'mycelium': (111, 99, 105), 'dirt_path': (148, 121, 65),
       'water': (50, 90, 200), 'lava': (230, 100, 20), 'cobblestone': (120, 120, 120), 'mossy_cobblestone': (105, 120, 95), 'farmland': (110, 75, 45), 'snow': (240, 245, 250),
       'short_grass': (100, 150, 60), 'tall_grass': (100, 150, 60), 'fern': (90, 140, 60), 'seagrass': (50, 100, 180), 'tall_seagrass': (50, 100, 180), 'kelp': (50, 100, 170), 'kelp_plant': (50, 100, 170)}


def lut_colors():
    lut = np.zeros((len(R.names), 3), np.uint8)
    for i, n in enumerate(R.names):
        c = COL.get(n)
        if c is None:
            if 'terracotta' in n: c = (150, 95, 70)
            elif 'planks' in n or 'log' in n or 'wood' in n: c = (150, 110, 60)
            elif 'leaves' in n: c = (60, 110, 40)
            elif 'brick' in n or 'stone' in n: c = (130, 125, 120)
            elif kind_of(n) == 2: c = (120, 160, 80)
            else: c = (170, 150, 170)
        lut[i] = c
    return lut


def top_image(V, y0, scale=3, cover=False):
    """위에서 본 그림(맨 위 블록 색 + 음영). cover=False 면 덮개 식물·나무를 걷은 지면."""
    names, kind = tables()
    K = kind[V]
    vis = (K >= 4) | (K == 1) if not cover else (K != 0)
    ny = V.shape[0]
    top = ny - 1 - np.argmax(vis[::-1], axis=0); top[~vis.any(0)] = 0
    b = np.take_along_axis(V, top[None], 0)[0]
    sol = K >= 4
    gt = ny - 1 - np.argmax(sol[::-1], axis=0); gt[~sol.any(0)] = 0
    rgb = lut_colors()[b].astype(np.float32)
    h = gt.astype(np.float32); gy, gx = np.gradient(h)
    s = np.clip((gx * 0.5 + gy * 0.5 + 0.7) / np.sqrt(gx * gx + gy * gy + 1) / 0.98, 0, 1.3)
    isf = kind[b] == 1
    sh = np.where(isf, 1.0, 0.5 + 0.6 * s)
    dep = np.clip((top - gt).astype(np.float32), 0, 10) / 10
    rgb = rgb * sh[..., None] * np.where(isf, 1 - 0.4 * dep, 1.0)[..., None]
    # 높이 느낌: 높을수록 살짝 밝게
    hn = (h - h.min()) / max(1.0, float(h.max() - h.min()))
    rgb = rgb * (0.9 + 0.2 * hn[..., None])
    img = np.clip(rgb, 0, 255).astype(np.uint8)
    if scale > 1: img = np.repeat(np.repeat(img, scale, 0), scale, 1)
    return img


def eye_image(V, x0, y0, z0, eye, look, size=(560, 320), fov=75, maxd=160, step=0.2):
    """눈높이 그림: 상자 안 광선 투사. eye/look = (x,y,z) 월드 좌표."""
    from PIL import Image
    names, kind = tables()
    lut = lut_colors()
    W, H = size
    e = np.array(eye, np.float32); f = np.array(look, np.float32) - e; f /= np.linalg.norm(f)
    up = np.array([0, 1, 0], np.float32); r = np.cross(f, up); r /= np.linalg.norm(r); u = np.cross(r, f)
    t = np.tan(np.radians(fov) / 2)
    px = (np.arange(W) + 0.5) / W * 2 - 1; py = 1 - (np.arange(H) + 0.5) / H * 2
    dx = f[None, None] + px[None, :, None] * t * r[None, None] + py[:, None, None] * t * H / W * u[None, None]
    dx /= np.linalg.norm(dx, axis=2, keepdims=True)
    ny, nz, nx = V.shape
    pos = np.broadcast_to(e, (H, W, 3)).copy()
    hit = np.zeros((H, W), bool); col = np.zeros((H, W, 3), np.float32); dist = np.full((H, W), maxd, np.float32)
    opaque = (kind >= 2)
    opaque[[i for i, n in enumerate(names) if n in ('short_grass', 'tall_grass', 'fern', 'large_fern', 'snow', 'vine', 'glow_lichen')]] = False
    isw = (kind == 1)
    tint = np.zeros((H, W), np.float32)
    prev = np.floor(pos).astype(np.int32)
    n = int(maxd / step)
    for k in range(n):
        pos += dx * step
        c = np.floor(pos).astype(np.int32)
        ix, iy, iz = c[..., 0] - x0, c[..., 1] - y0, c[..., 2] - z0
        ok = (ix >= 0) & (ix < nx) & (iy >= 0) & (iy < ny) & (iz >= 0) & (iz < nz) & ~hit
        if not ok.any():
            prev = c; continue
        b = np.zeros((H, W), np.int32); b[ok] = V[iy[ok], iz[ok], ix[ok]]
        w = ok & isw[b] & (tint < 0.01)
        if w.any():
            # 물·용암 표면: 색을 입히고 멈춘다
            newhit = w
            ch = (c != prev)
            shade = np.where(ch[..., 1], 1.0, np.where(ch[..., 0], 0.8, 0.65))
            col[newhit] = lut[b[newhit]] * shade[newhit][:, None]
            dist[newhit] = k * step; hit |= newhit
        h2 = ok & opaque[b] & ~hit
        if h2.any():
            ch = (c != prev)
            shade = np.where(ch[..., 1], 1.0, np.where(ch[..., 0], 0.78, 0.62))
            col[h2] = lut[b[h2]] * shade[h2][:, None]
            dist[h2] = k * step; hit |= h2
        prev = c
    sky = np.array([150, 190, 235], np.float32)
    fog = np.clip(dist / maxd, 0, 1)[..., None] ** 1.5
    out = np.where(hit[..., None], col * (1 - 0.6 * fog) + sky * 0.6 * fog, sky)
    return np.clip(out, 0, 255).astype(np.uint8)


def compose(panels, path, title=None):
    """panels: [[(이미지 배열, '설명'), ...] 행...] → 한 장으로."""
    from PIL import Image, ImageDraw, ImageFont
    try: font = ImageFont.truetype(r'C:\Windows\Fonts\malgun.ttf', 16)
    except Exception: font = ImageFont.load_default()
    rows = []
    for row in panels:
        h = max(p[0].shape[0] for p in row) + 24; w = sum(p[0].shape[1] for p in row) + 6 * (len(row) - 1)
        im = Image.new('RGB', (w, h), (255, 255, 255)); d = ImageDraw.Draw(im); x = 0
        for a, cap in row:
            im.paste(Image.fromarray(a), (x, 24)); d.text((x + 4, 2), cap, fill=(0, 0, 0), font=font); x += a.shape[1] + 6
        rows.append(im)
    W = max(r.width for r in rows); Ht = sum(r.height for r in rows) + (26 if title else 0)
    out = Image.new('RGB', (W, Ht), (255, 255, 255)); y = 0
    if title:
        ImageDraw.Draw(out).text((4, 2), title, fill=(160, 0, 0), font=font); y = 26
    for r in rows: out.paste(r, (0, y)); y += r.height
    out.save(path)
    return path
