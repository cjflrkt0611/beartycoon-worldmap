"""동쪽 해안 위에서 본 그림(읽기만) + 설치 상자·인공 블록 표시."""
import sys, json, gzip, collections
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Source')
import numpy as np, b94_lib as L, b31_io as io
from PIL import Image, ImageDraw
COL = {'grass_block': (95, 150, 60), 'sand': (219, 207, 163), 'gravel': (136, 126, 120), 'stone': (125, 125, 125), 'andesite': (136, 136, 136), 'water': (50, 90, 190),
       'dirt': (134, 96, 67), 'coarse_dirt': (119, 85, 59), 'podzol': (91, 63, 24), 'snow_block': (240, 245, 250), 'dirt_path': (148, 122, 65), 'oak_log': (110, 85, 50), 'spruce_log': (70, 50, 30),
       'oak_leaves': (60, 110, 40), 'spruce_leaves': (50, 80, 50), 'clay': (160, 166, 179), 'cobblestone': (110, 110, 110), 'mossy_cobblestone': (100, 120, 90), 'sandstone': (216, 203, 155), 'tuff': (108, 109, 102), 'calcite': (223, 224, 220), 'diorite': (190, 190, 188)}
ART = ('planks', 'stairs', 'slab', 'fence', 'wall', 'door', 'glass', 'bricks', 'chest', 'barrel', 'lantern', 'torch', 'bed', 'wool', 'carpet', 'trapdoor', 'sign', 'concrete', 'terracotta', 'bookshelf', 'crafting', 'furnace', 'polished')
def load():
    d = np.load('판독_동해안.npz'); J = json.load(open('판독_동해안_이름.json', encoding='utf8'))
    nm = np.array([k.split('[')[0].replace('minecraft:', '') for k in J['names']]); return d, nm
def boxes():
    _, root = io.parse(gzip.decompress((L.AW/'data/bt_place/command_storage.dat').read_bytes()))
    out = []
    for e in root['data'][1]['contents'][1]['s'][1]['log'][1][1]:
        bx = e['box'][1]; b = [io.gint(bx, k) for k in ('x1', 'z1', 'x2', 'z2')]
        out.append((min(b[0], b[2]), min(b[1], b[3]), max(b[0], b[2]), max(b[1], b[3])))
    return out
def color(H, WT, TB, nm, shade=True):
    n_ = nm[TB]; img = np.zeros(H.shape+(3,), float)
    for k, c in COL.items(): img[n_ == k] = c
    unk = ~np.isin(n_, list(COL)); img[unk] = (150, 150, 120)
    art = np.array([any(a in s for a in ART) for s in nm])[TB]; img[art] = (230, 40, 200)
    if shade:
        gx = np.zeros_like(H, float); gx[:, 1:] = H[:, 1:]-H[:, :-1]; gz = np.zeros_like(H, float); gz[1:] = H[1:]-H[:-1]
        img *= np.clip(1+0.06*(gx+gz), 0.6, 1.4)[..., None]
    w = WT >= H; dep = np.clip(62-H, 0, 12)
    img[w] = np.stack([50-dep*2, 100-dep*4, 200-dep*5], -1)[w]
    return np.clip(img, 0, 255).astype(np.uint8), art
if __name__ == '__main__':
    d, nm = load(); H, WT, TB = d['H'], d['WT'], d['TB']; XA, ZA = [int(v) for v in d['origin']]
    img, art = color(H, WT, TB, nm)
    im = Image.fromarray(img); dr = ImageDraw.Draw(im)
    bx = [b for b in boxes() if b[2] >= XA and b[0] < XA+H.shape[1] and b[3] >= ZA and b[1] < ZA+H.shape[0]]
    for b in bx: dr.rectangle((b[0]-XA, b[1]-ZA, b[2]-XA, b[3]-ZA), outline=(255, 0, 0))
    for z in range(1300, 2701, 100): dr.line((0, z-ZA, 12, z-ZA), fill=(0, 0, 0)); dr.text((14, z-ZA-5), str(z), fill=(0, 0, 0))
    for x in range(5600, 6000, 100): dr.line((x-XA, 0, x-XA, 12), fill=(0, 0, 0)); dr.text((x-XA+2, 14), str(x), fill=(0, 0, 0))
    im.save(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Preview\16-0\동쪽정리_판독_해안전체.png')
    print('상자', bx); print('인공 윗면 칸', int(art.sum()), collections.Counter(nm[TB][art].tolist()).most_common(10))
    ys, xs = np.nonzero(art); print('인공 범위', list(zip((xs+XA)[:50:5].tolist(), (ys+ZA)[:50:5].tolist())))
