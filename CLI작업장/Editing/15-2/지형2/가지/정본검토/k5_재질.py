"""15-2 엘프 가지 정본 검토 5 (읽기만): 올린 비탈 재질.
- 바뀐 설계 열(NEW!=G)의 자연 지면 맨 위 블록 분포, 경사별(이웃 높이차 최대 0–1/2/3/4+).
- 완만한 곳(경사≤1) 돌·안산암·응회암 반점(작은 무리 <10칸) 전/후 (전 = 같은 열의 쓰기 전).
- 가파른 옆면(이웃보다 3칸↑) 중 옆으로 드러난 흙·풀 칸(옆 4방향이 공기·풀) 전/후, 자리 예.
- 가지마다 재질 확대 그림(전/후)."""
import sys, json, collections
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
from PIL import Image
WS = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장'); sys.path.insert(0, str(WS/'Source'))
import b31_io as io, b94_lib as L
HERE = Path(__file__).parent; BK = WS/'백업/15-2/엘프가지_전/region'
NAT = {'grass_block', 'dirt', 'coarse_dirt', 'rooted_dirt', 'podzol', 'stone', 'andesite', 'granite', 'tuff', 'gravel', 'sand', 'clay', 'moss_block', 'mud',
       'deepslate', 'coal_ore', 'iron_ore', 'copper_ore', 'snow_block', 'pale_moss_block', 'dirt_path', 'red_sand', 'cobblestone', 'mossy_cobblestone', 'bedrock', 'diorite', 'calcite'}
PLANT = {'air', 'cave_air', 'void_air', 'short_grass', 'tall_grass', 'fern', 'large_fern', 'dead_bush', 'pink_petals', 'leaf_litter', 'firefly_bush', 'bush', 'short_dry_grass',
         'tall_dry_grass', 'wildflowers', 'dandelion', 'poppy', 'cornflower', 'oxeye_daisy', 'azure_bluet', 'allium', 'blue_orchid', 'lily_of_the_valley', 'red_tulip', 'white_tulip',
         'pink_tulip', 'orange_tulip', 'brown_mushroom', 'red_mushroom', 'moss_carpet', 'snow', 'sweet_berry_bush', 'pale_moss_carpet', 'pale_hanging_moss', 'closed_eyeblossom',
         'open_eyeblossom', 'torchflower', 'peony', 'rose_bush', 'lilac', 'sunflower', 'lily_pad', 'glow_lichen', 'hanging_roots', 'vine'}
