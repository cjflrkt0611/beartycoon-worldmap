"""3-다. 설치 기록 밖 인공 묶음 ↔ 설계도(1배 옛 판, 현역 판) 블록 일치율. 읽기만."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib12 import *
from collections import Counter
from multiprocessing import Pool
OLD = WS / '백업' / '09-4' / '설계도_1배'; CUR = Path(os.path.expandvars(r'%APPDATA%\.minecraft\shader-instance-26.2\config\worldedit\schematics'))
NATG = {'air', 'cave_air', 'void_air', 'structure_void', 'grass_block', 'dirt', 'coarse_dirt', 'podzol', 'rooted_dirt', 'mycelium', 'moss_block', 'pale_moss_block', 'sand', 'red_sand', 'gravel', 'clay', 'mud', 'stone', 'andesite', 'diorite', 'granite', 'tuff', 'deepslate', 'calcite', 'water', 'seagrass', 'tall_seagrass', 'kelp', 'kelp_plant', 'snow_block', 'powder_snow', 'snow', 'short_grass', 'tall_grass', 'fern', 'large_fern', 'dead_bush', 'bush', 'firefly_bush', 'short_dry_grass', 'tall_dry_grass', 'leaf_litter', 'moss_carpet', 'cobblestone', 'mossy_cobblestone', 'bedrock', 'vine', 'dandelion', 'poppy', 'azure_bluet', 'oxeye_daisy', 'cornflower', 'allium', 'wildflowers', 'pink_petals', 'terracotta', 'packed_ice', 'ice', 'blue_ice', 'basalt', 'smooth_basalt', 'blackstone', 'magma_block', 'obsidian', 'sandstone', 'red_sandstone', 'cut_sandstone', 'lava', 'pointed_dripstone', 'dripstone_block', 'cobbled_deepslate', 'glow_lichen'}
NAT2 = {'oak_log', 'spruce_log', 'dark_oak_log', 'jungle_log', 'birch_log', 'dark_oak_wood', 'mushroom_stem', 'red_mushroom_block', 'brown_mushroom_block', 'raw_copper_block', 'cactus', 'bamboo', 'sugar_cane', 'lily_pad', 'sweet_berry_bush', 'lilac', 'peony', 'rose_bush', 'sunflower', 'mangrove_roots', 'muddy_mangrove_roots', 'amethyst_block', 'budding_amethyst', 'amethyst_cluster', 'sculk', 'hanging_roots', 'spore_blossom', 'big_dripleaf', 'small_dripleaf', 'azalea', 'flowering_azalea', 'cave_vines', 'cave_vines_plant', 'red_mushroom', 'brown_mushroom', 'pumpkin', 'melon', 'cocoa', 'bee_nest', 'blue_orchid', 'lily_of_the_valley', 'red_tulip', 'orange_tulip', 'white_tulip', 'pink_tulip', 'torchflower', 'pitcher_plant', 'pale_hanging_moss'}
def strong(n):
    return n not in NATG and n not in NAT2 and not n.endswith(('_ore', '_leaves', '_terracotta')) and 'coral' not in n and 'infested' not in n
def varints(b):
    a = np.frombuffer(b, np.uint8); end = (a & 0x80) == 0; gid = np.r_[0, np.cumsum(end)[:-1]]; start = np.r_[0, np.nonzero(end)[0][:-1] + 1]; posin = np.arange(len(a)) - start[gid]
    return np.bincount(gid, weights=((a & 0x7f).astype(np.float64) * (2.0 ** (7 * posin))), minlength=int(end.sum())).astype(np.int64)
def load_schem(f):
    _, r = io.parse(gzip.decompress(Path(f).read_bytes()))
    if 'Schematic' in r: r = r['Schematic'][1]
    Wd, H, L = io.gint(r, 'Width'), io.gint(r, 'Height'), io.gint(r, 'Length')
    blk = r['Blocks'][1] if 'Blocks' in r else r
    pal = {io.gint(blk['Palette'][1], k): k for k in blk['Palette'][1]}; keys = [pal[i].split('[')[0].replace('minecraft:', '') for i in range(max(pal) + 1)]
    V = varints(blk['BlockData'][1] if 'BlockData' in blk else blk['Data'][1])[:Wd * H * L].reshape(H, L, Wd)
    st = np.array([strong(k) for k in keys]); yy, zz, xx = np.nonzero(st[V]); nm = np.array(keys, object)[V[yy, zz, xx]]
    return dict(size=(Wd, H, L), P=np.stack([xx, yy, zz], 1).astype(np.int64), N=nm)
def enc(P): return (P[:, 0] + 40000) * 1000003 * 4096 + (P[:, 1] + 512) * 1000003 + (P[:, 2] + 40000)
def match(S, WP, WN, wset, wc):
    """가장 잘 맞는 (돌림, 뒤집기, 옮김)과 일치율(설계도 인공 칸 가운데 세계가 같은 블록인 비율)"""
    best = (0.0, None); sc = Counter(S['N'].tolist()); common = [n for n in sc if n in wc]
    if not common or len(S['N']) == 0: return best
    if sum(sc[n] for n in common) / len(S['N']) < 0.3: return best
    common.sort(key=lambda n: sc[n] * wc[n])
    for m in (0, 1):
        for k in range(4):
            x = S['P'][:, 0].copy(); z = S['P'][:, 2].copy()
            if m: x = -x
            x, z = [(x, z), (-z, x), (-x, -z), (z, -x)][k]; SP = np.stack([x, S['P'][:, 1], z], 1)
            votes = Counter(); budget = 300000
            for n in common:
                a = SP[S['N'] == n]; b = WP[WN == n]
                if len(a) > 200: a = a[:: len(a) // 200 + 1]
                if len(a) * len(b) > budget: b = b[:: (len(a) * len(b)) // budget + 1]
                d = (b[:, None, :] - a[None, :, :]).reshape(-1, 3); u, c = np.unique(d, axis=0, return_counts=True)
                for j in np.argsort(-c)[:30]: votes[tuple(u[j].tolist())] += int(c[j])
                budget -= len(a) * len(b)
                if budget <= 0: break
            for off, _ in votes.most_common(5):
                e = enc(SP + np.array(off)); hit = 0
                for n in common: hit += len(wset[n].intersection(e[S['N'] == n].tolist()))
                r = hit / len(S['N'])
                if r > best[0]: best = (r, dict(돌림=k, 뒤집기=m, 옮김=off, 맞은칸=hit, 설계도칸=len(S['N'])))
    return best
def job(d):
    W = World(BK); x1, z1, x2, z2 = d['x1'] - 4, d['z1'] - 4, d['x2'] + 4, d['z2'] + 4
    V = W.box(x1, -60, z1, x2, 319, z2); nmr = names(); stg = np.array([strong(n) for n in nmr]); yy, zz, xx = np.nonzero(stg[np.clip(V, 0, None)] & (V >= 0))
    if len(yy) == 0: return d, None
    WP = np.stack([xx + x1, yy - 60, zz + z1], 1).astype(np.int64); WN = nmr[V[yy, zz, xx]]
    res = dict(자리=(int(WP[:, 0].min()), int(WP[:, 1].min()), int(WP[:, 2].min()), int(WP[:, 0].max()), int(WP[:, 1].max()), int(WP[:, 2].max())), 인공칸=len(WN), 블록=Counter(WN.tolist()).most_common(6))
    wc = Counter(WN.tolist()); wset = {n: set(enc(WP[WN == n]).tolist()) for n in wc}
    for tag, SS in (('옛1배', SOLD), ('현역', SCUR)):
        b = (0.0, None, None)
        for name, S in SS.items():
            if len(S['N']) < 8: continue
            r, info = match(S, WP, WN, wset, wc)
            if r > b[0]: b = (r, name, info)
        res[tag] = b
    return d, res
SOLD = {f.stem: load_schem(f) for f in sorted(OLD.glob('*.schem'))}
SCUR = {f.stem: load_schem(f) for f in sorted(CUR.glob('bt_*.schem')) if re.search(r'way|waystone|shrine_[ab]|watchtower|brokenbridge|sluice', f.stem)}
if __name__ == '__main__':
    print('옛 1배', {k: (v['size'], len(v['N'])) for k, v in SOLD.items()}); print('현역', {k: (v['size'], len(v['N'])) for k, v in SCUR.items()})
    C = json.load(open(E / '3_인공묶음.json', encoding='utf8')); cand = [d for d in C if not d['기록겹침'] and d['칸'] >= 12 and d['청크'] <= 16]
    big = [d for d in C if not d['기록겹침'] and d['청크'] > 16]; print('후보', len(cand), '큰 묶음(대조 안 함)', len(big), '작아서 뺀 것(<12칸)', sum(1 for d in C if not d['기록겹침'] and d['칸'] < 12))
    with Pool(6) as pool: out = pool.map(job, cand)
    rows = [dict(묶음=d, **r) for d, r in out if r is not None]
    rows.sort(key=lambda r: -max(r['옛1배'][0], r['현역'][0]))
    json.dump(dict(대조=rows, 큰묶음=big), open(Q / '3_경유구조물_판독.json', 'w', encoding='utf8'), ensure_ascii=False, indent=0, default=str)
    for r in rows: print(r['자리'], '인공', r['인공칸'], '| 옛1배', f"{r['옛1배'][0]:.2f}", r['옛1배'][1], '| 현역', f"{r['현역'][0]:.2f}", r['현역'][1], '|', [(a[:22], b) for a, b in r['블록'][:3]])
