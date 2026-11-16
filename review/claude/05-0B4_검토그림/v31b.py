import os, sys, hashlib, json, numpy as np
from multiprocessing import Pool
B = r"C:\Users\처리\Desktop\베어타이쿤 월드맵"
sys.path.insert(0, B + r"\CLI작업장\Source")
import b31_io as io
O = os.path.join(B, 'CLI작업장', '백업', '05-0B4')
W = B + r"\CLI작업장\월드\BearTycoon_W07_6000\dimensions\minecraft\overworld\region"
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'i30')
SNAP = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'i30snap')
FLUID = ('water', 'lava', 'bubble_column')
PLANT = ('grass', 'fern', 'flower', 'bush', 'poppy', 'dandelion', 'tulip', 'orchid', 'allium', 'bluet', 'daisy', 'cornflower',
         'lily', 'rose', 'peony', 'lilac', 'sapling', 'mushroom', 'vine', 'moss_carpet', 'leaf_litter', 'petals', 'berry', 'cane', 'sprouts', 'roots', 'eyeblossom', 'cactus', 'kelp', 'seagrass')
cls = {}
def kind(i):
    k = cls.get(i)
    if k is None:
        n = io.REG.names[i]
        if n in ('air', 'cave_air', 'void_air'): k = 0
        elif n in FLUID: k = 4
        elif 'leaves' in n or n.endswith('_log') or n.endswith('_wood') or n.endswith('_stem') or n.endswith('_hyphae'): k = 2
        elif n in ('snow',) or 'carpet' in n or any(p in n for p in PLANT) and not n.endswith('_block') and n not in ('moss_block', 'grass_block'): k = 3
        else: k = 1
        cls[i] = k
    return k

def ground(v):
    """(384,16,16) -> top ground y (kind 1 or fluid), and top-block id"""
    k = np.vectorize(kind, otypes=[np.int8])(v)
    g = (k == 1) | (k == 4)
    idx = np.where(g.any(0), 383 - np.argmax(g[::-1], 0), -1)
    top = np.take_along_axis(v, np.clip(idx, 0, 383)[None], 0)[0]
    return idx, top, k

def work(f):
    ro, rw = open(os.path.join(O, f), 'rb').read(), open(os.path.join(SNAP, f) if os.path.exists(os.path.join(SNAP, f)) else os.path.join(W, f), 'rb').read()
    rx, rz = map(int, f.split('.')[1:3])
    S = 512
    dH = np.zeros((S, S), np.int16); chg = np.zeros((S, S), np.uint8)  # bit1 any block, bit2 top block, bit4 tree/leaf, bit8 biome
    st = dict(fluid_o=0, fluid_w=0, maxY=-999, deep=0, chunks=0, err=0)
    for i in range(1024):
        cx, cz = i % 32, i // 32
        try:
            po, pw = io.payload(ro, i), io.payload(rw, i)
        except Exception:
            st['err'] += 1; continue
        if po == pw: continue
        try:
            _, a = io.parse(po); _, b = io.parse(pw)
        except Exception:
            st['err'] += 1; continue
        st['chunks'] += 1
        va, vb = io.chunk_volume(a), io.chunk_volume(b)
        sl = (slice(cz*16, cz*16+16), slice(cx*16, cx*16+16))
        try:
            ba, bb = io.chunk_biomes(a), io.chunk_biomes(b)
            bd = (ba != bb).reshape(24, 4, 4, 4).any((0, 1))  # (4,4) z,x
            chg[sl] |= (np.kron(bd, np.ones((4, 4), bool)) * 8).astype(np.uint8)
        except Exception:
            st['err'] += 1
        d = va != vb
        if not d.any(): continue
        ga, ta, ka = ground(va); gb, tb, kb = ground(vb)
        st['fluid_o'] += int((ka == 4).sum()); st['fluid_w'] += int((kb == 4).sum()); st['fluid_pos'] = st.get('fluid_pos', 0) + int(((ka == 4) != (kb == 4)).sum())
        dH[sl] = gb - ga
        anyc = d.any(0)
        chg[sl] |= anyc.astype(np.uint8)
        chg[sl] |= ((ta != tb) * 2).astype(np.uint8)
        tree = (d & ((ka == 2) | (kb == 2))).any(0)
        chg[sl] |= (tree * 4).astype(np.uint8)
        ys = np.where(d.any((1, 2)))[0]
        st['maxY'] = max(st['maxY'], int(ys.max()) - 64)
        # changes more than 8 below the lower of the two grounds (non tree), i.e. underground edits
        yy = np.arange(384)[:, None, None]
        low = np.minimum(ga, gb)[None]
        st['deep'] += int((d & (yy < low - 8)).any(0).sum())
    np.savez_compressed(os.path.join(OUT, 'v11_' + f + '.npz'), dH=dH, chg=chg)
    return f, st

if __name__ == '__main__':
    fs = [l.strip() for l in open(B + r"\CLI작업장\산출물\05-0B4_변경리전.txt", encoding='utf-8') if l.strip()]
    with Pool(min(8, os.cpu_count())) as p:
        res = dict(p.map(work, fs))
    json.dump(res, open(os.path.join(OUT, 'v11_stats.json'), 'w'), indent=1)
    for f, s in res.items(): print(f, s)