DIRTY = {'dirt', 'coarse_dirt', 'rooted_dirt', 'grass_block', 'podzol', 'moss_block'}
ROCK = {'stone', 'andesite', 'tuff', 'granite', 'diorite', 'deepslate', 'cobblestone', 'gravel'}
D = np.load(WS/'Editing/15-2/지형2/가지/설계.npz'); G, NEW = D['G'], D['NEW']; BX0, BZ0 = [int(v) for v in D['origin']]
C1 = np.load(HERE/'k1_열.npz'); DN, TA, TB = C1['DN'], C1['TA'], C1['TB']; RX0, RZ0 = [int(v) for v in C1['origin']]
CHG = NEW != G
zs, xs = np.nonzero(CHG); z0, z1, x0, x1 = zs.min()+BZ0-3, zs.max()+BZ0+3, xs.min()+BX0-3, xs.max()+BX0+3
Hh, Ww = z1-z0+1, x1-x0+1
def read_any(x0_, z0_, x1_, z1_, base):
    """백업에 없는 리전(쓰기 대상 아님 = 전후 같음)은 정본에서 읽음."""
    base = Path(base) if base else L.AR
    X0_, Z0_ = x0_//16*16, z0_//16*16; X1_, Z1_ = x1_//16*16+16, z1_//16*16+16
    V = np.full((384, Z1_-Z0_, X1_-X0_), io.AIR, np.int32); cache = {}
    for Z in range(Z0_, Z1_, 16):
        for X in range(X0_, X1_, 16):
            f = base/f'r.{X//512}.{Z//512}.mca'
            if not f.exists(): f = L.AR/f.name
            if f not in cache: cache[f] = f.read_bytes()
            p = io.payload(cache[f], (Z % 512//16)*32+X % 512//16)
            if p: V[:, Z-Z0_:Z-Z0_+16, X-X0_:X-X0_+16] = io.chunk_volume(io.parse(p)[1])
    return V, (X0_, Z0_)
TOP = {}; FACE = {}; FACEX = {'전': [], '후': []}
for tag, base in (('전', BK), ('후', None)):
    top = np.zeros((Hh, Ww), np.int32); face = np.zeros((Hh, Ww), np.int32)
    for zz in range(z0, z1+1, 192):
        for xx in range(x0, x1+1, 192):
            ze, xe = min(zz+191, z1), min(xx+191, x1)
            V, (X0, Z0) = read_any(xx-1, zz-1, xe+1, ze+1, base); nm = io.REG.names
            nat = np.array([n in NAT or n.endswith('_ore') for n in nm])[V]; t = 383-np.argmax(nat[::-1], 0)
            tb = np.take_along_axis(V, t[None], 0)[0]
            sl = (slice(zz-Z0, ze-Z0+1), slice(xx-X0, xe-X0+1))
            top[zz-z0:ze-z0+1, xx-x0:xe-x0+1] = tb[sl]
            # 옆으로 드러난 흙·풀(맨 위 칸 아래, 옆 4방향 중 공기·풀): 가파른 옆면이 흙으로 남은 곳
            dirty = np.array([n in DIRTY for n in nm])[V]; opn = np.array([n in PLANT for n in nm])[V]
            side = np.zeros(V.shape, bool)
            side[:, 1:, :] |= opn[:, :-1, :]; side[:, :-1, :] |= opn[:, 1:, :]; side[:, :, 1:] |= opn[:, :, :-1]; side[:, :, :-1] |= opn[:, :, 1:]
            yy = np.arange(384)[:, None, None]
            ex_ = dirty & side & (yy < t[None])          # 맨 위 칸 아래인데 옆이 트인 흙
            cnt = ex_.sum(0)
            face[zz-z0:ze-z0+1, xx-x0:xe-x0+1] = cnt[sl]
    TOP[tag] = top; FACE[tag] = face
nm = io.REG.names; names = np.array(nm, dtype=object)
ch = CHG[z0-BZ0:z1-BZ0+1, x0-BX0:x1-BX0+1]
HA = TA[z0-RZ0:z1-RZ0+1, x0-RX0:x1-RX0+1].astype(float); HB = TB[z0-RZ0:z1-RZ0+1, x0-RX0:x1-RX0+1].astype(float)
def slope(Hm):
    P = np.pad(Hm, 1, mode='edge'); return np.max([np.abs(Hm-P[1+a:1+a+Hm.shape[0], 1+b:1+b+Hm.shape[1]]) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))], 0)
SA, SB = slope(HA), slope(HB)
rise = (HA-HB)
res = {}
for tag, top, S in (('전', TOP['전'], SB), ('후', TOP['후'], SA)):
    r = {}
    r['전체'] = [(n, c, round(c/ch.sum(), 3)) for n, c in collections.Counter(names[top[ch]]).most_common(8)]
    for lab_, m in (('경사0-1', S <= 1), ('경사2', S == 2), ('경사3', S == 3), ('경사4+', S >= 4)):
        mm = ch & m
        r[lab_] = dict(열=int(mm.sum()), 재질=[(n, round(c/max(mm.sum(), 1), 3)) for n, c in collections.Counter(names[top[mm]]).most_common(5)])
    # 반점
    isrock = np.array([n in ROCK for n in nm])[top]
    lab, k = nd.label(isrock, np.ones((3, 3), bool))
    if k:
        size = np.bincount(lab.ravel()); small = size < 10; small[0] = False
        sm = small[lab] & ch
        r['돌반점_작은무리칸'] = int(sm.sum()); r['그중_경사1이하'] = int((sm & (S <= 1)).sum()); r['돌반점_무리수'] = int(len(np.unique(lab[sm])))
        r['경사1이하_돌칸전부'] = int((isrock & ch & (S <= 1)).sum())
    cd = np.array([n == 'coarse_dirt' for n in nm])[top]
    lab, k = nd.label(cd, np.ones((3, 3), bool))
    if k:
        size = np.bincount(lab.ravel()); small = size < 10; small[0] = False; sm = small[lab] & ch
        r['거친흙_작은무리칸'] = int(sm.sum()); r['거친흙_그중경사1이하'] = int((sm & (S <= 1)).sum())
    f = FACE[tag]
    r['옆드러난흙칸_바뀐열'] = int(f[ch].sum()); r['옆드러난흙칸_바뀐열_경사3이상'] = int(f[ch & (S >= 3)].sum())
    r['옆드러난흙_열수_경사3이상'] = int(((f > 0) & ch & (S >= 3)).sum())
    res[tag] = r
# 올린 높이별(맨 위 재질)
rk = {}
for lo, hi in ((1, 5), (6, 20), (21, 50), (51, 200)):
    m = ch & (rise >= lo) & (rise <= hi)
    rk[f'올림{lo}-{hi}'] = dict(열=int(m.sum()), 재질=[(n, round(c/max(m.sum(), 1), 3)) for n, c in collections.Counter(names[TOP['후'][m]]).most_common(5)])
res['올림높이별_후'] = rk
# 가파른 옆면 흙 자리 예(후에 새로): 열 단위로 큰 것
fn = (FACE['후'] - FACE['전']) * ch * (SA >= 3)
idx = np.argsort(fn.ravel())[::-1][:25]
res['옆흙_새로많은열'] = [dict(x=int(i % Ww+x0), z=int(i//Ww+z0), 칸=int(fn.ravel()[i]), 지면=int(HA.ravel()[i]), 경사=int(SA.ravel()[i])) for i in idx if fn.ravel()[i] > 0]
lab, k = nd.label((fn > 0), np.ones((3, 3), bool)); res['옆흙_새로_무리수'] = int(k)
res['옆흙_새로_칸합'] = int(np.clip(fn, 0, None).sum())
# 그림: 가지마다 재질 확대(전/후), 경사 음영 섞음
COL = {'grass_block': (96, 150, 62), 'dirt': (125, 92, 62), 'coarse_dirt': (150, 110, 80), 'stone': (128, 128, 128), 'andesite': (165, 165, 170), 'tuff': (85, 92, 82),
       'podzol': (110, 80, 40), 'moss_block': (80, 120, 50), 'rooted_dirt': (140, 100, 70), 'gravel': (120, 115, 112), 'dirt_path': (160, 140, 90)}
def sh(Hm):
    gx = np.gradient(Hm, axis=1); gz = np.gradient(Hm, axis=0)
    n = np.dstack([-gx, np.ones_like(gx), -gz]); n /= np.linalg.norm(n, axis=2, keepdims=True); s = np.array([-0.5, 0.75, -0.45]); s /= np.linalg.norm(s)
    return np.clip((n*s).sum(2), 0.25, 1)
lut = np.array([COL.get(n, (220, 60, 200)) for n in nm], float)
for nm_, (a, b, c, d) in {'가지50': (1090, 3060, 1330, 3320), '가지215': (480, 2420, 760, 2740), '가지310': (1080, 2420, 1300, 2680)}.items():
    ims = []
    for tag, Hm in (('전', HB), ('후', HA)):
        sl = (slice(max(b, z0)-z0, min(d, z1)-z0), slice(max(a, x0)-x0, min(c, x1)-x0))
        img = lut[TOP[tag][sl]]*sh(Hm[sl])[..., None]*1.1
        im = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)); ims.append(im.resize((im.width*3, im.height*3), Image.NEAREST))
    o = Image.new('RGB', (ims[0].width*2+12, ims[0].height), (255, 255, 255)); o.paste(ims[0], (0, 0)); o.paste(ims[1], (ims[0].width+12, 0)); o.save(HERE/f'재질_{nm_}_전후.png')
json.dump(res, open(HERE/'k5_결과.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
print(json.dumps(res, ensure_ascii=False, indent=1))
